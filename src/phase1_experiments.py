"""
phase1_experiments.py – Chạy thực nghiệm ban đầu trên dữ liệu thật (train/val)
cho Báo cáo tiến độ 30/11/2026 (Nhóm 11 | SEED = 2037).

Không đụng tới tập test! Mọi chuẩn hóa (z-score) chỉ fit trên train.
Kết quả lưu vào results/tables/phase1_experiments.csv và results/figures/fig6_phase1_gd_loss.png.
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.linear_model import LogisticRegression

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, 'src'))

from optim_linear import (
    BatchGD, MiniBatchGD, MomentumGD,
    add_bias, gradient_check
)
from perceptron import PLA, Pocket, check_linear_separability

SEED = 2037


def main():
    train_df = pd.read_csv(os.path.join(ROOT_DIR, 'data', 'processed', 'train.csv'))
    val_df = pd.read_csv(os.path.join(ROOT_DIR, 'data', 'processed', 'val.csv'))

    feat_cols = [f'V{i}' for i in range(1, 29)] + ['amount_scaled']
    X_tr_raw = train_df[feat_cols].to_numpy(dtype=np.float64)
    y_tr = train_df['Class'].to_numpy(dtype=np.float64)
    X_va_raw = val_df[feat_cols].to_numpy(dtype=np.float64)
    y_va = val_df['Class'].to_numpy(dtype=np.float64)

    # Fit z-score chỉ trên train
    mu = X_tr_raw.mean(axis=0)
    sd = X_tr_raw.std(axis=0, ddof=1)
    sd = np.where(sd < 1e-12, 1.0, sd)
    X_tr = (X_tr_raw - mu) / sd
    X_va = (X_va_raw - mu) / sd

    n0 = int((y_tr == 0).sum())
    n1 = int((y_tr == 1).sum())
    # Trọng số lớp cân bằng
    cw = {0: 1.0, 1: float(n0) / float(n1)}
    lam = 1e-4

    # 1. Gradient check trên mẫu con thật (float64)
    rng = np.random.default_rng(SEED)
    w0 = rng.normal(0, 0.01, size=X_tr.shape[1] + 1).astype(np.float64)
    gc_idx = rng.choice(len(X_tr), size=500, replace=False)
    gc = gradient_check(w0, add_bias(X_tr[gc_idx]), y_tr[gc_idx], lam, cw)

    # 2. Huấn luyện các mô hình GD
    bgd = BatchGD(lr=0.1, lam=lam, max_iter=300, class_weight=cw, seed=SEED).fit(X_tr, y_tr)
    mbgd = MiniBatchGD(lr=0.05, lam=lam, batch_size=2048, max_epochs=25, class_weight=cw, seed=SEED).fit(X_tr, y_tr)
    mom = MomentumGD(lr=0.05, gamma=0.9, lam=lam, batch_size=2048, max_epochs=25, class_weight=cw, seed=SEED).fit(X_tr, y_tr)

    # 3. Đối chứng sklearn LogisticRegression (ánh xạ lambda = 1 / (C * N))
    C_val = 1.0 / (lam * len(X_tr))
    sk_lr = LogisticRegression(C=C_val, class_weight='balanced', max_iter=1000, random_state=SEED)
    sk_lr.fit(X_tr, y_tr)

    # 4. Perceptron PLA & Pocket + kiểm tra khả tách LP
    lp_res = check_linear_separability(X_tr, y_tr, n_sample=2000, seed=SEED)
    pla = PLA(max_iter=30, shuffle=False, seed=SEED).fit(X_tr, y_tr)
    pocket = Pocket(max_iter=300, shuffle=True, seed=SEED).fit(X_tr, y_tr)

    # Tổng hợp chỉ số trên tập val
    rows = []
    for name, scores in [
        ('Batch GD (300 iter)', bgd.predict_proba(X_va)),
        ('Mini-batch GD (25 epoch)', mbgd.predict_proba(X_va)),
        ('Momentum GD (gamma=0.9)', mom.predict_proba(X_va)),
        ('sklearn LogisticRegression', sk_lr.predict_proba(X_va)[:, 1]),
    ]:
        rows.append({
            'Mo_hinh': name,
            'AP_val': round(float(average_precision_score(y_va, scores)), 4),
            'ROC_AUC_val': round(float(roc_auc_score(y_va, scores)), 4),
            'Ghi_chu': f'Gradient check rel_err={gc["relative_error"]:.2e}',
        })

    # PLA & Pocket dùng margin w^T x_tilde để xếp hạng AP và đếm lỗi phân loại
    pla_scores = add_bias(X_va) @ pla.w_
    poc_scores = add_bias(X_va) @ pocket.w_best_
    pla_err_val = int(((np.where(y_va == 1, 1, -1)) * pla_scores <= 0).sum())
    poc_err_val = int(((np.where(y_va == 1, 1, -1)) * poc_scores <= 0).sum())

    rows.append({
        'Mo_hinh': 'PLA (30 epoch)',
        'AP_val': round(float(average_precision_score(y_va, pla_scores)), 4),
        'ROC_AUC_val': round(float(roc_auc_score(y_va, pla_scores)), 4),
        'Ghi_chu': f'Loi val={pla_err_val}/{len(y_va)}; LP separable={lp_res["separable"]}',
    })
    rows.append({
        'Mo_hinh': 'Pocket (300 iter)',
        'AP_val': round(float(average_precision_score(y_va, poc_scores)), 4),
        'ROC_AUC_val': round(float(roc_auc_score(y_va, poc_scores)), 4),
        'Ghi_chu': f'Loi val={poc_err_val}/{len(y_va)}; best train err={pocket.best_errors_}',
    })

    df_res = pd.DataFrame(rows)
    out_csv = os.path.join(ROOT_DIR, 'results', 'tables', 'phase1_experiments.csv')
    df_res.to_csv(out_csv, index=False)
    print("\n=== KET QUA THUC NGHIEM GIAI DOAN 1 (TREN VAL) ===")
    print(df_res.to_string(index=False))

    # Vẽ hình loss GD theo epoch (Mini-batch vs Momentum)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(range(1, len(mbgd.loss_history) + 1), mbgd.loss_history, 'o-', label='Mini-batch GD (lr=0.05)')
    ax.plot(range(1, len(mom.loss_history) + 1), mom.loss_history, 's-', label='Momentum GD (lr=0.05, gamma=0.9)')
    ax.set_xlabel('Epoch')
    ax.set_ylabel('Weighted BCE + L2 Loss (Train)')
    ax.set_title('Hinh 6: Duong mat mat Mini-batch GD vs Momentum GD (du lieu that)')
    ax.grid(True, alpha=0.3)
    ax.legend()
    plt.tight_layout()
    fig_path = os.path.join(ROOT_DIR, 'results', 'figures', 'fig6_phase1_gd_loss.png')
    fig.savefig(fig_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"\nDa luu: {out_csv}\nDa luu: {fig_path}")


if __name__ == '__main__':
    main()
