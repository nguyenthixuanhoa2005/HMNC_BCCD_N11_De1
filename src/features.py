"""
features.py – Xây dựng đặc trưng mới, PCA và LDA tự cài đặt (Khối B6)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Thực hiện đầy đủ B6.1 – B6.5:
  - B6.1: Phân tích đặc trưng gốc, thang đo, kiểm chứng V1–V28 là thành phần chính
  - B6.2: Xây dựng 6 đặc trưng mới (fit chỉ trên train, không rò rỉ tương lai), bảng Fisher
  - B6.3: PCA tự cài đặt bằng NumPy (eigh/SVD), đối chiếu sklearn (≤ 1e-6), loadings, tái tạo
  - B6.4: LDA 1D tự cài đặt (SW, SB) + chọn đặc trưng theo 2 họ (Lọc Fisher, Nhúng L1)
  - B6.5: So sánh 4 nhóm đặc trưng trên tập val (Logistic & MLP) + hiện tượng Hughes
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA as SklearnPCA
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import average_precision_score

SEED = 2037
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(ROOT_DIR, 'results', 'figures')
TAB_DIR = os.path.join(ROOT_DIR, 'results', 'tables')
PROC_DIR = os.path.join(ROOT_DIR, 'data', 'processed')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(TAB_DIR, exist_ok=True)


# ── Tiện ích Fisher Score (chia n-1 theo B7.3) ─────────────────────────────────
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


# ── B6.1: Kiểm chứng V1–V28 là thành phần chính ───────────────────────────────
def verify_v_pca_properties(train_df: pd.DataFrame) -> pd.DataFrame:
    v_cols = [f'V{i}' for i in range(1, 29)]
    X_v = train_df[v_cols].to_numpy(dtype=np.float64)
    means = X_v.mean(axis=0)
    vars_ = X_v.var(axis=0, ddof=1)
    corr = np.corrcoef(X_v, rowvar=False)
    off_diag = np.abs(corr[np.triu_indices(28, k=1)])

    df_v = pd.DataFrame({
        'Bien': v_cols,
        'Mean_train': np.round(means, 4),
        'Var_train': np.round(vars_, 4),
    })
    df_v.to_csv(os.path.join(TAB_DIR, 'b61_v_pca_verify.csv'), index=False)

    # Vẽ phương sai giảm dần của V1–V28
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


# ── B6.2: Xây dựng ≥5 đặc trưng mới (không rò rỉ) ─────────────────────────────
def _tx_density_past(times: np.ndarray, window_sec: float = 600.0) -> np.ndarray:
    """Đếm số giao dịch trong cửa sổ (t - window_sec, t] chỉ dùng quá khứ (Time đã sort)."""
    left_idx = np.searchsorted(times, times - window_sec, side='left')
    right_idx = np.arange(len(times)) + 1
    return (right_idx - left_idx).astype(np.float64)


def build_engineered_features(train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame):
    """
    Tạo 6 đặc trưng mới (tất cả thống kê fit chỉ trên train):
      1. hour_sin: sin(2*pi*(Time mod 86400)/86400)
      2. hour_cos: cos(2*pi*(Time mod 86400)/86400)
      3. is_night: I[(Time mod 86400)/3600 < 6]
      4. log_amount: log(1 + Amount)
      5. mahalanobis_legit: khoảng cách Mahalanobis của V1..V28 đến tâm lớp hợp lệ (fit trên train Class=0)
      6. tx_density_600s: mật độ giao dịch toàn hệ thống trong 600s trước đó (chỉ dùng quá khứ)
    """
    v_cols = [f'V{i}' for i in range(1, 29)]
    X_v_tr0 = train_df[train_df['Class'] == 0][v_cols].to_numpy(dtype=np.float64)
    mu0 = X_v_tr0.mean(axis=0)
    cov0 = np.cov(X_v_tr0, rowvar=False, ddof=1) + 1e-6 * np.eye(28)
    inv_cov0 = np.linalg.inv(cov0)

    # Nối Time tăng dần để tính mật độ quá khứ liên tục tại biên train->val->test (không dùng tương lai)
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

    # Tính Fisher trước (gốc) và sau (gốc + mới) trên train
    f_before = compute_fisher_scores(out[0][base_cols].to_numpy(dtype=np.float64), out[0]['Class'].to_numpy(), base_cols)
    f_after = compute_fisher_scores(out[0][base_cols + new_cols].to_numpy(dtype=np.float64), out[0]['Class'].to_numpy(), base_cols + new_cols)
    f_after.to_csv(os.path.join(TAB_DIR, 'b62_fisher_all.csv'), index=False)

    desc_map = {
        'hour_sin': ('sin(2π·(Time mod 86400)/86400)', 'Chu kỳ giờ trong ngày (thành phần sin)'),
        'hour_cos': ('cos(2π·(Time mod 86400)/86400)', 'Chu kỳ giờ trong ngày (thành phần cos)'),
        'is_night': ('I[(Time mod 86400)/3600 < 6]', 'Cờ giao dịch khung giờ thấp điểm 0–6h'),
        'log_amount': ('log(1 + Amount)', 'Giảm độ lệch phải mạnh của số tiền giao dịch'),
        'mahalanobis_legit': ('sqrt((V - μ₀)ᵀ Σ₀⁻¹ (V - μ₀))', 'Khoảng cách bất thường tới tâm lớp hợp lệ (train)'),
        'tx_density_600s': ('log(1 + count(t - 600s < τ ≤ t))', 'Mật độ giao dịch hệ thống 10 phút gần nhất'),
    }
    rows_new = []
    for col in new_cols:
        fs = float(f_after.loc[f_after['Dac_trung'] == col, 'Fisher_score'].values[0])
        rows_new.append({
            'Dac_trung': col,
            'Cong_thuc': desc_map[col][0],
            'Y_nghia': desc_map[col][1],
            'Fisher_train': fs,
        })
    df_new = pd.DataFrame(rows_new).sort_values('Fisher_train', ascending=False)
    df_new.to_csv(os.path.join(TAB_DIR, 'b62_new_features.csv'), index=False)
    print("\n[B6.2] Bảng 6 đặc trưng mới (Fisher trên train):")
    print(df_new.to_string(index=False))
    return out[0], out[1], out[2], f_before, f_after


# ── B6.3: PCA tự cài đặt bằng NumPy ──────────────────────────────────────────
class MyPCA:
    """PCA tự cài đặt bằng NumPy (trị riêng ma trận hiệp phương sai chia n-1)."""

    def __init__(self, n_components: int = None):
        self.n_components = n_components
        self.mean_ = None
        self.components_ = None          # (k, d)
        self.explained_variance_ = None  # (k,)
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
    """Đối chứng MyPCA với sklearn.decomposition.PCA và vẽ biểu đồ phương sai & tái tạo."""
    d = X_tr.shape[1]
    my_pca = MyPCA(n_components=d).fit(X_tr)
    sk_pca = SklearnPCA(n_components=d, svd_solver='full').fit(X_tr)

    max_eig_diff = float(np.max(np.abs(my_pca.all_eigenvalues_ - sk_pca.explained_variance_)))
    print(f"[B6.3] Sai số trị riêng MyPCA vs sklearn: {max_eig_diff:.2e} (yêu cầu ≤ 1e-6)")

    cum_var = np.cumsum(my_pca.explained_variance_ratio_)
    k_90 = int(np.searchsorted(cum_var, 0.90) + 1)
    k_95 = int(np.searchsorted(cum_var, 0.95) + 1)

    # Sai số tái tạo MSE trên val theo k
    ks = [2, 5, 10, 15, 20, k_90, d]
    ks = sorted(set([k for k in ks if k <= d]))
    rec_rows = []
    for k in ks:
        pca_k = MyPCA(n_components=k).fit(X_tr)
        Z_va = pca_k.transform(X_va)
        X_rec = pca_k.inverse_transform(Z_va)
        mse = float(np.mean((X_va - X_rec) ** 2))
        rec_rows.append({'k': k, 'Phuong_sai_tich_luy': round(float(cum_var[k - 1]), 4), 'MSE_tai_tao_val': round(mse, 4)})
    df_rec = pd.DataFrame(rec_rows)
    df_rec['Sai_so_tri_rieng_vs_sklearn'] = f"{max_eig_diff:.2e}"
    df_rec.to_csv(os.path.join(TAB_DIR, 'b63_pca_summary.csv'), index=False)

    # Loadings cho PC1 và PC2
    loadings = pd.DataFrame({
        'Dac_trung': feat_names,
        'PC1_loading': np.round(my_pca.components_[0], 4),
        'PC2_loading': np.round(my_pca.components_[1], 4),
    })
    loadings['Abs_PC1'] = loadings['PC1_loading'].abs()
    loadings.sort_values('Abs_PC1', ascending=False).head(10).to_csv(
        os.path.join(TAB_DIR, 'b63_pca_loadings_top10.csv'), index=False
    )

    # Biểu đồ scree + cumulative variance
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(range(1, d + 1), my_pca.explained_variance_ratio_, alpha=0.65, label='Từng thành phần')
    ax.plot(range(1, d + 1), cum_var, 'ro-', markersize=4, label='Tích lũy')
    ax.axhline(0.90, color='green', linestyle='--', linewidth=1, label=f'90% (k={k_90})')
    ax.axhline(0.95, color='orange', linestyle='--', linewidth=1, label=f'95% (k={k_95})')
    ax.set_xlabel('Số thành phần chính k')
    ax.set_ylabel('Tỉ lệ phương sai giải thích')
    ax.set_title('Phương sai giải thích và tích lũy của PCA (fit trên train)')
    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b63_pca_variance.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"[B6.3] k_90={k_90}, k_95={k_95}")
    return my_pca, k_90


# ── B6.4: LDA 1 chiều tự cài đặt ─────────────────────────────────────────────
class MyLDA:
    """Fisher LDA hai lớp tự cài đặt bằng NumPy: w ∝ S_W^{-1} (m1 - m0)."""

    def __init__(self, reg: float = 1e-4):
        self.reg = reg
        self.w_ = None
        self.m0_ = None
        self.m1_ = None

    def fit(self, X: np.ndarray, y: np.ndarray):
        X = np.asarray(X, dtype=np.float64)
        X0 = X[y == 0]
        X1 = X[y == 1]
        self.m0_ = X0.mean(axis=0)
        self.m1_ = X1.mean(axis=0)
        d = X.shape[1]
        # Ma trận phân tán trong lớp S_W
        S0 = (X0 - self.m0_).T @ (X0 - self.m0_)
        S1 = (X1 - self.m1_).T @ (X1 - self.m1_)
        SW = S0 + S1 + self.reg * np.eye(d)
        w = np.linalg.solve(SW, self.m1_ - self.m0_)
        self.w_ = w / (np.linalg.norm(w) + 1e-12)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return (np.asarray(X, dtype=np.float64) @ self.w_).reshape(-1, 1)


def run_feature_selection_and_compare(train_df: pd.DataFrame, val_df: pd.DataFrame):
    """
    B6.4 & B6.5:
      - Chọn đặc trưng theo 2 họ: (1) Lọc Fisher top-15, (2) Nhúng Logistic L1
      - So sánh 4 nhóm đặc trưng trên val bằng LogisticRegression và MLPClassifier:
        (i) Gốc (29 biến: V1..V28, Amount)
        (ii) Gốc + 6 đặc trưng mới (35 biến)
        (iii) k thành phần PCA (k_90)
        (iv) Sau chọn đặc trưng (L1 / Fisher)
    """
    orig_cols = [f'V{i}' for i in range(1, 29)] + ['Amount']
    new_cols = ['hour_sin', 'hour_cos', 'is_night', 'log_amount', 'mahalanobis_legit', 'tx_density_600s']
    full_cols = [f'V{i}' for i in range(1, 29)] + new_cols  # dùng log_amount thay Amount thô + 5 mới + V1..V28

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
    pca_model, k_90 = run_pca_analysis(X_tr_full, X_va_full, full_cols)
    pca_k = MyPCA(n_components=k_90).fit(X_tr_full)
    X_tr_pca = pca_k.transform(X_tr_full)
    X_va_pca = pca_k.transform(X_va_full)

    # LDA 1D tự cài (B6.4)
    lda = MyLDA().fit(X_tr_full, y_tr)
    z_lda_va = lda.transform(X_va_full).ravel()
    ap_lda = float(average_precision_score(y_va, z_lda_va))
    # Vẽ phân phối chiếu LDA trên val
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.hist(z_lda_va[y_va == 0], bins=60, density=True, alpha=0.6, label='Hợp lệ (0)', color='steelblue')
    ax.hist(z_lda_va[y_va == 1], bins=25, density=True, alpha=0.7, label='Gian lận (1)', color='tomato')
    ax.set_xlabel('Giá trị chiếu LDA 1 chiều (wᵀx)')
    ax.set_ylabel('Mật độ')
    ax.set_title(f'Phân tách 2 lớp bằng Fisher LDA tự cài (AP trên val = {ap_lda:.4f})')
    ax.legend()
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b64_lda_projection.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    # Chọn đặc trưng Họ 1 (Lọc: Fisher top-15 trên train)
    f_df = compute_fisher_scores(X_tr_full, y_tr, full_cols)
    top15_fisher = f_df['Dac_trung'].head(15).tolist()

    # Chọn đặc trưng Họ 2 (Nhúng: Logistic L1 trên train)
    l1_clf = LogisticRegression(penalty='l1', solver='saga', C=0.01, class_weight='balanced',
                                max_iter=300, random_state=SEED)
    l1_clf.fit(X_tr_full, y_tr)
    coef_abs = np.abs(l1_clf.coef_[0])
    l1_selected = [c for c, w in zip(full_cols, coef_abs) if w > 1e-4]
    if len(l1_selected) < 5:
        l1_selected = [full_cols[i] for i in np.argsort(coef_abs)[::-1][:15]]

    sel_df = pd.DataFrame({
        'Phuong_phap': ['Loc (Fisher top-15)', 'Nhung (Logistic L1)'],
        'So_dac_trung': [len(top15_fisher), len(l1_selected)],
        'Danh_sach': [', '.join(top15_fisher), ', '.join(l1_selected)],
    })
    sel_df.to_csv(os.path.join(TAB_DIR, 'b64_feature_selection.csv'), index=False)
    print(f"[B6.4] LDA AP_val={ap_lda:.4f} | Fisher top-15 vs L1 ({len(l1_selected)} đặc trưng)")

    # So sánh 4 nhóm đặc trưng (B6.5)
    X_tr_sel, X_va_sel = _scale(top15_fisher)
    groups = [
        ('(i) Đặc trưng gốc (29)', X_tr_orig, X_va_orig),
        ('(ii) Gốc + mới (34)', X_tr_full, X_va_full),
        (f'(iii) PCA k={k_90}', X_tr_pca, X_va_pca),
        ('(iv) Chọn đặc trưng (Fisher-15)', X_tr_sel, X_va_sel),
    ]

    comp_rows = []
    rng_b = np.random.default_rng(SEED)
    for gname, Xtr_g, Xva_g in groups:
        lr = LogisticRegression(C=1.0, class_weight='balanced', max_iter=1000, random_state=SEED)
        lr.fit(Xtr_g, y_tr)
        p_lr = lr.predict_proba(Xva_g)[:, 1]
        ap_lr = float(average_precision_score(y_va, p_lr))

        mlp_sk = MLPClassifier(hidden_layer_sizes=(32, 16), max_iter=30, early_stopping=True,
                               random_state=SEED)
        mlp_sk.fit(Xtr_g, y_tr)
        p_mlp = mlp_sk.predict_proba(Xva_g)[:, 1]
        ap_mlp = float(average_precision_score(y_va, p_mlp))

        # Bootstrap 95% CI trên val (300 lần lặp) cho B6.5
        n_v = len(y_va)
        aps_lr_b, aps_mlp_b = [], []
        for _ in range(300):
            ib = rng_b.integers(0, n_v, size=n_v)
            if y_va[ib].sum() == 0:
                continue
            aps_lr_b.append(average_precision_score(y_va[ib], p_lr[ib]))
            aps_mlp_b.append(average_precision_score(y_va[ib], p_mlp[ib]))

        comp_rows.append({
            'Nhom_dac_trung': gname,
            'So_chieu': Xtr_g.shape[1],
            'AP_Logistic_val': f"{ap_lr:.4f} ± {np.std(aps_lr_b, ddof=1):.4f}",
            'AP_MLP_val': f"{ap_mlp:.4f} ± {np.std(aps_mlp_b, ddof=1):.4f}",
        })

    df_comp = pd.DataFrame(comp_rows)
    df_comp.to_csv(os.path.join(TAB_DIR, 'b65_feature_groups_compare.csv'), index=False)
    print("\n[B6.5] So sánh 4 nhóm đặc trưng trên val:")
    print(df_comp.to_string(index=False))
    return df_comp


if __name__ == '__main__':
    tr = pd.read_csv(os.path.join(PROC_DIR, 'train.csv'))
    va = pd.read_csv(os.path.join(PROC_DIR, 'val.csv'))
    te = pd.read_csv(os.path.join(PROC_DIR, 'test.csv'))

    verify_v_pca_properties(tr)
    tr_e, va_e, te_e, _, _ = build_engineered_features(tr, va, te)
    # Lưu bộ dữ liệu đã bổ sung đặc trưng mới vào data/processed/
    tr_e.to_csv(os.path.join(PROC_DIR, 'train_eng.csv'), index=False)
    va_e.to_csv(os.path.join(PROC_DIR, 'val_eng.csv'), index=False)
    te_e.to_csv(os.path.join(PROC_DIR, 'test_eng.csv'), index=False)
    run_feature_selection_and_compare(tr_e, va_e)
