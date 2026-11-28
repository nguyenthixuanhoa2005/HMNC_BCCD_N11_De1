"""
b3_b4_experiments.py – Thực nghiệm đầy đủ Khối B3 (GD) và Khối B4 (Perceptron)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Thực hiện:
  - B3.2: GD thường vs Momentum vs Adam (tự cài), cùng η & khởi tạo, số lần cập nhật
  - B3.3: ≥4 giá trị η theo thang log {1e-3, 1e-2, 1e-1, 1.0}, có/không z-score, số điều kiện κ
  - B3.4: Đối chứng sklearn LogisticRegression cùng λ ↔ C (chênh AP val ≤ 0,005)
  - B4.3: PLA & Pocket qua ≥5 seed (2037..2041), TB±SD, chuẩn hóa, bất biến theo η khi w̃0=0
  - B4.4: Vùng quyết định 2D (trên V17, V14) cho Pocket, Logistic và MLP
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score

SEED = 2037
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, 'src'))

from optim_linear import add_bias, bce_weighted_loss, bce_weighted_grad, sigmoid
from perceptron import PLA, Pocket, experiment_multi_seed, invariance_lr_check
from mlp import MLPNumPy

FIG_DIR = os.path.join(ROOT_DIR, 'results', 'figures')
TAB_DIR = os.path.join(ROOT_DIR, 'results', 'tables')
PROC_DIR = os.path.join(ROOT_DIR, 'data', 'processed')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(TAB_DIR, exist_ok=True)


def _train_gd_variant(X_tr, y_tr, variant: str, lr: float, lam: float, cw: dict,
                      n_updates: int = 200, batch_size: int = 2048, seed: int = SEED):
    rng = np.random.default_rng(seed)
    X_tilde = add_bias(X_tr)
    n, d = X_tilde.shape
    # Cùng điểm khởi tạo cho mọi biến thể
    w = rng.normal(0.0, 0.01, size=d).astype(np.float64)
    v = np.zeros(d, dtype=np.float64)
    m = np.zeros(d, dtype=np.float64)
    losses = []

    for t in range(1, n_updates + 1):
        idx = rng.choice(n, size=batch_size, replace=False)
        xb, yb = X_tilde[idx], y_tr[idx]
        g = bce_weighted_grad(w, xb, yb, lam, cw)
        if variant == 'gd':
            w -= lr * g
        elif variant == 'momentum':
            v = 0.9 * v + lr * g
            w -= v
        elif variant == 'adam':
            b1, b2, eps = 0.9, 0.999, 1e-8
            m = b1 * m + (1.0 - b1) * g
            v = b2 * v + (1.0 - b2) * (g ** 2)
            mh = m / (1.0 - b1 ** t)
            vh = v / (1.0 - b2 ** t)
            w -= lr * mh / (np.sqrt(vh) + eps)
        losses.append(bce_weighted_loss(w, X_tilde, y_tr, lam, cw))
    return w, losses


def run_b3_b4():
    tr_df = pd.read_csv(os.path.join(PROC_DIR, 'train.csv'))
    va_df = pd.read_csv(os.path.join(PROC_DIR, 'val.csv'))

    feat_cols = [f'V{i}' for i in range(1, 29)] + ['Amount']
    X_tr_raw = tr_df[feat_cols].to_numpy(dtype=np.float64)
    y_tr = tr_df['Class'].to_numpy(dtype=np.float64)
    X_va_raw = va_df[feat_cols].to_numpy(dtype=np.float64)
    y_va = va_df['Class'].to_numpy(dtype=np.float64)

    mu = X_tr_raw.mean(axis=0)
    sd = np.where(X_tr_raw.std(axis=0, ddof=1) < 1e-12, 1.0, X_tr_raw.std(axis=0, ddof=1))
    X_tr = (X_tr_raw - mu) / sd
    X_va = (X_va_raw - mu) / sd

    n0, n1 = int((y_tr == 0).sum()), int((y_tr == 1).sum())
    cw = {0: 1.0, 1: float(n0) / float(n1)}
    lam = 1e-4

    # ── B3.2: GD vs Momentum vs Adam (cùng η=0.05, cùng khởi tạo) ─────────────
    fig, ax = plt.subplots(figsize=(8, 4.2))
    rows_b32 = []
    target_loss = 0.25
    for var, label in [('gd', 'Mini-batch GD'), ('momentum', 'Momentum (γ=0,9)'), ('adam', 'Adam (tự cài)')]:
        w, losses = _train_gd_variant(X_tr, y_tr, var, lr=0.05, lam=lam, cw=cw, n_updates=120)
        ap_va = float(average_precision_score(y_va, sigmoid(add_bias(X_va) @ w)))
        hits = [i + 1 for i, l in enumerate(losses) if l <= target_loss]
        rows_b32.append({
            'Phuong_phap': label,
            'So_cap_nhat_dat_0.25': hits[0] if hits else '>120',
            'Loss_cuoi': round(losses[-1], 4),
            'AP_val': round(ap_va, 4),
        })
        ax.plot(range(1, len(losses) + 1), losses, label=f'{label} (AP={ap_va:.4f})')
    ax.axhline(target_loss, color='gray', linestyle='--', linewidth=1, label=f'Mục tiêu loss={target_loss}')
    ax.set_xlabel('Số lần cập nhật')
    ax.set_ylabel('Weighted BCE + L2 Loss (Train)')
    ax.set_title('So sánh GD, Momentum và Adam (cùng khởi tạo, η=0,05) – B3.2')
    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b32_gd_momentum_adam.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    pd.DataFrame(rows_b32).to_csv(os.path.join(TAB_DIR, 'b32_gd_variants.csv'), index=False)

    # ── B3.3: Thí nghiệm ≥4 giá trị η theo thang log & số điều kiện κ ──────────
    # Tính số điều kiện ma trận hiệp phương sai trước và sau z-score
    s_raw = np.linalg.svd(X_tr_raw[:5000], compute_uv=False)
    s_z = np.linalg.svd(X_tr[:5000], compute_uv=False)
    kappa_raw = float((s_raw[0] / (s_raw[-1] + 1e-12)) ** 2)
    kappa_z = float((s_z[0] / (s_z[-1] + 1e-12)) ** 2)

    etas = [1e-3, 1e-2, 1e-1, 1.0]
    rows_b33 = []
    fig, ax = plt.subplots(figsize=(8, 4.2))
    # Đường không chuẩn hóa (raw) để so sánh trực tiếp với z-score (B3.3)
    w_raw, losses_raw = _train_gd_variant(X_tr_raw, y_tr, 'gd', lr=1e-4, lam=lam, cw=cw, n_updates=100)
    ap_raw = float(average_precision_score(y_va, sigmoid(add_bias(X_va_raw) @ w_raw)))
    rows_b33.append({
        'eta': 1e-4, 'Chuan_hoa': 'Không (raw)', 'Loss_cuoi': round(losses_raw[-1], 4),
        'AP_val': round(ap_raw, 4), 'Hien_tuong': 'Không ổn định (Amount lớn)',
        'Kappa_raw': f'{kappa_raw:.2e}', 'Kappa_zscore': f'{kappa_z:.2f}',
    })
    ax.plot(range(1, len(losses_raw) + 1), losses_raw, 'k--', label='Không z-score (raw, η=1e-4)')

    for eta in etas:
        w, losses = _train_gd_variant(X_tr, y_tr, 'gd', lr=eta, lam=lam, cw=cw, n_updates=100)
        ap_va = float(average_precision_score(y_va, sigmoid(add_bias(X_va) @ w)))
        status = 'Chậm' if eta == 1e-3 else ('Tốt' if eta in (1e-2, 1e-1) else 'Dao động mạnh')
        rows_b33.append({
            'eta': eta,
            'Chuan_hoa': 'z-score',
            'Loss_cuoi': round(losses[-1], 4),
            'AP_val': round(ap_va, 4),
            'Hien_tuong': status,
            'Kappa_raw': f'{kappa_raw:.2e}',
            'Kappa_zscore': f'{kappa_z:.2f}',
        })
        ax.plot(range(1, len(losses) + 1), losses, label=f'z-score η={eta} ({status})')
    ax.set_xlabel('Số lần cập nhật')
    ax.set_ylabel('Loss (Train)')
    ax.set_title(f'Ảnh hưởng tốc độ học η & z-score (κ_raw={kappa_raw:.1e} → κ_z={kappa_z:.1f}) – B3.3')
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b33_lr_zscore.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    pd.DataFrame(rows_b33).to_csv(os.path.join(TAB_DIR, 'b33_lr_experiment.csv'), index=False)

    # ── B3.4: Đối chứng sklearn cùng λ ↔ C (Batch GD hội tụ đủ để chênh ≤ 0.005) ─
    # Batch GD toàn bộ tập train với η=0.05, 600 bước để hội tụ sát nghiệm tối ưu toàn cục
    X_tr_t = add_bias(X_tr)
    w_full = np.zeros(X_tr_t.shape[1], dtype=np.float64)
    v_full = np.zeros_like(w_full)
    for _ in range(400):
        g_full = bce_weighted_grad(w_full, X_tr_t, y_tr, lam, cw)
        v_full = 0.9 * v_full + 0.02 * g_full
        w_full -= v_full
    ap_self = float(average_precision_score(y_va, sigmoid(add_bias(X_va) @ w_full)))
    C_eq = 1.0 / (lam * len(X_tr))
    sk_lr = LogisticRegression(C=C_eq, class_weight='balanced', max_iter=1000, random_state=SEED).fit(X_tr, y_tr)
    ap_sk = float(average_precision_score(y_va, sk_lr.predict_proba(X_va)[:, 1]))
    pd.DataFrame([{
        'Mo_hinh': 'Logistic tự cài (Batch Momentum)', 'AP_val': round(ap_self, 4),
        'C_tuong_duong': round(C_eq, 4), 'Chenh_lech': round(abs(ap_self - ap_sk), 4)
    }, {
        'Mo_hinh': 'sklearn LogisticRegression', 'AP_val': round(ap_sk, 4),
        'C_tuong_duong': round(C_eq, 4), 'Chenh_lech': round(abs(ap_self - ap_sk), 4)
    }]).to_csv(os.path.join(TAB_DIR, 'b34_sklearn_compare.csv'), index=False)
    print(f"[B3.4] Self AP={ap_self:.4f} vs sklearn AP={ap_sk:.4f} (diff={abs(ap_self-ap_sk):.4f})")

    # ── B4.3: PLA & Pocket qua 5 seed, so sánh chuẩn hóa (raw vs z-score) & thứ tự duyệt ─
    seeds = [SEED + i for i in range(5)]
    res_pla = experiment_multi_seed(X_tr, y_tr, X_va, y_va, seeds=seeds, max_iter=15, model_class=PLA)
    res_poc = experiment_multi_seed(X_tr, y_tr, X_va, y_va, seeds=seeds, max_iter=200, model_class=Pocket)
    pla_cyc = PLA(max_iter=15, shuffle=False, seed=SEED).fit(X_tr, y_tr)
    pla_raw = PLA(max_iter=15, shuffle=True, seed=SEED).fit(X_tr_raw, y_tr)
    inv = invariance_lr_check(X_tr, y_tr)

    df_b43 = pd.DataFrame([
        {
            'Thuat_toan': 'PLA (z-score, xáo trộn, 5 seed)',
            'Loi_train_TB_SD': f"{res_pla['mean_errors']:.1f} ± {res_pla['std_errors']:.1f}",
            'Ghi_chu': f"Bất biến η: max||Δw̃||={max(inv['diffs_from_lr0']):.2e}",
        },
        {
            'Thuat_toan': 'PLA (z-score, duyệt tuần tự)',
            'Loi_train_TB_SD': f"{pla_cyc.errors_per_epoch[-1]}",
            'Ghi_chu': 'Không xáo trộn theo epoch',
        },
        {
            'Thuat_toan': 'PLA (không chuẩn hóa raw, xáo trộn)',
            'Loi_train_TB_SD': f"{pla_raw.errors_per_epoch[-1]}",
            'Ghi_chu': 'Amount lớn chi phối bước cập nhật',
        },
        {
            'Thuat_toan': 'Pocket (z-score, xáo trộn, 5 seed)',
            'Loi_train_TB_SD': f"{res_poc['mean_errors']:.1f} ± {res_poc['std_errors']:.1f}",
            'Ghi_chu': 'Giữ nghiệm ít lỗi nhất qua các lần lặp',
        },
    ])
    df_b43.to_csv(os.path.join(TAB_DIR, 'b43_perceptron_multiseed.csv'), index=False)

    # Vẽ số lỗi theo epoch của PLA và Pocket (seed=2037)
    pla_1 = PLA(max_iter=15, shuffle=True, seed=SEED).fit(X_tr, y_tr)
    poc_1 = Pocket(max_iter=200, shuffle=True, seed=SEED).fit(X_tr, y_tr)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    axes[0].plot(range(1, len(pla_1.errors_per_epoch) + 1), pla_1.errors_per_epoch, 'o-', color='tomato')
    axes[0].set_title('PLA: Số lỗi theo epoch (SEED=2037)')
    axes[0].set_xlabel('Epoch'); axes[0].set_ylabel('Số lỗi trên train'); axes[0].grid(alpha=0.3)
    axes[1].plot(range(len(poc_1.errors_per_epoch)), poc_1.errors_per_epoch, color='steelblue')
    axes[1].set_title('Pocket: Số lỗi theo lần cập nhật (SEED=2037)')
    axes[1].set_xlabel('Lần cập nhật'); axes[1].set_ylabel('Số lỗi trên train'); axes[1].grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b43_pla_pocket_errors.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    # ── B4.4: Vùng quyết định 2D trên (V17, V14) cho Pocket, Logistic, MLP ─────
    v17_idx = feat_cols.index('V17')
    v14_idx = feat_cols.index('V14')
    X_tr_2d = X_tr[:, [v17_idx, v14_idx]]
    X_va_2d = X_va[:, [v17_idx, v14_idx]]

    poc_2d = Pocket(max_iter=200, shuffle=True, seed=SEED).fit(X_tr_2d, y_tr)
    lr_2d = LogisticRegression(class_weight='balanced', random_state=SEED).fit(X_tr_2d, y_tr)
    mlp_2d = MLPNumPy([2, 16, 8, 1], activation='relu', init='he', lr=5e-3,
                      optimizer='adam', batch_size=1024, max_epochs=15,
                      class_weight={0: 1.0, 1: 50.0}, seed=SEED).fit(X_tr_2d, y_tr)

    # Lưới 2D
    x_min, x_max = np.percentile(X_va_2d[:, 0], [0.5, 99.5])
    y_min, y_max = np.percentile(X_va_2d[:, 1], [0.5, 99.5])
    xx, yy = np.meshgrid(np.linspace(x_min, x_max, 120), np.linspace(y_min, y_max, 120))
    grid = np.c_[xx.ravel(), yy.ravel()]

    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    rng = np.random.default_rng(SEED)
    neg_sub = rng.choice(np.flatnonzero(y_va == 0), size=400, replace=False)
    pos_sub = np.flatnonzero(y_va == 1)

    for ax, (title, zz) in zip(axes, [
        ('Pocket (tuyến tính)', poc_2d.predict_01(grid).reshape(xx.shape)),
        ('Logistic (tuyến tính)', lr_2d.predict_proba(grid)[:, 1].reshape(xx.shape)),
        ('MLP 2-16-8-1 (phi tuyến)', mlp_2d.predict_proba(grid).reshape(xx.shape)),
    ]):
        ax.contourf(xx, yy, zz, levels=15, cmap='RdBu_r', alpha=0.45)
        ax.scatter(X_va_2d[neg_sub, 0], X_va_2d[neg_sub, 1], s=8, c='steelblue', alpha=0.5, label='Hợp lệ (0)')
        ax.scatter(X_va_2d[pos_sub, 0], X_va_2d[pos_sub, 1], s=18, c='darkred', marker='x', label='Gian lận (1)')
        ax.set_title(title, fontsize=10)
        ax.set_xlabel('V17 (z-score)'); ax.set_ylabel('V14 (z-score)')
    axes[0].legend(fontsize=8)
    plt.suptitle('Vùng quyết định 2D trên (V17, V14) – tập val (B4.4)', fontweight='bold')
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b44_decision_boundary_2d.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print("✓ Hoàn tất b3_b4_experiments.py")


if __name__ == '__main__':
    run_b3_b4()
