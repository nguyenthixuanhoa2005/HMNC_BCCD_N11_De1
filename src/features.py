"""
features.py – Xây dựng đặc trưng mới, PCA và LDA tự cài đặt (Khối B6)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Thực hiện đầy đủ B6.1 – B6.5:
  - B6.1: Phân tích đặc trưng gốc, thang đo, kiểm chứng V1–V28 là thành phần chính, ma trận tương quan & cặp dư thừa
  - B6.2: Xây dựng 6 đặc trưng mới (chỉ fit trên train, mật độ strictly causal closed='left'), bảng Fisher trước/sau
  - B6.3: PCA tự cài đặt bằng NumPy (eigh cov chia n-1), đối chứng sklearn (≤ 1e-6), loadings PC1/PC2, tái tạo
  - B6.4: LDA 1D tự cài đặt (SW, SB) + chọn đặc trưng theo 2 họ: Lọc (Fisher top-15) & Nhúng (L1 ISTA NumPy)
  - B6.5: So sánh các nhóm đặc trưng trên val bằng Logistic tự cài (B3) & MLPNumPy (B5), hiện tượng Hughes & đường cong học
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA as SklearnPCA
from sklearn.metrics import average_precision_score

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, 'src'))

from optim_linear import NesterovGD, balanced_class_weights, bootstrap_ap_stats
from mlp import MLPNumPy

SEED = int(os.environ.get('SEED', 2037))
FIG_DIR = os.path.join(ROOT_DIR, 'results', 'figures')
TAB_DIR = os.path.join(ROOT_DIR, 'results', 'tables')
PROC_DIR = os.path.join(ROOT_DIR, 'data', 'processed')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(TAB_DIR, exist_ok=True)


def compute_fisher_scores(X: np.ndarray, y: np.ndarray, names: list) -> pd.DataFrame:
    """Tính Fisher score cho từng đặc trưng: (mu1 - mu0)^2 / s_pooled^2."""
    mask0 = (y == 0)
    mask1 = (y == 1)
    n0, n1 = int(mask0.sum()), int(mask1.sum())
    mu0 = X[mask0].mean(axis=0)
    mu1 = X[mask1].mean(axis=0)
    var0 = X[mask0].var(axis=0, ddof=1)
    var1 = X[mask1].var(axis=0, ddof=1)
    pooled = ((n0 - 1) * var0 + (n1 - 1) * var1) / max(n0 + n1 - 2, 1)
    score = (mu1 - mu0) ** 2 / (pooled + 1e-12)
    df = pd.DataFrame({
        'Dac_trung': names,
        'Mean_0': np.round(mu0, 4),
        'Mean_1': np.round(mu1, 4),
        'Fisher_score': np.round(score, 4),
    }).sort_values('Fisher_score', ascending=False).reset_index(drop=True)
    return df


def verify_v_pca_properties(train_df: pd.DataFrame) -> pd.DataFrame:
    """B6.1: Kiểm chứng V1–V28 là thành phần chính và phát hiện cặp đặc trưng tương quan/dư thừa."""
    v_cols = [f'V{i}' for i in range(1, 29)]
    X_v = train_df[v_cols].to_numpy(dtype=np.float64)
    means = X_v.mean(axis=0)
    vars_ = X_v.var(axis=0, ddof=1)
    corr_v = np.corrcoef(X_v, rowvar=False)
    off_diag = np.abs(corr_v[np.triu_indices(28, k=1)])

    df_v = pd.DataFrame({
        'Bien': v_cols,
        'Mean_train': np.round(means, 4),
        'Var_train': np.round(vars_, 4),
    })
    df_v.to_csv(os.path.join(TAB_DIR, 'b61_v_pca_verify.csv'), index=False)

    # Phân tích cặp tương quan mạnh trên toàn bộ biến gốc (Time, V1–V28, Amount)
    all_orig = ['Time'] + v_cols + ['Amount']
    cmat = train_df[all_orig].corr()
    pairs = []
    for i, c1 in enumerate(all_orig):
        for j in range(i + 1, len(all_orig)):
            c2 = all_orig[j]
            r = float(cmat.iloc[i, j])
            if abs(r) >= 0.15:
                pairs.append({'Bien_1': c1, 'Bien_2': c2, 'Tuong_quan_r': round(r, 4), 'Tri_tuyet_doi': round(abs(r), 4)})
    df_pairs = pd.DataFrame(pairs).sort_values('Tri_tuyet_doi', ascending=False).reset_index(drop=True)
    df_pairs.to_csv(os.path.join(TAB_DIR, 'b61_redundant_pairs.csv'), index=False)

    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.bar(range(1, 29), vars_, color='steelblue', edgecolor='black', linewidth=0.5)
    ax.set_xticks(range(1, 29))
    ax.set_xticklabels(v_cols, rotation=45, fontsize=8)
    ax.set_ylabel('Phương sai trên tập train')
    ax.set_title(f'Kiểm chứng V1–V28: Phương sai giảm dần (|r| ngoài đường chéo TB = {off_diag.mean():.4f})')
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b61_v_variance.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"[B6.1] V1-V28 |mean| max={np.abs(means).max():.4f}, |corr| off-diag mean={off_diag.mean():.4f}")
    return df_v


def _tx_density_past(times: np.ndarray, window_sec: float = 600.0) -> np.ndarray:
    """
    Đếm số giao dịch trong cửa sổ quá khứ chặt (t - window_sec, t) [closed='left'].
    Không dùng thông tin của chính giao dịch tại thời điểm t hay tương lai.
    """
    left_idx = np.searchsorted(times, times - window_sec, side='left')
    right_idx = np.searchsorted(times, times, side='left')
    return np.maximum(right_idx - left_idx, 0).astype(np.float64)


def build_engineered_features(train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame):
    """
    B6.2: Tạo 6 đặc trưng mới (tất cả thống kê fit CHỈ trên train, không dùng tương lai):
      1. hour_sin, 2. hour_cos: mã hóa tuần hoàn giờ trong ngày (Time mod 86400)
      3. is_night: cờ khung giờ 0–6h (mật độ hợp lệ chạm đáy)
      4. log_amount: log(1 + Amount)
      5. mahalanobis_legit: khoảng cách Mahalanobis của V1..V28 tới tâm lớp hợp lệ (fit trên train Class=0)
      6. tx_density_600s: log(1 + số giao dịch trong 600s quá khứ chặt)
    """
    v_cols = [f'V{i}' for i in range(1, 29)]
    X_v_tr0 = train_df[train_df['Class'] == 0][v_cols].to_numpy(dtype=np.float64)
    mu0 = X_v_tr0.mean(axis=0)
    cov0 = np.cov(X_v_tr0, rowvar=False, ddof=1) + 1e-6 * np.eye(28)
    inv_cov0 = np.linalg.inv(cov0)

    all_times = np.concatenate([
        train_df['Time'].to_numpy(dtype=np.float64),
        val_df['Time'].to_numpy(dtype=np.float64),
        test_df['Time'].to_numpy(dtype=np.float64),
    ])
    all_dens = _tx_density_past(all_times, window_sec=600.0)
    n_tr, n_va = len(train_df), len(val_df)
    dens_splits = [all_dens[:n_tr], all_dens[n_tr:n_tr + n_va], all_dens[n_tr + n_va:]]

    out = []
    for df, dens in zip([train_df.copy(), val_df.copy(), test_df.copy()], dens_splits):
        tod = (df['Time'].to_numpy(dtype=np.float64) % 86400.0)
        df['hour_sin'] = np.sin(2.0 * np.pi * tod / 86400.0)
        df['hour_cos'] = np.cos(2.0 * np.pi * tod / 86400.0)
        df['is_night'] = ((tod / 3600.0) < 6.0).astype(np.float64)
        df['log_amount'] = np.log1p(df['Amount'].to_numpy(dtype=np.float64))
        diff = df[v_cols].to_numpy(dtype=np.float64) - mu0
        df['mahalanobis_legit'] = np.sqrt(np.maximum(np.sum((diff @ inv_cov0) * diff, axis=1), 0.0))
        df['tx_density_600s'] = np.log1p(dens)
        out.append(df)

    new_cols = ['hour_sin', 'hour_cos', 'is_night', 'log_amount', 'mahalanobis_legit', 'tx_density_600s']
    base_cols = ['Time'] + v_cols + ['Amount']

    f_before = compute_fisher_scores(out[0][base_cols].to_numpy(dtype=np.float64), out[0]['Class'].to_numpy(), base_cols)
    f_after = compute_fisher_scores(out[0][base_cols + new_cols].to_numpy(dtype=np.float64), out[0]['Class'].to_numpy(), base_cols + new_cols)
    f_after.to_csv(os.path.join(TAB_DIR, 'b62_fisher_all.csv'), index=False)

    f_map_all = dict(zip(f_after['Dac_trung'], f_after['Fisher_score']))
    f_map_base = dict(zip(f_before['Dac_trung'], f_before['Fisher_score']))
    ref_map = {
        'mahalanobis_legit': ('sqrt((V - μ₀)ᵀ Σ₀⁻¹ (V - μ₀))', 'Khoảng cách bất thường tới tâm lớp hợp lệ (train)',
                              f"Max(V1–V28): {f_map_base['V17']:.4f}"),
        'tx_density_600s': ('log(1 + count(t - 600s < τ < t))', 'Mật độ giao dịch hệ thống 10 phút quá khứ',
                            f"Time gốc: {f_map_base['Time']:.4f}"),
        'is_night': ('I[(Time mod 86400)/3600 < 6]', 'Cờ giao dịch khung giờ thấp điểm 0–6h',
                     f"Time gốc: {f_map_base['Time']:.4f}"),
        'hour_sin': ('sin(2π·(Time mod 86400)/86400)', 'Chu kỳ giờ trong ngày (thành phần sin)',
                     f"Time gốc: {f_map_base['Time']:.4f}"),
        'log_amount': ('log(1 + Amount)', 'Giảm độ lệch phải và ngoại lai số tiền giao dịch',
                       f"Amount gốc: {f_map_base['Amount']:.4f}"),
        'hour_cos': ('cos(2π·(Time mod 86400)/86400)', 'Chu kỳ giờ trong ngày (thành phần cos)',
                     f"Time gốc: {f_map_base['Time']:.4f}"),
    }
    rows_new = []
    for col in new_cols:
        rows_new.append({
            'Dac_trung': col,
            'Cong_thuc': ref_map[col][0],
            'Y_nghia': ref_map[col][1],
            'Fisher_truoc': ref_map[col][2],
            'Fisher_sau': round(float(f_map_all[col]), 4),
        })
    df_new = pd.DataFrame(rows_new).sort_values('Fisher_sau', ascending=False).reset_index(drop=True)
    df_new.to_csv(os.path.join(TAB_DIR, 'b62_new_features.csv'), index=False)
    print("\n[B6.2] Bảng 6 đặc trưng mới (Fisher trước & sau trên train):")
    print(df_new.to_string(index=False))
    return out[0], out[1], out[2], f_before, f_after


class MyPCA:
    """PCA tự cài đặt bằng NumPy (trị riêng ma trận hiệp phương sai chia n - 1)."""

    def __init__(self, n_components: int = None):
        self.n_components = n_components
        self.mean_ = None
        self.components_ = None
        self.explained_variance_ = None
        self.explained_variance_ratio_ = None
        self.all_eigenvalues_ = None

    def fit(self, X: np.ndarray):
        X = np.asarray(X, dtype=np.float64)
        self.mean_ = X.mean(axis=0)
        Xc = X - self.mean_
        cov = (Xc.T @ Xc) / (len(X) - 1)
        eigvals, eigvecs = np.linalg.eigh(cov)
        idx = np.argsort(eigvals)[::-1]
        eigvals = np.maximum(eigvals[idx], 0.0)
        eigvecs = eigvecs[:, idx]

        # Quy ước dấu: thành phần trị tuyệt đối lớn nhất là dương
        for j in range(eigvecs.shape[1]):
            m = np.argmax(np.abs(eigvecs[:, j]))
            if eigvecs[m, j] < 0:
                eigvecs[:, j] *= -1.0

        self.all_eigenvalues_ = eigvals
        k = self.n_components if self.n_components is not None else X.shape[1]
        self.components_ = eigvecs[:, :k].T
        self.explained_variance_ = eigvals[:k]
        total = eigvals.sum() + 1e-15
        self.explained_variance_ratio_ = eigvals[:k] / total
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return (np.asarray(X, dtype=np.float64) - self.mean_) @ self.components_.T

    def inverse_transform(self, Z: np.ndarray) -> np.ndarray:
        return Z @ self.components_ + self.mean_


def run_pca_analysis(X_tr: np.ndarray, X_va: np.ndarray, feat_names: list):
    """B6.3: Đối chứng MyPCA với sklearn.decomposition.PCA, scree plot & loadings."""
    d = X_tr.shape[1]
    my_pca = MyPCA(n_components=d).fit(X_tr)
    sk_pca = SklearnPCA(n_components=d, svd_solver='full').fit(X_tr)

    max_eig_diff = float(np.max(np.abs(my_pca.all_eigenvalues_ - sk_pca.explained_variance_)))
    print(f"[B6.3] Sai số trị riêng MyPCA vs sklearn: {max_eig_diff:.2e} (yêu cầu ≤ 1e-6)")

    cum_var = np.cumsum(my_pca.explained_variance_ratio_)
    k_90 = int(np.searchsorted(cum_var, 0.90) + 1)
    k_95 = int(np.searchsorted(cum_var, 0.95) + 1)

    ks = sorted(set([k for k in [2, 5, 10, 15, 20, k_90, d] if k <= d]))
    rec_rows = []
    for k in ks:
        pca_k = MyPCA(n_components=k).fit(X_tr)
        Z_va = pca_k.transform(X_va)
        X_rec = pca_k.inverse_transform(Z_va)
        mse = float(np.mean((X_va - X_rec) ** 2))
        rec_rows.append({
            'k': int(k),
            'Phuong_sai_tich_luy': round(float(cum_var[k - 1]), 4),
            'MSE_tai_tao_val': round(mse, 4),
            'Sai_so_tri_rieng_vs_sklearn': f"{max_eig_diff:.2e}",
        })
    pd.DataFrame(rec_rows).to_csv(os.path.join(TAB_DIR, 'b63_pca_summary.csv'), index=False)

    loadings = pd.DataFrame({
        'Dac_trung': feat_names,
        'PC1_loading': np.round(my_pca.components_[0], 4),
        'PC2_loading': np.round(my_pca.components_[1], 4),
    })
    loadings['Abs_PC1'] = loadings['PC1_loading'].abs()
    loadings.sort_values('Abs_PC1', ascending=False).head(10).to_csv(
        os.path.join(TAB_DIR, 'b63_pca_loadings_top10.csv'), index=False
    )

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(range(1, d + 1), my_pca.explained_variance_ratio_, alpha=0.65, label='Từng thành phần')
    ax.plot(range(1, d + 1), cum_var, 'ro-', markersize=4, label='Tích lũy')
    ax.axhline(0.90, color='green', linestyle='--', linewidth=1, label=f'90% (k={k_90})')
    ax.axhline(0.95, color='orange', linestyle='--', linewidth=1, label=f'95% (k={k_95})')
    ax.set_xlabel('Số thành phần chính k')
    ax.set_ylabel('Tỉ lệ phương sai giải thích')
    ax.set_title('Phương sai giải thích và tích lũy của PCA tự cài (fit trên train)')
    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b63_pca_variance.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"[B6.3] k_90={k_90}, k_95={k_95}")
    return my_pca, k_90


class MyLDA:
    """Fisher LDA hai lớp tự cài đặt bằng NumPy: w ∝ S_W^{-1} (m1 - m0)."""

    def __init__(self, reg: float = 1e-4):
        self.reg = reg
        self.w_ = None
        self.m0_ = None
        self.m1_ = None

    def fit(self, X: np.ndarray, y: np.ndarray):
        X = np.asarray(X, dtype=np.float64)
        X0, X1 = X[y == 0], X[y == 1]
        self.m0_, self.m1_ = X0.mean(axis=0), X1.mean(axis=0)
        d = X.shape[1]
        S0 = (X0 - self.m0_).T @ (X0 - self.m0_)
        S1 = (X1 - self.m1_).T @ (X1 - self.m1_)
        SW = S0 + S1 + self.reg * np.eye(d)
        w = np.linalg.solve(SW, self.m1_ - self.m0_)
        self.w_ = w / (np.linalg.norm(w) + 1e-12)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return (np.asarray(X, dtype=np.float64) @ self.w_).reshape(-1, 1)


def _select_l1_ista(X_tr: np.ndarray, y_tr: np.ndarray, cols: list, lam1: float = 0.005, n_iter: int = 250) -> list:
    """Chọn đặc trưng họ Nhúng (Embedded) bằng Logistic L1 ISTA (soft-thresholding) tự cài trên train."""
    n = len(y_tr)
    cw = balanced_class_weights(y_tr)
    sw = np.where(y_tr == 1, cw[1], cw[0])
    w = np.zeros(X_tr.shape[1], dtype=np.float64)
    b = 0.0
    lr = 0.2
    for _ in range(n_iter):
        z = np.clip(X_tr @ w + b, -500.0, 500.0)
        p = np.where(z >= 0.0, 1.0 / (1.0 + np.exp(-z)), np.exp(z) / (1.0 + np.exp(z)))
        res = sw * (p - y_tr)
        gw = (X_tr.T @ res) / n
        gb = float(np.mean(res))
        w = w - lr * gw
        b = b - lr * gb
        w = np.sign(w) * np.maximum(np.abs(w) - lr * lam1, 0.0)
    return [c for c, wi in zip(cols, w) if abs(wi) > 1e-4]


def run_feature_selection_and_compare(train_df: pd.DataFrame, val_df: pd.DataFrame):
    """
    B6.4 & B6.5:
      - LDA 1D tự cài đặt
      - Chọn đặc trưng 2 họ chỉ trên train: (1) Lọc Fisher top-15, (2) Nhúng L1-ISTA
      - So sánh bằng chính Logistic tự cài (B3) và MLPNumPy (B5) trên val + Bootstrap SD
      - Phân tích hiện tượng Hughes và đường cong học
    """
    orig_cols = [f'V{i}' for i in range(1, 29)] + ['Amount']
    new_cols = ['hour_sin', 'hour_cos', 'is_night', 'log_amount', 'mahalanobis_legit', 'tx_density_600s']
    full_cols = [f'V{i}' for i in range(1, 29)] + new_cols

    y_tr = train_df['Class'].to_numpy(dtype=int)
    y_va = val_df['Class'].to_numpy(dtype=int)

    def _scale(cols):
        Xtr = train_df[cols].to_numpy(dtype=np.float64)
        Xva = val_df[cols].to_numpy(dtype=np.float64)
        mu = Xtr.mean(axis=0)
        sd = np.where(Xtr.std(axis=0, ddof=1) < 1e-12, 1.0, Xtr.std(axis=0, ddof=1))
        return (Xtr - mu) / sd, (Xva - mu) / sd

    X_tr_orig, X_va_orig = _scale(orig_cols)
    X_tr_full, X_va_full = _scale(full_cols)

    # PCA trên full_cols đã chuẩn hóa
    _, k_90 = run_pca_analysis(X_tr_full, X_va_full, full_cols)
    pca_k = MyPCA(n_components=k_90).fit(X_tr_full)
    X_tr_pca = pca_k.transform(X_tr_full)
    X_va_pca = pca_k.transform(X_va_full)

    # LDA 1D tự cài
    lda = MyLDA().fit(X_tr_full, y_tr)
    z_lda_va = lda.transform(X_va_full).ravel()
    ap_lda = float(average_precision_score(y_va, z_lda_va))
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    ax.hist(z_lda_va[y_va == 0], bins=60, density=True, alpha=0.6, label='Hợp lệ (0)', color='steelblue')
    ax.hist(z_lda_va[y_va == 1], bins=25, density=True, alpha=0.7, label='Gian lận (1)', color='tomato')
    ax.set_xlabel('Giá trị chiếu LDA 1 chiều (wᵀx)')
    ax.set_ylabel('Mật độ')
    ax.set_title(f'Phân tách 2 lớp bằng Fisher LDA tự cài (AP trên val = {ap_lda:.4f})')
    ax.legend()
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b64_lda_projection.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    # Chọn đặc trưng Họ 1 (Lọc: Fisher top-15) & Họ 2 (Nhúng: L1-ISTA)
    f_df = compute_fisher_scores(X_tr_full, y_tr, full_cols)
    top15_fisher = f_df['Dac_trung'].head(15).tolist()
    l1_selected = _select_l1_ista(X_tr_full, y_tr, full_cols, lam1=0.005, n_iter=250)

    pd.DataFrame([
        {'Phuong_phap': 'Lọc (Fisher top-15)', 'So_dac_trung': len(top15_fisher), 'Danh_sach': ', '.join(top15_fisher)},
        {'Phuong_phap': 'Nhúng (Logistic L1 ISTA, λ1=0,005)', 'So_dac_trung': len(l1_selected), 'Danh_sach': ', '.join(l1_selected)},
    ]).to_csv(os.path.join(TAB_DIR, 'b64_feature_selection.csv'), index=False)
    print(f"[B6.4] LDA AP_val={ap_lda:.4f} | Fisher-15 vs L1 ({len(l1_selected)} đặc trưng)")

    # So sánh 5 nhóm đặc trưng bằng chính Logistic (NesterovGD) và MLPNumPy (B6.5)
    X_tr_f15, X_va_f15 = _scale(top15_fisher)
    X_tr_l1, X_va_l1 = _scale(l1_selected)
    cw_lr = balanced_class_weights(y_tr)
    n0, n1 = int((y_tr == 0).sum()), int((y_tr == 1).sum())
    cw_mlp = {0: 1.0, 1: min(50.0, float(n0) / float(n1))}

    groups = [
        ('(i) Đặc trưng gốc (29)', X_tr_orig, X_va_orig),
        ('(ii) Gốc + mới (34)', X_tr_full, X_va_full),
        (f'(iii) PCA (k={k_90})', X_tr_pca, X_va_pca),
        (f'(iv-a) Chọn lọc L1 ({len(l1_selected)})', X_tr_l1, X_va_l1),
        ('(iv-b) Chọn lọc Fisher-15 (15)', X_tr_f15, X_va_f15),
    ]

    comp_rows = []
    for gname, Xtr_g, Xva_g in groups:
        lr_self = NesterovGD(lr=0.1, gamma=0.9, lam=1e-4, max_iter=120, tol=1e-5, class_weight=cw_lr, seed=SEED).fit(Xtr_g, y_tr)
        p_lr = lr_self.predict_proba(Xva_g)
        ap_lr = float(average_precision_score(y_va, p_lr))
        _, sd_lr, _, _ = bootstrap_ap_stats(y_va, p_lr, n_boot=1000, seed=SEED)

        mlp_self = MLPNumPy([Xtr_g.shape[1], 64, 32, 1], activation='relu', init='he',
                            lr=1e-3, lam=1e-4, optimizer='adam', batch_size=2048,
                            max_epochs=15, patience=4, class_weight=cw_mlp, seed=SEED).fit(Xtr_g, y_tr, Xva_g, y_va)
        p_mlp = mlp_self.predict_proba(Xva_g)
        ap_mlp = float(average_precision_score(y_va, p_mlp))
        _, sd_mlp, _, _ = bootstrap_ap_stats(y_va, p_mlp, n_boot=1000, seed=SEED)

        comp_rows.append({
            'Nhom_dac_trung': gname,
            'So_chieu': Xtr_g.shape[1],
            'AP_Logistic_val': f"{ap_lr:.4f} ± {sd_lr:.4f}",
            'AP_MLP_val': f"{ap_mlp:.4f} ± {sd_mlp:.4f}",
        })

    df_comp = pd.DataFrame(comp_rows)
    df_comp.to_csv(os.path.join(TAB_DIR, 'b65_feature_groups_compare.csv'), index=False)
    print("\n[B6.5] So sánh nhóm đặc trưng trên val (Logistic tự cài & MLPNumPy):")
    print(df_comp.to_string(index=False))

    # ── Hiện tượng Hughes & Đường cong học theo cỡ mẫu (B6.5) ─────────────────
    rng_h = np.random.default_rng(SEED)
    # (a) Hughes: lấy tập con train kích thước cố định n_sub=12.000 (giữ đủ 342 gian lận),
    # tăng số đặc trưng từ 2 -> 34 và thêm đặc trưng nhiễu Gaussian (+20, +60, +120)
    pos_tr = np.flatnonzero(y_tr == 1)
    neg_tr_sub = rng_h.choice(np.flatnonzero(y_tr == 0), size=12000 - len(pos_tr), replace=False)
    sub_idx = np.concatenate([pos_tr, neg_tr_sub])
    X_sub_34 = X_tr_full[sub_idx]
    y_sub = y_tr[sub_idx]
    cw_sub = balanced_class_weights(y_sub)

    fisher_order = [full_cols.index(c) for c in f_df['Dac_trung'].tolist()]
    dims_list = [2, 5, 10, 15, 22, 29, 34, 54, 94, 154]
    ap_hughes_lr = []
    for dim in dims_list:
        if dim <= 34:
            cols_d = fisher_order[:dim]
            Xtr_d, Xva_d = X_sub_34[:, cols_d], X_va_full[:, cols_d]
        else:
            n_noise = dim - 34
            Xtr_d = np.hstack([X_sub_34, rng_h.standard_normal((len(X_sub_34), n_noise))])
            Xva_d = np.hstack([X_va_full, rng_h.standard_normal((len(X_va_full), n_noise))])
        m_h = NesterovGD(lr=0.1, gamma=0.9, lam=1e-4, max_iter=120, tol=1e-5, class_weight=cw_sub, seed=SEED).fit(Xtr_d, y_sub)
        ap_hughes_lr.append(float(average_precision_score(y_va, m_h.predict_proba(Xva_d))))

    # (b) Đường cong học theo tỉ lệ dữ liệu train (10%, 25%, 50%, 100%)
    fracs = [0.10, 0.25, 0.50, 1.00]
    lc_orig_lr, lc_full_lr, lc_full_mlp = [], [], []
    for fr in fracs:
        k_n = int(fr * len(y_tr))
        Xtr_o_f, y_f = X_tr_orig[:k_n], y_tr[:k_n]
        Xtr_e_f = X_tr_full[:k_n]
        cw_f = balanced_class_weights(y_f)
        m1 = NesterovGD(lr=0.1, gamma=0.9, lam=1e-4, max_iter=120, tol=1e-5, class_weight=cw_f, seed=SEED).fit(Xtr_o_f, y_f)
        m2 = NesterovGD(lr=0.1, gamma=0.9, lam=1e-4, max_iter=120, tol=1e-5, class_weight=cw_f, seed=SEED).fit(Xtr_e_f, y_f)
        n0_f, n1_f = max(int((y_f == 0).sum()), 1), max(int((y_f == 1).sum()), 1)
        m3 = MLPNumPy([Xtr_e_f.shape[1], 64, 32, 1], activation='relu', init='he', lr=1e-3, lam=1e-4,
                      optimizer='adam', batch_size=2048, max_epochs=12, patience=4,
                      class_weight={0: 1.0, 1: min(50.0, n0_f / n1_f)}, seed=SEED).fit(Xtr_e_f, y_f, X_va_full, y_va)
        lc_orig_lr.append(float(average_precision_score(y_va, m1.predict_proba(X_va_orig))))
        lc_full_lr.append(float(average_precision_score(y_va, m2.predict_proba(X_va_full))))
        lc_full_mlp.append(float(average_precision_score(y_va, m3.predict_proba(X_va_full))))

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.1))
    axes[0].plot(dims_list, ap_hughes_lr, 'o-', color='firebrick')
    axes[0].axvline(34, color='gray', linestyle='--', label='34 đặc trưng thật (trước khi thêm nhiễu)')
    axes[0].set_xlabel('Số chiều đặc trưng d')
    axes[0].set_ylabel('AP trên tập kiểm định (val)')
    axes[0].set_title('(a) Hiện tượng Hughes (n_train = 12.000 cố định)')
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    pcts = [int(f * 100) for f in fracs]
    axes[1].plot(pcts, lc_orig_lr, 's--', label='Logistic tự cài (29 gốc)')
    axes[1].plot(pcts, lc_full_lr, 'o-', label='Logistic tự cài (34 gốc + mới)')
    axes[1].plot(pcts, lc_full_mlp, '^-', label='MLPNumPy (34 gốc + mới)')
    axes[1].set_xlabel('Tỉ lệ dữ liệu huấn luyện (%)')
    axes[1].set_ylabel('AP trên tập kiểm định (val)')
    axes[1].set_title('(b) Đường cong học theo quy mô tập huấn luyện')
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)

    plt.suptitle('Hiệu ứng số chiều (Hughes) và đường cong học trên tập val (B6.5)', fontweight='bold')
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b65_hughes_learning.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    return df_comp


if __name__ == '__main__':
    tr = pd.read_csv(os.path.join(PROC_DIR, 'train.csv'))
    va = pd.read_csv(os.path.join(PROC_DIR, 'val.csv'))
    te = pd.read_csv(os.path.join(PROC_DIR, 'test.csv'))

    verify_v_pca_properties(tr)
    tr_e, va_e, te_e, _, _ = build_engineered_features(tr, va, te)
    tr_e.to_csv(os.path.join(PROC_DIR, 'train_eng.csv'), index=False)
    va_e.to_csv(os.path.join(PROC_DIR, 'val_eng.csv'), index=False)
    te_e.to_csv(os.path.join(PROC_DIR, 'test_eng.csv'), index=False)
    run_feature_selection_and_compare(tr_e, va_e)
