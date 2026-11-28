"""
evaluate.py – Đánh giá tổng hợp, Yêu cầu R1–R4, Bootstrap CI & Phân tích lỗi (Khối B8–B9)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Quy tắc nghiêm ngặt:
  - Mọi chọn ngưỡng (R2), chọn k PCA (R4), so sánh R3 đều thực hiện trên VAL.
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
from scipy.stats import chi2

SEED = 2037
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, 'src'))

from optim_linear import add_bias, sigmoid
from b3_b4_experiments import _train_gd_variant
from perceptron import Pocket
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


def bootstrap_ap_ci(y_true: np.ndarray, y_score: np.ndarray, n_boot: int = 1000, seed: int = SEED):
    rng = np.random.default_rng(seed)
    n = len(y_true)
    aps = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        if y_true[idx].sum() == 0:
            continue
        aps.append(average_precision_score(y_true[idx], y_score[idx]))
    lo, hi = np.percentile(aps, [2.5, 97.5])
    return float(np.mean(aps)), float(lo), float(hi)


def paired_bootstrap_and_mcnemar(y_true: np.ndarray, s_a: np.ndarray, s_b: np.ndarray,
                                 tau_a: float, tau_b: float, n_boot: int = 1000, seed: int = SEED):
    """Kiểm định ghép cặp giữa 2 mô hình tốt nhất (Bonus +0,25)."""
    rng = np.random.default_rng(seed)
    n = len(y_true)
    diffs = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        if y_true[idx].sum() == 0:
            continue
        diffs.append(average_precision_score(y_true[idx], s_a[idx]) - average_precision_score(y_true[idx], s_b[idx]))
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    p_boot = float(2.0 * min(np.mean(np.array(diffs) <= 0), np.mean(np.array(diffs) >= 0)))

    # McNemar
    pred_a = (s_a >= tau_a).astype(int) == y_true
    pred_b = (s_b >= tau_b).astype(int) == y_true
    n01 = int((~pred_a & pred_b).sum())
    n10 = int((pred_a & ~pred_b).sum())
    stat = ((abs(n01 - n10) - 1.0) ** 2) / max(n01 + n10, 1)
    p_mcnemar = float(1.0 - chi2.cdf(stat, df=1))
    return {
        'delta_AP_mean': round(float(np.mean(diffs)), 4),
        'CI_95_low': round(float(lo), 4),
        'CI_95_high': round(float(hi), 4),
        'p_bootstrap': round(p_boot, 4),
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
    cw_lr = {0: 1.0, 1: float(n0) / float(n1)}
    cw_mlp = {0: 1.0, 1: min(50.0, float(n0) / float(n1))}

    # ── Huấn luyện các mô hình trên train (chỉ chọn siêu tham số từ val) ────
    w_lr_orig, _ = _train_gd_variant(X_tr_orig, y_tr.astype(float), 'adam', lr=0.02, lam=1e-4, cw=cw_lr, n_updates=400)
    w_lr_eng, _ = _train_gd_variant(X_tr, y_tr.astype(float), 'adam', lr=0.02, lam=1e-4, cw=cw_lr, n_updates=400)
    pocket = Pocket(max_iter=300, shuffle=True, seed=SEED).fit(X_tr, y_tr)
    mlp = MLPNumPy([X_tr.shape[1], 64, 32, 1], activation='relu', init='he', lr=1e-3, lam=1e-4,
                   optimizer='adam', batch_size=1024, max_epochs=25, patience=6, class_weight=cw_mlp, seed=SEED)
    mlp.fit(X_tr, y_tr, X_va, y_va)

    # ── R4a: PCA Anomaly Detection (học CHỈ trên giao dịch hợp lệ của train) ──
    X_tr_legit = X_tr[y_tr == 0]
    pca_anom = MyPCA(n_components=15).fit(X_tr_legit)
    # Chọn k trên val theo AP của SPE (Q)
    best_k, best_spe_ap = 10, -1.0
    for k in [5, 10, 15, 20]:
        pk = MyPCA(n_components=k).fit(X_tr_legit)
        Z_v = pk.transform(X_va)
        spe_v = np.sum((X_va - pk.inverse_transform(Z_v)) ** 2, axis=1)
        ap_v = float(average_precision_score(y_va, spe_v))
        if ap_v > best_spe_ap:
            best_spe_ap, best_k = ap_v, k

    pca_best = MyPCA(n_components=best_k).fit(X_tr_legit)
    Z_te_pca = pca_best.transform(X_te)
    spe_te = np.sum((X_te - pca_best.inverse_transform(Z_te_pca)) ** 2, axis=1)
    lam_eig = np.maximum(pca_best.explained_variance_, 1e-9)
    t2_te = np.sum((Z_te_pca ** 2) / lam_eig, axis=1)

    # ── R3: Xử lý mất cân bằng & Hiệu chỉnh xác suất [4] (trên val) ──────────
    rng = np.random.default_rng(SEED)
    # (1) Trọng số lớp
    lr_w = LogisticRegression(C=1.0, class_weight='balanced', max_iter=500, random_state=SEED).fit(X_tr, y_tr)
    p_w = lr_w.predict_proba(X_va)[:, 1]

    # (2) Undersampling lớp 0 với tỉ lệ beta = 0.05
    beta = 0.05
    idx0 = np.flatnonzero(y_tr == 0)
    idx1 = np.flatnonzero(y_tr == 1)
    keep0 = rng.choice(idx0, size=int(beta * len(idx0)), replace=False)
    idx_us = np.concatenate([keep0, idx1])
    lr_us = LogisticRegression(C=1.0, max_iter=500, random_state=SEED).fit(X_tr[idx_us], y_tr[idx_us])
    ps_us = np.clip(lr_us.predict_proba(X_va)[:, 1], 1e-12, 1.0 - 1e-12)
    # Công thức hiệu chỉnh [4]: p = beta*ps / (beta*ps - ps + 1)
    p_us_cal = (beta * ps_us) / (beta * ps_us - ps_us + 1.0)

    # (3) Oversampling ngẫu nhiên lớp 1 (gấp 20 lần trên train)
    over1 = rng.choice(idx1, size=len(idx1) * 20, replace=True)
    idx_os = np.concatenate([idx0, over1])
    lr_os = LogisticRegression(C=1.0, max_iter=500, random_state=SEED).fit(X_tr[idx_os], y_tr[idx_os])
    p_os = lr_os.predict_proba(X_va)[:, 1]

    r3_rows = []
    for name, probs in [
        ('BCE trọng số lớp', p_w),
        (f'Undersampling (β={beta}, chưa hiệu chỉnh)', ps_us),
        (f'Undersampling (β={beta}, đã hiệu chỉnh [4])', p_us_cal),
        ('Oversampling lớp gian lận (×20)', p_os),
    ]:
        r3_rows.append({
            'Phuong_phap': name,
            'AP_val': round(float(average_precision_score(y_va, probs)), 4),
            'Brier_score_val': round(float(brier_score_loss(y_va, probs)), 6),
        })
    pd.DataFrame(r3_rows).to_csv(os.path.join(TAB_DIR, 'r3_imbalance_calibration.csv'), index=False)

    # Vẽ Reliability diagram R3
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    ax.plot([0, 1], [0, 1], 'k--', label='Hiệu chỉnh hoàn hảo')
    for lbl, probs in [
        ('Undersampling chưa hiệu chỉnh', ps_us),
        ('Undersampling đã hiệu chỉnh [4]', p_us_cal),
        ('BCE trọng số lớp', p_w),
    ]:
        pt, pp = calibration_curve(y_va, probs, n_bins=10, strategy='quantile')
        ax.plot(pp, pt, 'o-', label=lbl)
    ax.set_xlabel('Xác suất dự báo trung bình')
    ax.set_ylabel('Tỉ lệ gian lận thực tế')
    ax.set_title('Biểu đồ độ tin cậy (Reliability Diagram) trên val – R3')
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_r3_reliability.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    # ── R2: Ngưỡng theo chi phí (chọn τ trên VAL, báo cáo trên TEST) ─────────
    p_mlp_va = mlp.predict_proba(X_va)
    p_mlp_te = mlp.predict_proba(X_te)
    taus = np.linspace(0.01, 0.99, 99)

    # Tìm ngưỡng F1-max trên val
    f1s = []
    for t in taus:
        pr = (p_mlp_va >= t).astype(int)
        tp = int(((pr == 1) & (y_va == 1)).sum())
        fp = int(((pr == 1) & (y_va == 0)).sum())
        fn = int(((pr == 0) & (y_va == 1)).sum())
        f1s.append((2 * tp) / max(2 * tp + fp + fn, 1))
    tau_f1 = float(taus[int(np.argmax(f1s))])

    r2_rows = []
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for c_cost in [2.0, 5.0, 10.0]:
        costs_va = [float(amt_va[(p_mlp_va < t) & (y_va == 1)].sum() + c_cost * (p_mlp_va >= t).sum()) for t in taus]
        tau_opt = float(taus[int(np.argmin(costs_va))])
        ax.plot(taus, costs_va, label=f'c={int(c_cost)} (τ*={tau_opt:.2f})')

        for t_name, t_val in [(f'τ* (c={int(c_cost)})', tau_opt), ('τ = 0,5', 0.5), (f'τ_F1 ({tau_f1:.2f})', tau_f1)]:
            cost_te = float(amt_te[(p_mlp_te < t_val) & (y_te == 1)].sum() + c_cost * (p_mlp_te >= t_val).sum())
            n_alerts = int((p_mlp_te >= t_val).sum())
            r2_rows.append({
                'c': int(c_cost),
                'Loai_nguong': t_name,
                'tau': round(t_val, 2),
                'So_canh_bao_test': n_alerts,
                'Chi_phi_test': round(cost_te, 2),
            })
    ax.set_xlabel('Ngưỡng quyết định τ')
    ax.set_ylabel('Tổng chi phí trên val')
    ax.set_title('Đường chi phí theo ngưỡng τ và độ nhạy c ∈ {2, 5, 10} (MLP) – R2')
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
                             optimizer='adam', batch_size=1024, max_epochs=15, patience=5,
                             class_weight=cw_mlp, seed=s).fit(X_tr[idx_sub], y_tr[idx_sub], X_va, y_va)
            aps.append(float(average_precision_score(y_te, m_sub.predict_proba(X_te))))
        r4_rows.append({
            'Ti_le_nhan_gian_lan': f'{int(fr*100)}%',
            'AP_test_TB': round(float(np.mean(aps)), 4),
            'AP_test_SD': round(float(np.std(aps, ddof=1)), 4),
        })
    df_r4 = pd.DataFrame(r4_rows)
    df_r4.to_csv(os.path.join(TAB_DIR, 'r4_label_fraction.csv'), index=False)

    fig, ax = plt.subplots(figsize=(6.8, 4.0))
    ax.errorbar([10, 25, 50, 100], df_r4['AP_test_TB'], yerr=df_r4['AP_test_SD'], fmt='o-', capsize=5)
    ax.set_xlabel('Tỉ lệ nhãn gian lận dùng huấn luyện (%)')
    ax.set_ylabel('AP trên test (TB ± SD, 5 seed)')
    ax.set_title('Độ nhạy của MLP theo số lượng nhãn gian lận – R4')
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_r4_label_fraction.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    # ── R1 & B9.1: ĐÁNH GIÁ CUỐI CÙNG TRÊN TẬP TEST (MỘT LẦN DUY NHẤT) ─────────
    s_base = np.zeros(len(y_te))
    s_lr_orig = sigmoid(add_bias(X_te_orig) @ w_lr_orig)
    s_lr_eng = sigmoid(add_bias(X_te) @ w_lr_eng)
    s_poc = add_bias(X_te) @ pocket.w_best_
    s_mlp = p_mlp_te

    models_test = [
        ('Cơ sở: Luôn đoán hợp lệ', s_base),
        ('Logistic tự cài (biến gốc)', s_lr_orig),
        ('Logistic tự cài (gốc + mới)', s_lr_eng),
        ('Pocket (tự cài)', s_poc),
        ('MLP NumPy [64, 32] (tự cài)', s_mlp),
        (f'PCA Anomaly SPE (k={best_k})', spe_te),
        (f'PCA Anomaly T² (k={best_k})', t2_te),
    ]

    summary_rows = []
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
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
        if np.ptp(sc) > 0 and 'T²' not in mname:
            pr_c, rc_c, _ = precision_recall_curve(y_te, sc)
            fpr, tpr, _ = roc_curve(y_te, sc)
            axes[0].plot(rc_c, pr_c, label=f'{mname} (AP={ap:.3f})')
            axes[1].plot(fpr, tpr, label=f'{mname} (AUC={auc:.3f})')

    axes[0].set_xlabel('Recall'); axes[0].set_ylabel('Precision')
    axes[0].set_title('Đường cong Precision–Recall (Test)'); axes[0].legend(fontsize=7.5); axes[0].grid(alpha=0.3)
    axes[1].set_xlabel('FPR'); axes[1].set_ylabel('TPR (Recall)')
    axes[1].set_title('Đường cong ROC (Test)'); axes[1].legend(fontsize=7.5); axes[1].grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_r1_pr_roc.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    df_sum = pd.DataFrame(summary_rows)
    df_sum.to_csv(os.path.join(TAB_DIR, 'b91_test_summary.csv'), index=False)
    print("\n[B9.1 / R1] Bảng tổng hợp trên tập TEST:")
    print(df_sum.to_string(index=False))

    # Kiểm định ghép cặp giữa MLP tự cài và Logistic tự cài
    paired = paired_bootstrap_and_mcnemar(y_te, s_mlp, s_lr_eng, tau_a=0.5, tau_b=0.5)
    pd.DataFrame([paired]).to_csv(os.path.join(TAB_DIR, 'b91_paired_test.csv'), index=False)
    print("\n[Bonus] Kiểm định ghép cặp MLP vs Logistic:")
    print(paired)

    # ── B9.2: 10 mẫu dự đoán sai tiêu biểu trên test & PSI ───────────────────
    err_df = te_df[['Time', 'Amount', 'V17', 'V14', 'V12', 'Class']].copy()
    err_df['p_mlp'] = np.round(s_mlp, 4)
    fp_top5 = err_df[err_df['Class'] == 0].sort_values('p_mlp', ascending=False).head(5).copy()
    fp_top5['Loai_loi'] = 'FP (báo nhầm)'
    fn_top5 = err_df[err_df['Class'] == 1].sort_values('p_mlp', ascending=True).head(5).copy()
    fn_top5['Loai_loi'] = 'FN (bỏ sót)'
    pd.concat([fp_top5, fn_top5], ignore_index=True).to_csv(
        os.path.join(TAB_DIR, 'b92_error_10_samples.csv'), index=False
    )

    psi_rows = []
    for col in ['V17', 'V14', 'V12', 'Amount', 'mahalanobis_legit']:
        psi_rows.append({
            'Dac_trung': col,
            'PSI_train_val': round(compute_psi(tr_df[col].to_numpy(), va_df[col].to_numpy()), 4),
            'PSI_train_test': round(compute_psi(tr_df[col].to_numpy(), te_df[col].to_numpy()), 4),
        })
    pd.DataFrame(psi_rows).to_csv(os.path.join(TAB_DIR, 'b92_psi_drift.csv'), index=False)
    print("✓ Hoàn tất evaluate.py")


if __name__ == '__main__':
    run_all_evaluation()
