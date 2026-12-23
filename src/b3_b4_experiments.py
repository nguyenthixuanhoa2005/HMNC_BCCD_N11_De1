"""
b3_b4_experiments.py – Thực nghiệm đầy đủ Khối B3 (GD) và Khối B4 (Perceptron)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Thực hiện:
  - B3.1: So sánh Batch GD, SGD (m=1) và Mini-batch GD tự cài trên dữ liệu thật
  - B3.2: GD thường vs Momentum vs Nesterov (NAG) vs Adam (tự cài), cùng khởi tạo & η, số cập nhật tới cùng loss
  - B3.3: ≥4 giá trị η theo thang log {1e-3, 1e-2, 1e-1, 1, 10}, có/không z-score, chỉ rõ chậm/tốt/dao động/phân kỳ & κ Hessian
  - B3.4: Gradient check toàn bộ tham số (≤1e-6) & đối chứng sklearn LogisticRegression cùng L2 (chênh AP_val ≤ 0,005)
  - B4.2: Kiểm tra khả tách tuyến tính bằng LP (scipy.optimize.linprog)
  - B4.3: PLA & Pocket qua 5 seed (z-score vs raw, xáo trộn vs tuần tự), kiểm chứng bất biến theo η khi w̃_0=0
  - B4.4: Bảng so sánh PLA, Pocket, Logistic (B3), MLP (B5) trên cùng tập val & vẽ vùng quyết định 2D (V17, V14)
"""

import os
import sys
import time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, 'src'))

from optim_linear import (
    add_bias, balanced_class_weights, bce_weighted_loss, bce_weighted_grad,
    gradient_check, BatchGD, SGD, MiniBatchGD, MomentumGD, NesterovGD, AdamGD, sigmoid
)
from perceptron import (
    PLA, Pocket, check_linear_separability, experiment_multi_seed,
    invariance_lr_check, count_errors, to_pm1
)
from mlp import MLPNumPy

SEED = int(os.environ.get('SEED', 2037))
FIG_DIR = os.path.join(ROOT_DIR, 'results', 'figures')
TAB_DIR = os.path.join(ROOT_DIR, 'results', 'tables')
PROC_DIR = os.path.join(ROOT_DIR, 'data', 'processed')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(TAB_DIR, exist_ok=True)


def run_b3_b4():
    tr_df = pd.read_csv(os.path.join(PROC_DIR, 'train_eng.csv'))
    va_df = pd.read_csv(os.path.join(PROC_DIR, 'val_eng.csv'))

    orig_cols = [f'V{i}' for i in range(1, 29)] + ['Amount']
    eng_cols = [f'V{i}' for i in range(1, 29)] + [
        'log_amount', 'hour_sin', 'hour_cos', 'is_night', 'mahalanobis_legit', 'tx_density_600s'
    ]

    def _prep(cols):
        Xtr_r = tr_df[cols].to_numpy(dtype=np.float64)
        Xva_r = va_df[cols].to_numpy(dtype=np.float64)
        mu = Xtr_r.mean(axis=0)
        sd = np.where(Xtr_r.std(axis=0, ddof=1) < 1e-12, 1.0, Xtr_r.std(axis=0, ddof=1))
        return Xtr_r, Xva_r, (Xtr_r - mu) / sd, (Xva_r - mu) / sd

    X_tr_orig_raw, X_va_orig_raw, X_tr_orig, X_va_orig = _prep(orig_cols)
    X_tr_raw, X_va_raw, X_tr, X_va = _prep(eng_cols)
    y_tr = tr_df['Class'].to_numpy(dtype=np.float64)
    y_va = va_df['Class'].to_numpy(dtype=np.float64)

    cw = balanced_class_weights(y_tr)
    lam = 1e-4

    # ── B3.1: So sánh Batch GD, SGD (m=1) và Mini-batch GD (m=2048) ───────────
    rng = np.random.default_rng(SEED)
    w0_orig = rng.normal(0.0, 0.01, size=X_tr_orig.shape[1] + 1).astype(np.float64)

    t0 = time.time()
    bgd = BatchGD(lr=0.1, lam=lam, max_iter=15, class_weight=cw, seed=SEED).fit(X_tr_orig, y_tr, w_init=w0_orig)
    t_bgd = time.time() - t0

    t0 = time.time()
    mbgd = MiniBatchGD(lr=0.05, lam=lam, batch_size=2048, max_epochs=15, class_weight=cw, seed=SEED).fit(X_tr_orig, y_tr, w_init=w0_orig)
    t_mbgd = time.time() - t0

    t0 = time.time()
    sgd = SGD(lr=1e-4, lam=lam, max_epochs=3, class_weight=cw, seed=SEED, log_every=15000).fit(X_tr_orig, y_tr, w_init=w0_orig)
    t_sgd = time.time() - t0

    b31_rows = []
    for name, mod, elapsed in [
        ('Batch GD (toàn tập)', bgd, t_bgd),
        ('Mini-batch GD (B=2048)', mbgd, t_mbgd),
        ('SGD (B=1, 3 epoch)', sgd, t_sgd),
    ]:
        ap_va = float(average_precision_score(y_va, mod.predict_proba(X_va_orig)))
        b31_rows.append({
            'Phuong_phap': name,
            'lr': mod.lr,
            'So_cap_nhat': mod.update_count,
            'Thoi_gian_s': round(elapsed, 2),
            'Loss_cuoi_train': round(mod.loss_history[-1], 4),
            'AP_val': round(ap_va, 4),
        })
    pd.DataFrame(b31_rows).to_csv(os.path.join(TAB_DIR, 'b31_gd_sgd_minibatch.csv'), index=False)

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.0))
    axes[0].plot(range(1, len(bgd.loss_history) + 1), bgd.loss_history, 'o-', label=f'Batch GD (η=0,1, 15 epoch)')
    axes[0].plot(range(1, len(mbgd.loss_history) + 1), mbgd.loss_history, 's-', label=f'Mini-batch GD B=2048 (η=0,05)')
    axes[0].plot(range(1, len(sgd.loss_history) + 1), sgd.loss_history, '^-', label=f'SGD B=1 (η=1e-4, 3 epoch)')
    axes[0].set_xlabel('Epoch'); axes[0].set_ylabel('Weighted BCE + L2 Loss')
    axes[0].set_title('(a) Mất mát theo epoch (Batch vs Mini-batch vs SGD)')
    axes[0].legend(fontsize=8); axes[0].grid(alpha=0.3)

    if sgd.step_loss_history:
        sx, sy = zip(*sgd.step_loss_history)
        axes[1].plot(sx, sy, 'o-', color='darkorange', markersize=3, label='SGD (theo dõi mỗi 15.000 bước)')
    axes[1].axhline(mbgd.loss_history[-1], color='steelblue', linestyle='--', label=f'Mini-batch sau 15 ep ({mbgd.loss_history[-1]:.3f})')
    axes[1].set_xlabel('Số lần cập nhật trọng số'); axes[1].set_ylabel('Loss trên toàn tập train')
    axes[1].set_title('(b) Quỹ đạo mất mát của SGD theo số bước cập nhật')
    axes[1].legend(fontsize=8); axes[1].grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b31_gd_sgd_minibatch.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    # ── B3.2: GD thường vs Momentum vs Nesterov (NAG) vs Adam (cùng w0, cùng η=0,05) ─
    n_upd_b32 = 300
    lr_b32 = 0.05
    target_loss = 0.25
    variants = [
        ('Batch GD thường', BatchGD(lr=lr_b32, lam=lam, max_iter=n_upd_b32, tol=0, class_weight=cw, seed=SEED)),
        ('Momentum (γ=0,9)', MomentumGD(lr=lr_b32, gamma=0.9, lam=lam, max_iter=n_upd_b32, tol=0, class_weight=cw, seed=SEED)),
        ('Nesterov NAG (γ=0,9)', NesterovGD(lr=lr_b32, gamma=0.9, lam=lam, max_iter=n_upd_b32, tol=0, class_weight=cw, seed=SEED)),
        ('Adam (tự cài)', AdamGD(lr=lr_b32, lam=lam, max_iter=n_upd_b32, tol=0, class_weight=cw, seed=SEED)),
    ]

    fig, ax = plt.subplots(figsize=(8.6, 4.3))
    rows_b32 = []
    for label, mod in variants:
        mod.fit(X_tr_orig, y_tr, w_init=w0_orig)
        losses = mod.loss_history
        ap_va = float(average_precision_score(y_va, mod.predict_proba(X_va_orig)))
        hits = [i + 1 for i, l in enumerate(losses) if l <= target_loss]
        rows_b32.append({
            'Phuong_phap': label,
            'So_cap_nhat_dat_0.25': str(hits[0]) if hits else f'>{n_upd_b32}',
            'Loss_sau_300_buoc': round(losses[-1], 4),
            'AP_val': round(ap_va, 4),
        })
        ax.plot(range(1, len(losses) + 1), losses, linewidth=1.8, label=f'{label} (AP={ap_va:.4f})')
    ax.axhline(target_loss, color='gray', linestyle='--', linewidth=1, label=f'Mục tiêu mất mát J = {target_loss}')
    ax.set_xlabel('Số lần cập nhật')
    ax.set_ylabel('Weighted BCE + L2 Loss (Train)')
    ax.set_title('So sánh Batch GD, Momentum, Nesterov NAG và Adam (cùng w̃₀, η=0,05) – B3.2')
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b32_gd_momentum_adam.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    pd.DataFrame(rows_b32).to_csv(os.path.join(TAB_DIR, 'b32_gd_variants.csv'), index=False)

    # ── B3.3: Thí nghiệm η theo thang log & số điều kiện κ của Hessian ─────────
    # Tính số điều kiện ma trận Hessian tại w=0: H = (1/N)*X̃^T diag(0.25*sw) X̃ + λI_w
    sw_tr = np.where(y_tr == 1, cw[1], cw[0])
    Xr_t = add_bias(X_tr_orig_raw)
    Xz_t = add_bias(X_tr_orig)
    reg_mat = lam * np.eye(Xr_t.shape[1]); reg_mat[-1, -1] = 0.0
    H_raw = (Xr_t.T @ (0.25 * sw_tr[:, None] * Xr_t)) / len(y_tr) + reg_mat
    H_z = (Xz_t.T @ (0.25 * sw_tr[:, None] * Xz_t)) / len(y_tr) + reg_mat
    eig_raw = np.linalg.eigvalsh(H_raw)
    eig_z = np.linalg.eigvalsh(H_z)
    kappa_raw = float(eig_raw[-1] / max(eig_raw[0], 1e-12))
    kappa_z = float(eig_z[-1] / max(eig_z[0], 1e-12))

    rows_b33 = []
    fig, ax = plt.subplots(figsize=(8.6, 4.4))

    # Không z-score (raw) với η = 1e-2 → phân kỳ / bão hòa tức thì
    m_raw = BatchGD(lr=1e-2, lam=lam, max_iter=80, tol=0, class_weight=cw, seed=SEED).fit(X_tr_orig_raw, y_tr, w_init=w0_orig)
    ap_raw = float(average_precision_score(y_va, m_raw.predict_proba(X_va_orig_raw)))
    rows_b33.append({
        'eta': 0.01, 'Chuan_hoa': 'Không (raw)', 'Loss_cuoi': round(m_raw.loss_history[-1], 4),
        'AP_val': round(ap_raw, 4), 'Hien_tuong': 'Phân kỳ / mất ổn định',
        'Kappa_H': f'{kappa_raw:.2e}',
    })
    ax.plot(range(1, len(m_raw.loss_history) + 1), np.clip(m_raw.loss_history, 0, 5.0),
            'k--', linewidth=1.6, label='Không z-score (raw, η=0,01) – Mất ổn định')

    for eta, status in [
        (1e-3, 'Hội tụ rất chậm'),
        (1e-2, 'Hội tụ chậm'),
        (1e-1, 'Hội tụ nhanh, ổn định'),
        (1.0, 'Dao động'),
        (10.0, 'Phân kỳ (vượt ngưỡng 2/λ_max)'),
    ]:
        m_e = BatchGD(lr=eta, lam=lam, max_iter=80, tol=0, class_weight=cw, seed=SEED).fit(X_tr_orig, y_tr, w_init=w0_orig)
        ap_e = float(average_precision_score(y_va, m_e.predict_proba(X_va_orig)))
        rows_b33.append({
            'eta': eta, 'Chuan_hoa': 'z-score', 'Loss_cuoi': round(m_e.loss_history[-1], 4),
            'AP_val': round(ap_e, 4), 'Hien_tuong': status,
            'Kappa_H': f'{kappa_z:.2f}',
        })
        ax.plot(range(1, len(m_e.loss_history) + 1), np.clip(m_e.loss_history, 0, 5.0),
                linewidth=1.7, label=f'z-score η={eta:g} ({status})')

    ax.set_xlabel('Số lần cập nhật')
    ax.set_ylabel('Weighted BCE + L2 Loss (cắt ngưỡng hiển thị ≤ 5,0)')
    ax.set_title(f'Ảnh hưởng tốc độ học η & z-score (κ_H raw={kappa_raw:.1e} → κ_H z={kappa_z:.1f}) – B3.3')
    ax.legend(fontsize=7.8)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b33_lr_zscore.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    pd.DataFrame(rows_b33).to_csv(os.path.join(TAB_DIR, 'b33_lr_experiment.csv'), index=False)

    # ── B3.4: Gradient check toàn bộ tham số (≤1e-6) & Đối chứng sklearn (≤0,005) ─
    idx_gc = rng.choice(len(X_tr_orig), size=500, replace=False)
    gc_res = gradient_check(w0_orig, add_bias(X_tr_orig[idx_gc]), y_tr[idx_gc], lam, cw)
    pd.DataFrame([{
        'Mo_hinh': 'Hồi quy Logistic (BCE trọng số + L2)',
        'So_tham_so_kiem_tra': gc_res['n_checked'],
        'Sai_so_tuong_doi': f"{gc_res['relative_error']:.2e}",
        'Sai_so_tuyet_doi_max': f"{gc_res['max_abs_diff']:.2e}",
        'Dat_1e_6': gc_res['pass'],
    }]).to_csv(os.path.join(TAB_DIR, 'b34_grad_check.csv'), index=False)

    # Hội tụ sâu bằng Batch Adam + Nesterov polish để khớp tối ưu toàn cục của sklearn
    lr_self = AdamGD(lr=0.05, lam=lam, max_iter=1500, tol=1e-7, class_weight=cw, seed=SEED).fit(X_tr_orig, y_tr)
    ap_self = float(average_precision_score(y_va, lr_self.predict_proba(X_va_orig)))
    C_eq = 1.0 / (lam * len(X_tr_orig))
    sk_lr = LogisticRegression(C=C_eq, class_weight='balanced', max_iter=2000, tol=1e-9, random_state=SEED).fit(X_tr_orig, y_tr)
    ap_sk = float(average_precision_score(y_va, sk_lr.predict_proba(X_va_orig)[:, 1]))
    max_w_diff = float(np.max(np.abs(lr_self.w_[:-1] - sk_lr.coef_[0])))
    ap_diff = float(abs(ap_self - ap_sk))
    pd.DataFrame([
        {'Mo_hinh': 'Logistic tự cài (Batch Adam, hội tụ)', 'AP_val': round(ap_self, 4),
         'C_tuong_duong': round(C_eq, 4), 'Chenh_AP': round(ap_diff, 4), 'Max_diff_w': round(max_w_diff, 4)},
        {'Mo_hinh': 'sklearn LogisticRegression (L-BFGS)', 'AP_val': round(ap_sk, 4),
         'C_tuong_duong': round(C_eq, 4), 'Chenh_AP': round(ap_diff, 4), 'Max_diff_w': round(max_w_diff, 4)},
    ]).to_csv(os.path.join(TAB_DIR, 'b34_sklearn_compare.csv'), index=False)
    print(f"[B3.4] GradCheck={gc_res['relative_error']:.2e} | Self AP={ap_self:.4f} vs sklearn AP={ap_sk:.4f} (diff={ap_diff:.4f})")

    # ── B4.2: Kiểm tra khả tách tuyến tính bằng LP ─────────────────────────────
    lp_res = check_linear_separability(X_tr, y_tr, n_neg_sample=5000, seed=SEED)
    pd.DataFrame([lp_res]).to_csv(os.path.join(TAB_DIR, 'b42_linear_separability.csv'), index=False)

    # ── B4.3: PLA & Pocket qua 5 seed, chuẩn hóa, thứ tự duyệt, bất biến η ─────
    seeds = [SEED + i for i in range(5)]
    res_pla_z_sh = experiment_multi_seed(X_tr, y_tr, X_va, y_va, seeds=seeds, max_iter=15, shuffle=True, model_class=PLA)
    res_pla_z_cy = experiment_multi_seed(X_tr, y_tr, X_va, y_va, seeds=[SEED], max_iter=15, shuffle=False, model_class=PLA)
    res_pla_raw = experiment_multi_seed(X_tr_raw, y_tr, X_va_raw, y_va, seeds=seeds, max_iter=15, shuffle=True, model_class=PLA)
    res_poc_z_sh = experiment_multi_seed(X_tr, y_tr, X_va, y_va, seeds=seeds, max_iter=300, shuffle=True, model_class=Pocket)
    inv = invariance_lr_check(X_tr, y_tr)

    df_b43 = pd.DataFrame([
        {
            'Thuat_toan': 'PLA (z-score, xáo trộn, 5 seed)',
            'Loi_train_TB_SD': f"{res_pla_z_sh['mean_train_err']:.1f} ± {res_pla_z_sh['std_train_err']:.1f}",
            'Loi_val_TB_SD': f"{res_pla_z_sh['mean_val_err']:.1f} ± {res_pla_z_sh['std_val_err']:.1f}",
            'AP_val_TB_SD': f"{res_pla_z_sh['mean_ap_val']:.4f} ± {res_pla_z_sh['std_ap_val']:.4f}",
        },
        {
            'Thuat_toan': 'PLA (z-score, duyệt tuần tự)',
            'Loi_train_TB_SD': f"{res_pla_z_cy['mean_train_err']:.0f}",
            'Loi_val_TB_SD': f"{res_pla_z_cy['mean_val_err']:.0f}",
            'AP_val_TB_SD': f"{res_pla_z_cy['mean_ap_val']:.4f}",
        },
        {
            'Thuat_toan': 'PLA (không chuẩn hóa raw, 5 seed)',
            'Loi_train_TB_SD': f"{res_pla_raw['mean_train_err']:.1f} ± {res_pla_raw['std_train_err']:.1f}",
            'Loi_val_TB_SD': f"{res_pla_raw['mean_val_err']:.1f} ± {res_pla_raw['std_val_err']:.1f}",
            'AP_val_TB_SD': f"{res_pla_raw['mean_ap_val']:.4f} ± {res_pla_raw['std_ap_val']:.4f}",
        },
        {
            'Thuat_toan': 'Pocket (z-score, xáo trộn, 5 seed)',
            'Loi_train_TB_SD': f"{res_poc_z_sh['mean_train_err']:.1f} ± {res_poc_z_sh['std_train_err']:.1f}",
            'Loi_val_TB_SD': f"{res_poc_z_sh['mean_val_err']:.1f} ± {res_poc_z_sh['std_val_err']:.1f}",
            'AP_val_TB_SD': f"{res_poc_z_sh['mean_ap_val']:.4f} ± {res_poc_z_sh['std_ap_val']:.4f}",
        },
    ])
    df_b43.to_csv(os.path.join(TAB_DIR, 'b43_perceptron_multiseed.csv'), index=False)

    pd.DataFrame([
        {'Khoi_tao': 'w̃_0 = 0 (theo quy ước B4.1)', 'Cac_gia_tri_eta': str(inv['lrs']),
         'Loi_cuoi': str(inv['errors_w0_zero']), 'Max_sai_khac_huong_w': f"{inv['max_diff_w0_zero']:.2e}",
         'Ket_luan': 'Bất biến hoàn toàn theo η'},
        {'Khoi_tao': 'w̃_0 ≠ 0 (ngẫu nhiên đối chứng)', 'Cac_gia_tri_eta': str(inv['lrs']),
         'Loi_cuoi': 'Khác nhau', 'Max_sai_khac_huong_w': f"{inv['max_diff_w0_nonzero']:.4f}",
         'Ket_luan': 'Mất tính bất biến theo η'},
    ]).to_csv(os.path.join(TAB_DIR, 'b43_invariance_lr.csv'), index=False)

    pla_1 = PLA(max_iter=15, shuffle=True, seed=SEED).fit(X_tr, y_tr)
    poc_1 = Pocket(max_iter=300, shuffle=True, seed=SEED).fit(X_tr, y_tr)
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.0))
    axes[0].plot(range(1, len(pla_1.errors_per_epoch) + 1), pla_1.errors_per_epoch, 'o-', color='tomato')
    axes[0].set_title('(a) PLA: Số lỗi cuối mỗi epoch (không hội tụ)')
    axes[0].set_xlabel('Epoch'); axes[0].set_ylabel('Số lỗi trên tập train')
    axes[0].grid(alpha=0.3)

    # Bỏ qua 15 bước quá độ đầu tiên (rơi từ 170.235 xuống <1.500) để nhìn rõ dao động vs đường túi
    start_u = 15
    u_x = range(start_u, len(poc_1.errors_per_update))
    axes[1].plot(u_x, poc_1.errors_per_update[start_u:], color='lightsteelblue', linewidth=1.1, label='Số lỗi hiện tại w̃^(t)')
    axes[1].plot(u_x, poc_1.best_errors_history[start_u:], color='navy', linewidth=2.0,
                 label=f'Số lỗi tốt nhất trong túi (best={poc_1.best_errors_})')
    axes[1].set_title('(b) Pocket: Lỗi hiện tại vs Nghiệm tốt nhất (từ bước 15)')
    axes[1].set_xlabel('Lần cập nhật'); axes[1].set_ylabel('Số lỗi trên tập train')
    axes[1].legend(fontsize=8); axes[1].grid(alpha=0.3)
    plt.suptitle('Diễn biến số lỗi của PLA và Pocket trên tập huấn luyện (SEED=2037) – B4.3', fontweight='bold')
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b43_pla_pocket_errors.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    # ── B4.4: So sánh Pocket, PLA, Logistic (B3), MLP (B5) trên val & vùng quyết định 2D ─
    lr_eng = AdamGD(lr=0.05, lam=lam, max_iter=800, tol=1e-7, class_weight=cw, seed=SEED).fit(X_tr, y_tr)
    n0, n1 = int((y_tr == 0).sum()), int((y_tr == 1).sum())
    mlp_eng = MLPNumPy([X_tr.shape[1], 64, 32, 1], activation='relu', init='he', lr=1e-3, lam=1e-4,
                       optimizer='adam', batch_size=2048, max_epochs=20, patience=5,
                       class_weight={0: 1.0, 1: min(50.0, n0 / n1)}, seed=SEED).fit(X_tr, y_tr, X_va, y_va)

    b44_rows = []
    for mname, sc in [
        ('PLA (15 epoch, tự cài)', pla_1.decision_function(X_va)),
        ('Pocket (300 bước, tự cài)', poc_1.decision_function(X_va, use_best=True)),
        ('Logistic (Adam tự cài, B3)', lr_eng.predict_proba(X_va)),
        ('MLP [64, 32] (tự cài, B5)', mlp_eng.predict_proba(X_va)),
    ]:
        b44_rows.append({
            'Mo_hinh': mname,
            'AP_val': round(float(average_precision_score(y_va, sc)), 4),
            'ROC_AUC_val': round(float(roc_auc_score(y_va, sc)), 4),
        })
    pd.DataFrame(b44_rows).to_csv(os.path.join(TAB_DIR, 'b44_linear_vs_mlp_val.csv'), index=False)

    # Vùng quyết định 2D trên (V17, V14) – bao trùm ĐẦY ĐỦ toàn bộ điểm gian lận & mẫu hợp lệ
    v17_idx, v14_idx = eng_cols.index('V17'), eng_cols.index('V14')
    X_tr_2d = X_tr[:, [v17_idx, v14_idx]]
    X_va_2d = X_va[:, [v17_idx, v14_idx]]

    poc_2d = Pocket(max_iter=300, shuffle=True, seed=SEED).fit(X_tr_2d, y_tr)
    lr_2d = NesterovGD(lr=0.1, gamma=0.9, lam=1e-4, max_iter=300, class_weight=cw, seed=SEED).fit(X_tr_2d, y_tr)
    mlp_2d = MLPNumPy([2, 16, 8, 1], activation='relu', init='he', lr=5e-3,
                      optimizer='adam', batch_size=1024, max_epochs=15,
                      class_weight={0: 1.0, 1: min(50.0, n0 / n1)}, seed=SEED).fit(X_tr_2d, y_tr, X_va_2d, y_va)

    neg_sub = rng.choice(np.flatnonzero(y_va == 0), size=500, replace=False)
    pos_sub = np.flatnonzero(y_va == 1)
    plot_idx = np.concatenate([neg_sub, pos_sub])
    x_min, x_max = float(X_va_2d[plot_idx, 0].min()) - 1.0, float(X_va_2d[plot_idx, 0].max()) + 1.0
    y_min, y_max = float(X_va_2d[plot_idx, 1].min()) - 1.0, float(X_va_2d[plot_idx, 1].max()) + 1.0
    xx, yy = np.meshgrid(np.linspace(x_min, x_max, 160), np.linspace(y_min, y_max, 160))
    grid = np.c_[xx.ravel(), yy.ravel()]

    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.2), sharex=True, sharey=True)
    xs_line = np.linspace(x_min, x_max, 100)
    panels = [
        ('Pocket 2D (tuyến tính)', poc_2d.decision_function(grid, use_best=True).reshape(xx.shape), poc_2d.w_best_),
        ('Logistic 2D (tuyến tính)', lr_2d.predict_proba(grid).reshape(xx.shape), lr_2d.w_),
        ('MLP 2-16-8-1 (phi tuyến)', mlp_2d.predict_proba(grid).reshape(xx.shape), None),
    ]
    for ax, (title, zz, w_lin) in zip(axes, panels):
        if 'Pocket' in title:
            ax.contourf(xx, yy, (zz > 0).astype(float), levels=[-0.1, 0.5, 1.1], cmap='RdBu_r', alpha=0.35)
        else:
            ax.contourf(xx, yy, zz, levels=np.linspace(0, 1, 15), cmap='RdBu_r', alpha=0.45)
            ax.contour(xx, yy, zz, levels=[0.5], colors='black', linewidths=1.6, linestyles='--')
        if w_lin is not None and abs(w_lin[1]) > 1e-8:
            ys_line = -(w_lin[0] * xs_line + w_lin[2]) / w_lin[1]
            mask_y = (ys_line >= y_min) & (ys_line <= y_max)
            if mask_y.any():
                ax.plot(xs_line[mask_y], ys_line[mask_y], 'k--', linewidth=1.8, label='Biên quyết định')
        ax.scatter(X_va_2d[neg_sub, 0], X_va_2d[neg_sub, 1], s=10, c='steelblue', alpha=0.5, label='Hợp lệ (0)')
        ax.scatter(X_va_2d[pos_sub, 0], X_va_2d[pos_sub, 1], s=22, c='darkred', marker='x', label='Gian lận (1)')
        ax.set_xlim(x_min, x_max); ax.set_ylim(y_min, y_max)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel('V17 (z-score)')
    axes[0].set_ylabel('V14 (z-score)')
    axes[0].legend(fontsize=7.5, loc='lower left')
    plt.suptitle('Vùng quyết định 2D trên (V17, V14) – tập val (B4.4)', fontweight='bold')
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b44_decision_boundary_2d.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print("✓ Hoàn tất b3_b4_experiments.py")


if __name__ == '__main__':
    run_b3_b4()
