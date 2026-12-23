"""
evaluate.py – Đánh giá tổng hợp, Yêu cầu R1–R4, Bootstrap CI, DeLong & Phân tích lỗi (Khối B8–B9)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Quy tắc nghiêm ngặt:
  - Mọi chọn ngưỡng (R2, F1, ngưỡng bất thường PCA), chọn k PCA (R4), so sánh R3 đều thực hiện trên VAL.
  - Tập TEST chỉ dùng MỘT LẦN DUY NHẤT để báo cáo bảng tổng hợp cuối cùng.
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import (
    average_precision_score, roc_auc_score, precision_recall_curve,
    roc_curve, brier_score_loss
)
from sklearn.calibration import calibration_curve
from sklearn.linear_model import LogisticRegression
from scipy.stats import chi2, norm

SEED = int(os.environ.get('SEED', 2037))
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, 'src'))

from optim_linear import AdamGD, balanced_class_weights, bootstrap_ap_stats
from perceptron import PLA, Pocket
from mlp import MLPNumPy
from features import MyPCA

FIG_DIR = os.path.join(ROOT_DIR, 'results', 'figures')
TAB_DIR = os.path.join(ROOT_DIR, 'results', 'tables')
PROC_DIR = os.path.join(ROOT_DIR, 'data', 'processed')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(TAB_DIR, exist_ok=True)


def precision_recall_at_k(y_true: np.ndarray, y_score: np.ndarray, frac: float):
    k = max(1, int(np.floor(frac * len(y_true))))
    idx = np.argsort(y_score)[::-1][:k]
    tp = int(y_true[idx].sum())
    prec = tp / k
    rec = tp / max(int(y_true.sum()), 1)
    return prec, rec


def best_f1_threshold(y_true: np.ndarray, y_score: np.ndarray, taus: np.ndarray) -> tuple:
    best_t, best_f1 = float(taus[0]), -1.0
    for t in taus:
        pr = (y_score >= t).astype(int)
        tp = int(((pr == 1) & (y_true == 1)).sum())
        fp = int(((pr == 1) & (y_true == 0)).sum())
        fn = int(((pr == 0) & (y_true == 1)).sum())
        f1 = (2.0 * tp) / max(2 * tp + fp + fn, 1)
        if f1 > best_f1:
            best_f1 = f1
            best_t = float(t)
    return best_t, float(best_f1)


def bootstrap_ap_ci(y_true: np.ndarray, y_score: np.ndarray, n_boot: int = 1000, seed: int = SEED):
    mean_ap, _, lo, hi = bootstrap_ap_stats(y_true, y_score, n_boot=n_boot, seed=seed)
    return mean_ap, lo, hi


def _delong_v10_v01(y_true: np.ndarray, scores: np.ndarray):
    pos = scores[y_true == 1]
    neg = scores[y_true == 0]
    m, n = len(pos), len(neg)
    neg_s = np.sort(neg)
    pos_s = np.sort(pos)
    less = np.searchsorted(neg_s, pos, side='left')
    le = np.searchsorted(neg_s, pos, side='right')
    v10 = 0.5 * (less + le) / n
    ge = m - np.searchsorted(pos_s, neg, side='left')
    gt = m - np.searchsorted(pos_s, neg, side='right')
    v01 = 0.5 * (gt + ge) / m
    return float(np.mean(v10)), v10, v01


def delong_roc_test(y_true: np.ndarray, s_a: np.ndarray, s_b: np.ndarray):
    """Kiểm định DeLong chính xác (Sun & Xu, 2014) so sánh hai ROC-AUC ghép cặp."""
    m = int((y_true == 1).sum())
    n = int((y_true == 0).sum())
    auc_a, v10_a, v01_a = _delong_v10_v01(y_true, s_a)
    auc_b, v10_b, v01_b = _delong_v10_v01(y_true, s_b)
    s10 = np.cov(v10_a, v10_b, ddof=1)
    s01 = np.cov(v01_a, v01_b, ddof=1)
    s_tot = s10 / m + s01 / n
    var_diff = float(s_tot[0, 0] + s_tot[1, 1] - 2.0 * s_tot[0, 1])
    z = (auc_a - auc_b) / np.sqrt(max(var_diff, 1e-18))
    p = float(2.0 * norm.sf(abs(z)))
    return float(auc_a - auc_b), float(z), p


def paired_bootstrap_mcnemar_delong(y_true: np.ndarray, s_a: np.ndarray, s_b: np.ndarray,
                                    tau_a: float, tau_b: float, n_boot: int = 1000, seed: int = SEED):
    """Kiểm định ghép cặp Bootstrap ΔAP (O(n) chính xác), DeLong ΔAUC và McNemar (Bonus +0,25)."""
    rng = np.random.default_rng(seed)
    n = len(y_true)
    ord_a = np.argsort(-s_a, kind='mergesort')
    ord_b = np.argsort(-s_b, kind='mergesort')
    fast_ok = bool(np.all(np.diff(s_a[ord_a]) < 0.0) and np.all(np.diff(s_b[ord_b]) < 0.0))
    ya_s, yb_s = y_true[ord_a], y_true[ord_b]
    diffs = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        if fast_ok:
            c = np.bincount(idx, minlength=n)
            ca, cb = c[ord_a], c[ord_b]
            cpa, cpb = ca * ya_s, cb * yb_s
            pa = int(cpa.sum())
            if pa == 0:
                continue
            ma, mb = cpa > 0, cpb > 0
            ap_a = float(np.sum((cpa[ma] / pa) * (np.cumsum(cpa)[ma] / np.cumsum(ca)[ma])))
            ap_b = float(np.sum((cpb[mb] / int(cpb.sum())) * (np.cumsum(cpb)[mb] / np.cumsum(cb)[mb])))
            diffs.append(ap_a - ap_b)
        else:
            if y_true[idx].sum() == 0:
                continue
            diffs.append(average_precision_score(y_true[idx], s_a[idx]) - average_precision_score(y_true[idx], s_b[idx]))
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    p_boot = float(2.0 * min(np.mean(np.array(diffs) <= 0), np.mean(np.array(diffs) >= 0)))

    d_auc, z_delong, p_delong = delong_roc_test(y_true, s_a, s_b)

    # McNemar ở ngưỡng tối ưu F1 chọn trên val
    ok_a = (s_a >= tau_a).astype(int) == y_true
    ok_b = (s_b >= tau_b).astype(int) == y_true
    n01 = int((~ok_a & ok_b).sum())   # MLP sai, Logistic đúng
    n10 = int((ok_a & ~ok_b).sum())   # MLP đúng, Logistic sai
    stat = ((abs(n01 - n10) - 1.0) ** 2) / max(n01 + n10, 1)
    p_mcnemar = float(1.0 - chi2.cdf(stat, df=1))
    return {
        'delta_AP_mean': round(float(np.mean(diffs)), 4),
        'CI_95_low': round(float(lo), 4),
        'CI_95_high': round(float(hi), 4),
        'p_bootstrap': round(p_boot, 4),
        'delta_AUC': round(d_auc, 4),
        'DeLong_z': round(z_delong, 4),
        'DeLong_p': round(p_delong, 4),
        'tau_MLP_valF1': round(tau_a, 4),
        'tau_LR_valF1': round(tau_b, 4),
        'McNemar_n01': n01,
        'McNemar_n10': n10,
        'McNemar_chi2': round(float(stat), 4),
        'McNemar_p': round(p_mcnemar, 4),
    }


def compute_psi(expected: np.ndarray, actual: np.ndarray, bins: int = 10) -> float:
    """Population Stability Index (PSI) đo trôi phân phối."""
    qs = np.percentile(expected, np.linspace(0, 100, bins + 1))
    qs[0], qs[-1] = -np.inf, np.inf
    qs = np.unique(qs)
    e_cnt = np.histogram(expected, bins=qs)[0] / max(len(expected), 1)
    a_cnt = np.histogram(actual, bins=qs)[0] / max(len(actual), 1)
    e_cnt = np.clip(e_cnt, 1e-6, 1.0)
    a_cnt = np.clip(a_cnt, 1e-6, 1.0)
    return float(np.sum((a_cnt - e_cnt) * np.log(a_cnt / e_cnt)))


def smote_numpy(X_pos: np.ndarray, n_synthetic: int, k: int = 5, seed: int = SEED) -> np.ndarray:
    """SMOTE tự cài đặt bằng NumPy cho lớp thiểu số (R3)."""
    rng = np.random.default_rng(seed)
    n_p = len(X_pos)
    diff = X_pos[:, None, :] - X_pos[None, :, :]
    dists = np.sum(diff * diff, axis=2)
    np.fill_diagonal(dists, np.inf)
    nn_idx = np.argsort(dists, axis=1)[:, :k]

    base_choices = rng.integers(0, n_p, size=n_synthetic)
    nbr_cols = rng.integers(0, k, size=n_synthetic)
    alpha = rng.random(size=(n_synthetic, 1))
    nbr_choices = nn_idx[base_choices, nbr_cols]
    X_syn = X_pos[base_choices] + alpha * (X_pos[nbr_choices] - X_pos[base_choices])
    return X_syn


def run_all_evaluation():
    tr_df = pd.read_csv(os.path.join(PROC_DIR, 'train_eng.csv'))
    va_df = pd.read_csv(os.path.join(PROC_DIR, 'val_eng.csv'))
    te_df = pd.read_csv(os.path.join(PROC_DIR, 'test_eng.csv'))

    feat_cols = [f'V{i}' for i in range(1, 29)] + [
        'log_amount', 'hour_sin', 'hour_cos', 'is_night', 'mahalanobis_legit', 'tx_density_600s'
    ]
    orig_cols = [f'V{i}' for i in range(1, 29)] + ['Amount']

    def _get_xy(cols):
        Xtr_r = tr_df[cols].to_numpy(dtype=np.float64)
        Xva_r = va_df[cols].to_numpy(dtype=np.float64)
        Xte_r = te_df[cols].to_numpy(dtype=np.float64)
        mu = Xtr_r.mean(axis=0)
        sd = np.where(Xtr_r.std(axis=0, ddof=1) < 1e-12, 1.0, Xtr_r.std(axis=0, ddof=1))
        return (Xtr_r - mu) / sd, (Xva_r - mu) / sd, (Xte_r - mu) / sd

    X_tr, X_va, X_te = _get_xy(feat_cols)
    X_tr_orig, X_va_orig, X_te_orig = _get_xy(orig_cols)
    y_tr = tr_df['Class'].to_numpy(dtype=int)
    y_va = va_df['Class'].to_numpy(dtype=int)
    y_te = te_df['Class'].to_numpy(dtype=int)
    amt_va = va_df['Amount'].to_numpy(dtype=np.float64)
    amt_te = te_df['Amount'].to_numpy(dtype=np.float64)

    n0, n1 = int((y_tr == 0).sum()), int((y_tr == 1).sum())
    cw_lr = balanced_class_weights(y_tr)
    cw_mlp = {0: 1.0, 1: min(50.0, float(n0) / float(n1))}

    # ── Huấn luyện các mô hình trên train (chỉ chọn siêu tham số/ngưỡng từ val)
    lr_orig = AdamGD(lr=0.05, lam=1e-4, max_iter=1500, tol=1e-7, class_weight=cw_lr, seed=SEED).fit(X_tr_orig, y_tr)
    lr_eng = AdamGD(lr=0.05, lam=1e-4, max_iter=1500, tol=1e-7, class_weight=cw_lr, seed=SEED).fit(X_tr, y_tr)
    pla = PLA(eta=1.0, max_iter=15, shuffle=True, seed=SEED).fit(X_tr, y_tr)
    pocket = Pocket(eta=1.0, max_iter=300, shuffle=True, seed=SEED).fit(X_tr, y_tr)
    mlp = MLPNumPy([X_tr.shape[1], 64, 32, 1], activation='relu', init='he', lr=1e-3, lam=1e-4,
                   dropout_rate=0.0, optimizer='adam', batch_size=1024, max_epochs=25, patience=6,
                   class_weight=cw_mlp, seed=SEED)
    mlp.fit(X_tr, y_tr, X_va, y_va)

    # ── R4a: PCA Anomaly Detection (học CHỈ trên giao dịch hợp lệ của train) ──
    X_tr_legit = X_tr[y_tr == 0]
    r4_val_rows = []
    best_k, best_spe_ap = 10, -1.0
    for k in [2, 5, 10, 15, 20, 25, 28, 30]:
        pk = MyPCA(n_components=k).fit(X_tr_legit)
        Z_v = pk.transform(X_va)
        spe_v = np.sum((X_va - pk.inverse_transform(Z_v)) ** 2, axis=1)
        lam_k = np.maximum(pk.explained_variance_, 1e-9)
        t2_v = np.sum((Z_v ** 2) / lam_k, axis=1)

        ap_spe_v = float(average_precision_score(y_va, spe_v))
        auc_spe_v = float(roc_auc_score(y_va, spe_v))
        ap_t2_v = float(average_precision_score(y_va, t2_v))
        auc_t2_v = float(roc_auc_score(y_va, t2_v))

        tau_spe_p99 = float(np.percentile(spe_v, 99.0))
        pr_spe = (spe_v >= tau_spe_p99).astype(int)
        tp_s = int(((pr_spe == 1) & (y_va == 1)).sum())
        p_s_val = tp_s / max(int(pr_spe.sum()), 1)
        r_s_val = tp_s / max(int(y_va.sum()), 1)
        f1_s_val = 2.0 * p_s_val * r_s_val / max(p_s_val + r_s_val, 1e-12)

        r4_val_rows.append({
            'k': int(k),
            'Ty_le_phuong_sai_tich_luy_%': round(float(pk.explained_variance_ratio_.sum() * 100.0), 2),
            'AP_val_SPE': round(ap_spe_v, 4),
            'AUC_val_SPE': round(auc_spe_v, 4),
            'AP_val_T2': round(ap_t2_v, 4),
            'AUC_val_T2': round(auc_t2_v, 4),
            'tau_SPE_p99_val': round(tau_spe_p99, 4),
            'R_SPE_p99_val': round(r_s_val, 4),
            'F1_SPE_p99_val': round(f1_s_val, 4),
        })
        if ap_spe_v > best_spe_ap:
            best_spe_ap, best_k = ap_spe_v, k

    pd.DataFrame(r4_val_rows).to_csv(os.path.join(TAB_DIR, 'r4_pca_val_selection.csv'), index=False)

    pca_best = MyPCA(n_components=best_k).fit(X_tr_legit)
    Z_va_pca = pca_best.transform(X_va)
    spe_va = np.sum((X_va - pca_best.inverse_transform(Z_va_pca)) ** 2, axis=1)
    lam_eig = np.maximum(pca_best.explained_variance_, 1e-9)
    t2_va = np.sum((Z_va_pca ** 2) / lam_eig, axis=1)

    Z_te_pca = pca_best.transform(X_te)
    spe_te = np.sum((X_te - pca_best.inverse_transform(Z_te_pca)) ** 2, axis=1)
    t2_te = np.sum((Z_te_pca ** 2) / lam_eig, axis=1)

    # Chọn ngưỡng bất thường trên val cho k tối ưu và đánh giá trên test
    tau_spe_p99 = float(np.percentile(spe_va, 99.0))
    tau_spe_f1, _ = best_f1_threshold(y_va, spe_va, np.percentile(spe_va, np.linspace(95.0, 99.95, 60)))
    tau_t2_p99 = float(np.percentile(t2_va, 99.0))
    tau_t2_f1, _ = best_f1_threshold(y_va, t2_va, np.percentile(t2_va, np.linspace(95.0, 99.95, 60)))
    r4_thr_rows = []
    for stat_name, sc_va, sc_te, t_name, t_val in [
        (f'SPE (k={best_k})', spe_va, spe_te, 'p99 trên val (~1% cảnh báo)', tau_spe_p99),
        (f'SPE (k={best_k})', spe_va, spe_te, 'F1-max trên val', tau_spe_f1),
        (f'T² (k={best_k})', t2_va, t2_te, 'p99 trên val (~1% cảnh báo)', tau_t2_p99),
        (f'T² (k={best_k})', t2_va, t2_te, 'F1-max trên val', tau_t2_f1),
    ]:
        pr_te = (sc_te >= t_val).astype(int)
        tp = int(((pr_te == 1) & (y_te == 1)).sum())
        p_t = tp / max(int(pr_te.sum()), 1)
        r_t = tp / max(int(y_te.sum()), 1)
        f1_t = 2.0 * p_t * r_t / max(p_t + r_t, 1e-12)
        r4_thr_rows.append({
            'Thong_ke': stat_name,
            'Cach_chon_nguong_val': t_name,
            'tau_val': round(t_val, 4),
            'Canh_bao_test': int(pr_te.sum()),
            'Precision_test': round(p_t, 4),
            'Recall_test': round(r_t, 4),
            'F1_test': round(f1_t, 4),
        })
    pd.DataFrame(r4_thr_rows).to_csv(os.path.join(TAB_DIR, 'r4_pca_thresholds.csv'), index=False)

    # ── R3: Xử lý mất cân bằng & Hiệu chỉnh xác suất [4] (trên val) ──────────
    rng = np.random.default_rng(SEED)
    # (1) Trọng số lớp
    lr_w = LogisticRegression(C=1.0, class_weight='balanced', max_iter=1000, random_state=SEED).fit(X_tr, y_tr)
    p_w = lr_w.predict_proba(X_va)[:, 1]

    # (2) Undersampling lớp 0 với tỉ lệ beta = 0.05
    beta = 0.05
    idx0 = np.flatnonzero(y_tr == 0)
    idx1 = np.flatnonzero(y_tr == 1)
    keep0 = rng.choice(idx0, size=int(beta * len(idx0)), replace=False)
    idx_us = np.concatenate([keep0, idx1])
    lr_us = LogisticRegression(C=1.0, max_iter=1000, random_state=SEED).fit(X_tr[idx_us], y_tr[idx_us])
    ps_us = np.clip(lr_us.predict_proba(X_va)[:, 1], 1e-12, 1.0 - 1e-12)
    # Công thức hiệu chỉnh [4]: p = beta*ps / (beta*ps - ps + 1)
    p_us_cal = (beta * ps_us) / (beta * ps_us - ps_us + 1.0)
    ps_us_te = np.clip(lr_us.predict_proba(X_te)[:, 1], 1e-12, 1.0 - 1e-12)
    p_us_cal_te = (beta * ps_us_te) / (beta * ps_us_te - ps_us_te + 1.0)

    # (3a) Oversampling ngẫu nhiên lớp 1 (×20)
    over1 = rng.choice(idx1, size=len(idx1) * 20, replace=True)
    idx_os = np.concatenate([idx0, over1])
    lr_os = LogisticRegression(C=1.0, max_iter=1000, random_state=SEED).fit(X_tr[idx_os], y_tr[idx_os])
    p_os = lr_os.predict_proba(X_va)[:, 1]

    # (3b) SMOTE tự cài đặt bằng NumPy (k=5, sinh 20 lần số mẫu gian lận)
    X_syn = smote_numpy(X_tr[idx1], n_synthetic=len(idx1) * 20, k=5, seed=SEED)
    X_smote = np.vstack([X_tr, X_syn])
    y_smote = np.concatenate([y_tr, np.ones(len(X_syn), dtype=int)])
    lr_smote = LogisticRegression(C=1.0, max_iter=1000, random_state=SEED).fit(X_smote, y_smote)
    p_smote = lr_smote.predict_proba(X_va)[:, 1]

    r3_rows = []
    for name, probs in [
        ('BCE trọng số lớp (balanced)', p_w),
        (f'Undersampling (β={beta}, chưa hiệu chỉnh)', ps_us),
        (f'Undersampling (β={beta}, đã hiệu chỉnh [4])', p_us_cal),
        ('Oversampling ngẫu nhiên (×20)', p_os),
        ('SMOTE tự cài NumPy (k=5, ×20)', p_smote),
    ]:
        r3_rows.append({
            'Phuong_phap': name,
            'AP_val': round(float(average_precision_score(y_va, probs)), 4),
            'ROC_AUC_val': round(float(roc_auc_score(y_va, probs)), 4),
            'Brier_score_val': round(float(brier_score_loss(y_va, probs)), 6),
        })
    pd.DataFrame(r3_rows).to_csv(os.path.join(TAB_DIR, 'r3_imbalance_calibration.csv'), index=False)

    # Vẽ Reliability diagram R3 với strategy='uniform', n_bins=6 (tránh dồn điểm ở (0,0))
    fig, ax = plt.subplots(figsize=(6.8, 4.6))
    ax.plot([0, 1], [0, 1], 'k--', lw=1.2, label='Hiệu chỉnh hoàn hảo (y = x)')
    styles = [('o-', '#d62728'), ('s-', '#2ca02c'), ('^-', '#1f77b4'), ('D--', '#9467bd')]
    for (lbl, probs), (fmt, col) in zip([
        ('Undersampling chưa hiệu chỉnh', ps_us),
        ('Undersampling đã hiệu chỉnh [4]', p_us_cal),
        ('BCE trọng số lớp', p_w),
        ('SMOTE tự cài (×20)', p_smote),
    ], styles):
        pt, pp = calibration_curve(y_va, probs, n_bins=6, strategy='uniform')
        ax.plot(pp, pt, fmt, color=col, lw=1.8, markersize=5, label=lbl)
    ax.set_xlabel('Xác suất dự báo trung bình theo bin đều')
    ax.set_ylabel('Tỉ lệ gian lận thực tế trong bin')
    ax.set_title('Biểu đồ độ tin cậy (Reliability Diagram, 6 bin đều) trên val – R3')
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.legend(fontsize=8.5, loc='upper left')
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_r3_reliability.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    # ── R2: Ngưỡng theo chi phí (chọn τ trên VAL, báo cáo trên TEST) ─────────
    p_mlp_va = mlp.predict_proba(X_va)
    p_mlp_te = mlp.predict_proba(X_te)
    p_lr_va = lr_eng.predict_proba(X_va)
    p_lr_te = lr_eng.predict_proba(X_te)

    taus = np.unique(np.concatenate([
        np.linspace(0.01, 0.90, 90),
        np.linspace(0.905, 0.999, 48),
    ]))
    tau_f1, _ = best_f1_threshold(y_va, p_mlp_va, taus)
    tau_lr_f1, _ = best_f1_threshold(y_va, p_lr_va, taus)

    r2_rows = []
    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    cols_r2 = ['#1f77b4', '#ff7f0e', '#d62728']
    for c_cost, col in zip([2.0, 5.0, 10.0], cols_r2):
        costs_va = [float(amt_va[(p_mlp_va < t) & (y_va == 1)].sum() + c_cost * (p_mlp_va >= t).sum()) for t in taus]
        idx_min = int(np.argmin(costs_va))
        tau_opt = float(taus[idx_min])
        min_c_va = costs_va[idx_min]
        ax.plot(taus, costs_va, color=col, lw=1.8, label=f'c={int(c_cost)} EUR (τ*={tau_opt:.3f})')
        ax.scatter([tau_opt], [min_c_va], color=col, s=45, zorder=5)

        for t_name, t_val in [
            (f'MLP τ* tối ưu val (c={int(c_cost)})', tau_opt),
            ('MLP τ = 0,5 (mặc định)', 0.5),
            (f'MLP τ_F1 ({tau_f1:.3f})', tau_f1),
        ]:
            cost_te = float(amt_te[(p_mlp_te < t_val) & (y_te == 1)].sum() + c_cost * (p_mlp_te >= t_val).sum())
            n_alerts = int((p_mlp_te >= t_val).sum())
            tp_te = int(((p_mlp_te >= t_val) & (y_te == 1)).sum())
            r2_rows.append({
                'c': int(c_cost),
                'Loai_nguong': t_name,
                'tau': f'{t_val:.3f}',
                'So_canh_bao_test': n_alerts,
                'TP_test': tp_te,
                'Chi_phi_test_EUR': round(cost_te, 2),
            })

        # Đối chiếu luật Bayes cá thể hóa bằng xác suất đã hiệu chỉnh [4]: p_cal * Amount_i > c
        pred_bayes_te = (p_us_cal_te * amt_te > c_cost)
        cost_bayes_te = float(amt_te[(~pred_bayes_te) & (y_te == 1)].sum() + c_cost * pred_bayes_te.sum())
        r2_rows.append({
            'c': int(c_cost),
            'Loai_nguong': f'Bayes [4]: p_cal·Amount > {int(c_cost)}',
            'tau': 'cá thể hóa',
            'So_canh_bao_test': int(pred_bayes_te.sum()),
            'TP_test': int((pred_bayes_te & (y_te == 1)).sum()),
            'Chi_phi_test_EUR': round(cost_bayes_te, 2),
        })

    ax.set_xlabel('Ngưỡng quyết định τ')
    ax.set_ylabel('Tổng chi phí kỳ vọng trên val (EUR)')
    ax.set_title('Đường chi phí theo ngưỡng τ và độ nhạy c ∈ {2, 5, 10} EUR (MLP) – R2')
    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_r2_cost_curve.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    pd.DataFrame(r2_rows).to_csv(os.path.join(TAB_DIR, 'r2_cost_threshold.csv'), index=False)

    # ── R4b: Đường cong AP của MLP theo tỉ lệ nhãn gian lận (5 seed) ────────
    fracs = [0.10, 0.25, 0.50, 1.00]
    seeds5 = [SEED + i for i in range(5)]
    r4_rows = []
    idx0_tr = np.flatnonzero(y_tr == 0)
    idx1_tr = np.flatnonzero(y_tr == 1)
    for fr in fracs:
        aps = []
        for s in seeds5:
            r_s = np.random.default_rng(s)
            k_pos = max(5, int(np.round(fr * len(idx1_tr))))
            sel_pos = r_s.choice(idx1_tr, size=k_pos, replace=False)
            idx_sub = np.concatenate([idx0_tr, sel_pos])
            m_sub = MLPNumPy([X_tr.shape[1], 64, 32, 1], activation='relu', init='he', lr=1e-3, lam=1e-4,
                             optimizer='adam', batch_size=2048, max_epochs=12, patience=4,
                             class_weight=cw_mlp, seed=s).fit(X_tr[idx_sub], y_tr[idx_sub], X_va, y_va)
            aps.append(float(average_precision_score(y_te, m_sub.predict_proba(X_te))))
        r4_rows.append({
            'Ti_le_nhan_gian_lan': f'{int(fr*100)}%',
            'So_mau_gian_lan_train': k_pos,
            'AP_test_TB': round(float(np.mean(aps)), 4),
            'AP_test_SD': round(float(np.std(aps, ddof=1)), 4),
        })
    df_r4 = pd.DataFrame(r4_rows)
    df_r4.to_csv(os.path.join(TAB_DIR, 'r4_label_fraction.csv'), index=False)

    fig, ax = plt.subplots(figsize=(6.8, 4.0))
    ax.errorbar([10, 25, 50, 100], df_r4['AP_test_TB'], yerr=df_r4['AP_test_SD'],
                fmt='o-', capsize=5, lw=1.8, color='#1f77b4')
    ax.set_xlabel('Tỉ lệ nhãn gian lận dùng huấn luyện (%)')
    ax.set_ylabel('AP trên test (TB ± SD, 5 seed)')
    ax.set_title('Độ nhạy của MLP theo số lượng nhãn gian lận – R4')
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_r4_label_fraction.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    # ── R1 & B9.1: ĐÁNH GIÁ CUỐI CÙNG TRÊN TẬP TEST (MỘT LẦN DUY NHẤT) ─────────
    s_base = np.zeros(len(y_te))
    s_pla = pla.decision_function(X_te)
    s_poc = pocket.decision_function(X_te, use_best=True)
    s_lr_orig = lr_orig.predict_proba(X_te_orig)
    s_lr_eng = p_lr_te
    s_mlp = p_mlp_te

    models_test = [
        ('Cơ sở: Luôn đoán hợp lệ', s_base),
        ('PLA (tự cài)', s_pla),
        ('Pocket (tự cài)', s_poc),
        ('Logistic tự cài (biến gốc)', s_lr_orig),
        ('Logistic tự cài (gốc + mới)', s_lr_eng),
        ('MLP NumPy [64, 32] (tự cài)', s_mlp),
        (f'PCA Anomaly SPE (k={best_k})', spe_te),
        (f'PCA Anomaly T² (k={best_k})', t2_te),
    ]

    summary_rows = []
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.8))
    for mname, sc in models_test:
        ap = float(average_precision_score(y_te, sc)) if np.ptp(sc) > 0 else float(y_te.mean())
        auc = float(roc_auc_score(y_te, sc)) if np.ptp(sc) > 0 else 0.5
        if np.ptp(sc) > 0:
            _, ci_lo, ci_hi = bootstrap_ap_ci(y_te, sc, n_boot=1000, seed=SEED)
        else:
            ci_lo, ci_hi = ap, ap
        p01, r01 = precision_recall_at_k(y_te, sc, 0.001)
        p05, r05 = precision_recall_at_k(y_te, sc, 0.005)
        p10, r10 = precision_recall_at_k(y_te, sc, 0.010)
        summary_rows.append({
            'Mo_hinh': mname,
            'AP_test': round(ap, 4),
            'CI_95': f'[{ci_lo:.4f}; {ci_hi:.4f}]',
            'ROC_AUC': round(auc, 4),
            'P_0.1%': round(p01, 4), 'R_0.1%': round(r01, 4),
            'P_0.5%': round(p05, 4), 'R_0.5%': round(r05, 4),
            'P_1%': round(p10, 4), 'R_1%': round(r10, 4),
        })
        if np.ptp(sc) > 0:
            pr_c, rc_c, _ = precision_recall_curve(y_te, sc)
            fpr, tpr, _ = roc_curve(y_te, sc)
            ls = '--' if 'PCA' in mname or 'PLA' in mname else '-'
            axes[0].plot(rc_c, pr_c, ls=ls, lw=1.5, label=f'{mname} (AP={ap:.3f})')
            axes[1].plot(fpr, tpr, ls=ls, lw=1.5, label=f'{mname} (AUC={auc:.3f})')

    axes[0].axhline(y_te.mean(), color='gray', ls=':', lw=1.0, label=f'Cơ sở ngẫu nhiên ({y_te.mean():.4f})')
    axes[1].plot([0, 1], [0, 1], color='gray', ls=':', lw=1.0, label='Cơ sở ngẫu nhiên (0.500)')
    axes[0].set_xlabel('Recall'); axes[0].set_ylabel('Precision')
    axes[0].set_title('Đường cong Precision–Recall (Test)'); axes[0].legend(fontsize=7.0, loc='upper right'); axes[0].grid(alpha=0.3)
    axes[1].set_xlabel('FPR'); axes[1].set_ylabel('TPR (Recall)')
    axes[1].set_title('Đường cong ROC (Test)'); axes[1].legend(fontsize=7.0, loc='lower right'); axes[1].grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_r1_pr_roc.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    df_sum = pd.DataFrame(summary_rows)
    df_sum.to_csv(os.path.join(TAB_DIR, 'b91_test_summary.csv'), index=False)
    print("\n[B9.1 / R1] Bảng tổng hợp trên tập TEST:")
    print(df_sum.to_string(index=False))

    # Kiểm định ghép cặp giữa MLP tự cài và Logistic tự cài (ngưỡng val-F1)
    paired = paired_bootstrap_mcnemar_delong(y_te, s_mlp, s_lr_eng, tau_a=tau_f1, tau_b=tau_lr_f1)
    pd.DataFrame([paired]).to_csv(os.path.join(TAB_DIR, 'b91_paired_test.csv'), index=False)
    print("\n[Bonus] Kiểm định ghép cặp MLP vs Logistic:")
    print(paired)

    # ── B9.2: 10 mẫu dự đoán sai tiêu biểu trên test & PSI ───────────────────
    err_cols = ['Time', 'Amount', 'V17', 'V14', 'V12', 'mahalanobis_legit', 'tx_density_600s', 'Class']
    err_df = te_df[err_cols].copy()
    err_df['Hour'] = np.round((err_df['Time'] / 3600.0) % 24.0, 2)
    err_df['p_mlp'] = np.round(s_mlp, 4)
    for c in ['Amount', 'V17', 'V14', 'V12', 'mahalanobis_legit']:
        err_df[c] = np.round(err_df[c], 4)
    fp_top5 = err_df[err_df['Class'] == 0].sort_values('p_mlp', ascending=False).head(5).copy()
    fp_top5['Loai_loi'] = 'FP (báo nhầm)'
    fn_top5 = err_df[err_df['Class'] == 1].sort_values('p_mlp', ascending=True).head(5).copy()
    fn_top5['Loai_loi'] = 'FN (bỏ sót)'
    out_err = pd.concat([fp_top5, fn_top5], ignore_index=True)[
        ['Loai_loi', 'Time', 'Hour', 'Amount', 'V17', 'V14', 'V12', 'mahalanobis_legit', 'tx_density_600s', 'Class', 'p_mlp']
    ]
    out_err.to_csv(os.path.join(TAB_DIR, 'b92_error_10_samples.csv'), index=False)

    psi_rows = []
    for col in ['V17', 'V14', 'V12', 'V4', 'Amount', 'mahalanobis_legit', 'tx_density_600s']:
        psi_rows.append({
            'Dac_trung': col,
            'PSI_train_val': round(compute_psi(tr_df[col].to_numpy(), va_df[col].to_numpy()), 4),
            'PSI_train_test': round(compute_psi(tr_df[col].to_numpy(), te_df[col].to_numpy()), 4),
        })
    psi_rows.append({
        'Dac_trung': 'p_mlp (điểm mô hình)',
        'PSI_train_val': round(compute_psi(mlp.predict_proba(X_tr), p_mlp_va), 4),
        'PSI_train_test': round(compute_psi(mlp.predict_proba(X_tr), p_mlp_te), 4),
    })
    pd.DataFrame(psi_rows).to_csv(os.path.join(TAB_DIR, 'b92_psi_drift.csv'), index=False)
    print("✓ Hoàn tất evaluate.py")


if __name__ == '__main__':
    run_all_evaluation()
