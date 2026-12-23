"""
hand_calc.py – Tính tay đối chiếu với mã cho Phụ lục A (Khối B7 – 0,75 điểm)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Xuất đầy đủ B7.1, B7.2, B7.3 ra file results/tables/b7_hand_calc.txt và JSON/CSV
để đối chiếu chính xác đến 4 chữ số thập phân (sai khác ≤ 1e-4).
"""

import os
import json
import numpy as np
import pandas as pd

SEED = int(os.environ.get('SEED', 2037))
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC_DIR = os.path.join(ROOT_DIR, 'data', 'processed')
TAB_DIR = os.path.join(ROOT_DIR, 'results', 'tables')
os.makedirs(TAB_DIR, exist_ok=True)


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def run_hand_calc():
    tr_df = pd.read_csv(os.path.join(PROC_DIR, 'train.csv'))
    y_train = tr_df['Class'].to_numpy(dtype=int)

    # Tìm 2 đặc trưng có Fisher score lớn nhất trên tập huấn luyện
    cand_cols = [f'V{i}' for i in range(1, 29)] + ['Amount']
    X_all = tr_df[cand_cols].to_numpy(dtype=np.float64)
    m0 = X_all[y_train == 0].mean(axis=0)
    m1 = X_all[y_train == 1].mean(axis=0)
    v0 = X_all[y_train == 0].var(axis=0, ddof=1)
    v1 = X_all[y_train == 1].var(axis=0, ddof=1)
    n0, n1 = int((y_train == 0).sum()), int((y_train == 1).sum())
    pooled = ((n0 - 1) * v0 + (n1 - 1) * v1) / (n0 + n1 - 2)
    fisher = (m1 - m0) ** 2 / (pooled + 1e-12)
    top2_idx = np.argsort(fisher)[::-1][:2]
    top2_cols = [cand_cols[i] for i in top2_idx]

    # Chuẩn hóa z-score theo tập huấn luyện
    mu_tr = X_all[:, top2_idx].mean(axis=0)
    sd_tr = X_all[:, top2_idx].std(axis=0, ddof=1)
    X_z = (X_all[:, top2_idx] - mu_tr) / sd_tr

    # Đoạn mã chọn mẫu BẮT BUỘC theo đề bài (trang 8)
    rng = np.random.default_rng(SEED)
    pos_idx = np.flatnonzero(y_train == 1)
    neg_idx = np.flatnonzero(y_train != 1)
    p = rng.choice(pos_idx, 3, replace=False)
    n = rng.choice(neg_idx, 3, replace=False)
    idx = [int(p[0]), int(n[0]), int(p[1]), int(n[1]), int(p[2]), int(n[2])]

    X6 = X_z[idx]                # (6, 2)
    X6_raw = X_all[idx][:, top2_idx]
    y6_01 = y_train[idx]         # {0, 1}
    y6_pm1 = np.where(y6_01 == 1, 1, -1)

    lines = []
    lines.append(f"=== B7. CHỌN 6 MẪU (SEED = {SEED}) ===")
    lines.append(f"2 đặc trưng Fisher cao nhất (chuẩn hóa z-score theo train): {top2_cols}")
    lines.append(f"Fisher score: {top2_cols[0]}={fisher[top2_idx[0]]:.6f}, {top2_cols[1]}={fisher[top2_idx[1]]:.6f}")
    lines.append(f"mu_tr={np.round(mu_tr, 6).tolist()}, sd_tr(ddof=1)={np.round(sd_tr, 6).tolist()}")
    lines.append(f"Chỉ số dòng trong train (xen kẽ +, -, +, -, +, -): {idx}")
    for k in range(6):
        lines.append(
            f"  Mẫu {k+1} (idx={idx[k]}): raw=({X6_raw[k,0]:.4f}, {X6_raw[k,1]:.4f}) "
            f"-> x=({X6[k,0]:.4f}, {X6[k,1]:.4f}), y_01={y6_01[k]}, y_pm1={y6_pm1[k]:+d}"
        )

    # ── B7.1 (a): 1 bước Batch GD Logistic (không chính quy hóa, w̃0=0, η=0.1) ──
    X6_tilde = np.hstack([X6, np.ones((6, 1))])
    w_tilde = np.zeros(3, dtype=np.float64)
    eta = 0.1
    z_lg = X6_tilde @ w_tilde
    yhat_lg = _sigmoid(z_lg)
    err_lg = yhat_lg - y6_01
    loss_i_lg = -(y6_01 * np.log(yhat_lg) + (1 - y6_01) * np.log(1 - yhat_lg))
    J0_lg = float(np.mean(loss_i_lg))
    grad_lg = (X6_tilde.T @ err_lg) / 6.0
    w1_tilde = w_tilde - eta * grad_lg
    z1_lg = X6_tilde @ w1_tilde
    yhat1_lg = _sigmoid(z1_lg)
    J1_lg = float(-np.mean(y6_01 * np.log(yhat1_lg) + (1 - y6_01) * np.log(1 - yhat1_lg)))

    lines.append("\n=== B7.1(a). MỘT BƯỚC BATCH GD LOGISTIC ===")
    lines.append(f"w̃^(0) = (0, 0, 0), η = {eta}")
    lines.append(f"ŷ^(0) = {np.round(yhat_lg, 4).tolist()}")
    lines.append(f"J(w̃^(0)) = {J0_lg:.4f}")
    lines.append(f"∇J(w̃^(0)) = ({grad_lg[0]:.4f}, {grad_lg[1]:.4f}, {grad_lg[2]:.4f})")
    lines.append(f"w̃^(1) = ({w1_tilde[0]:.4f}, {w1_tilde[1]:.4f}, {w1_tilde[2]:.4f})")
    lines.append(f"ŷ^(1) = {np.round(yhat1_lg, 4).tolist()}")
    lines.append(f"J(w̃^(1)) = {J1_lg:.4f}")

    # ── B7.1 (b): 1 epoch PLA trên 6 mẫu ──────────────────────────────────────
    w_pla = np.zeros(3, dtype=np.float64)
    pla_steps = []
    lines.append("\n=== B7.1(b). MỘT EPOCH PLA TRÊN 6 MẪU ===")
    for k in range(6):
        xk = X6_tilde[k]
        yk = y6_pm1[k]
        g = float(w_pla @ xk)
        yg = float(yk * g)
        upd = (yg <= 0.0)
        w_before = w_pla.copy()
        if upd:
            w_pla = w_pla + yk * xk
        pla_steps.append({
            'step': k + 1,
            'idx': int(idx[k]),
            'y_pm1': int(yk),
            'x_tilde': xk.tolist(),
            'w_before': w_before.tolist(),
            'g': float(g),
            'y_g': float(yg),
            'updated': bool(upd),
            'w_after': w_pla.tolist(),
        })
        lines.append(
            f"  Bước {k+1} (y={yk:+d}): g={g:.4f}, y·g={yg:.4f}, "
            f"cập nhật={'CÓ' if upd else 'KHÔNG'} -> w̃=({w_pla[0]:.4f}, {w_pla[1]:.4f}, {w_pla[2]:.4f})"
        )
    pla_preds = np.where((X6_tilde @ w_pla) >= 0.0, 1, -1)
    pla_err = int(np.sum(pla_preds != y6_pm1))
    lines.append(f"Lỗi sau 1 epoch PLA trên 6 mẫu: {pla_err}/6")

    # ── B7.2: Mạng 2-2-1 trên mẫu thứ nhất ────────────────────────────────────
    x1 = X6[0]                   # (2,)
    y1 = float(y6_01[0])         # 1.0
    W1 = np.array([[0.2, -0.3], [0.4, 0.1]], dtype=np.float64)   # hàng 1, hàng 2
    b1 = np.array([0.0, 0.0], dtype=np.float64)
    w2 = np.array([0.5, -0.6], dtype=np.float64)
    b2 = 0.0
    eta_mlp = 0.5

    z1 = W1 @ x1 + b1
    a1 = _sigmoid(z1)
    z2 = float(w2 @ a1 + b2)
    yhat1 = float(_sigmoid(z2))
    J0_mlp = float(-(y1 * np.log(yhat1) + (1.0 - y1) * np.log(1.0 - yhat1)))

    # Backward
    delta2 = yhat1 - y1
    grad_w2 = delta2 * a1
    grad_b2 = delta2
    delta1 = (delta2 * w2) * (a1 * (1.0 - a1))
    grad_W1 = np.outer(delta1, x1)
    grad_b1 = delta1

    # Kiểm chứng sai phân hữu hạn cho W1[0, 0]
    eps = 1e-6
    def _loss_w1_00(val):
        W1_tmp = W1.copy()
        W1_tmp[0, 0] = val
        a1_t = _sigmoid(W1_tmp @ x1 + b1)
        yh_t = _sigmoid(float(w2 @ a1_t + b2))
        return float(-(y1 * np.log(yh_t) + (1.0 - y1) * np.log(1.0 - yh_t)))
    num_grad_W1_00 = (_loss_w1_00(W1[0, 0] + eps) - _loss_w1_00(W1[0, 0] - eps)) / (2.0 * eps)

    # Cập nhật tham số
    W1_new = W1 - eta_mlp * grad_W1
    b1_new = b1 - eta_mlp * grad_b1
    w2_new = w2 - eta_mlp * grad_w2
    b2_new = b2 - eta_mlp * grad_b2

    a1_new = _sigmoid(W1_new @ x1 + b1_new)
    yhat_new = float(_sigmoid(float(w2_new @ a1_new + b2_new)))
    J1_mlp = float(-(y1 * np.log(yhat_new) + (1.0 - y1) * np.log(1.0 - yhat_new)))

    lines.append("\n=== B7.2. MỘT BƯỚC MLP 2-2-1 TRÊN MẪU THỨ NHẤT ===")
    lines.append(f"x^(1) = ({x1[0]:.4f}, {x1[1]:.4f}), y = {int(y1)}, η = {eta_mlp}")
    lines.append(f"z^(1) = ({z1[0]:.4f}, {z1[1]:.4f})")
    lines.append(f"a^(1) = ({a1[0]:.4f}, {a1[1]:.4f})")
    lines.append(f"z^(2) = {z2:.4f}, ŷ = {yhat1:.4f}, J^(0) = {J0_mlp:.4f}")
    lines.append(f"δ^(2) = {delta2:.4f}, δ^(1) = ({delta1[0]:.4f}, {delta1[1]:.4f})")
    lines.append(f"∇w^(2) = ({grad_w2[0]:.4f}, {grad_w2[1]:.4f}), ∇b^(2) = {grad_b2:.4f}")
    lines.append(f"∇W^(1) = [[{grad_W1[0,0]:.4f}, {grad_W1[0,1]:.4f}], [{grad_W1[1,0]:.4f}, {grad_W1[1,1]:.4f}]], ∇b^(1) = ({grad_b1[0]:.4f}, {grad_b1[1]:.4f})")
    lines.append(f"Kiểm chứng sai phân hữu hạn ∂J/∂W1[0,0]: giải tích={grad_W1[0,0]:.6f}, số={num_grad_W1_00:.6f}, |diff|={abs(grad_W1[0,0]-num_grad_W1_00):.2e}")
    lines.append(f"W^(1)_mới = [[{W1_new[0,0]:.4f}, {W1_new[0,1]:.4f}], [{W1_new[1,0]:.4f}, {W1_new[1,1]:.4f}]], b^(1)_mới = ({b1_new[0]:.4f}, {b1_new[1]:.4f})")
    lines.append(f"w^(2)_mới = ({w2_new[0]:.4f}, {w2_new[1]:.4f}), b^(2)_mới = {b2_new:.4f}")
    lines.append(f"J^(1) sau cập nhật = {J1_mlp:.4f}")

    # ── B7.3: PCA & LDA trên 6 mẫu × 2 đặc trưng ──────────────────────────────
    mu6 = X6.mean(axis=0)
    Xc6 = X6 - mu6
    cov6 = (Xc6.T @ Xc6) / (6 - 1)
    eigvals, eigvecs = np.linalg.eigh(cov6)
    order = np.argsort(eigvals)[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]
    for j in range(2):
        m_i = np.argmax(np.abs(eigvecs[:, j]))
        if eigvecs[m_i, j] < 0:
            eigvecs[:, j] *= -1.0
    var_ratio = eigvals / eigvals.sum()
    z_pca_1 = Xc6[0] @ eigvecs

    # LDA 2 lớp
    X6_pos = X6[y6_01 == 1]
    X6_neg = X6[y6_01 == 0]
    m_pos = X6_pos.mean(axis=0)
    m_neg = X6_neg.mean(axis=0)
    m_diff = m_pos - m_neg
    S_pos = (X6_pos - m_pos).T @ (X6_pos - m_pos)
    S_neg = (X6_neg - m_neg).T @ (X6_neg - m_neg)
    SW = S_pos + S_neg
    reg_used = False
    if np.linalg.cond(SW) > 1e8:
        SW = SW + 1e-3 * np.eye(2)
        reg_used = True
    w_lda_unnorm = np.linalg.solve(SW, m_diff)
    w_lda = w_lda_unnorm / np.linalg.norm(w_lda_unnorm)
    proj_lda = X6 @ w_lda
    z_pca_all = Xc6 @ eigvecs

    lines.append("\n=== B7.3. PCA & LDA TRÊN 6 MẪU × 2 ĐẶC TRƯNG ===")
    lines.append(f"PCA mean = ({mu6[0]:.4f}, {mu6[1]:.4f})")
    lines.append(f"PCA cov (chia n-1=5) = [[{cov6[0,0]:.4f}, {cov6[0,1]:.4f}], [{cov6[1,0]:.4f}, {cov6[1,1]:.4f}]]")
    lines.append(f"PCA trị riêng: λ1 = {eigvals[0]:.4f}, λ2 = {eigvals[1]:.4f}")
    lines.append(f"PCA véc-tơ riêng: v1 = ({eigvecs[0,0]:.4f}, {eigvecs[1,0]:.4f}), v2 = ({eigvecs[0,1]:.4f}, {eigvecs[1,1]:.4f})")
    lines.append(f"Tỉ lệ phương sai giải thích: ({var_ratio[0]*100:.2f}%, {var_ratio[1]*100:.2f}%)")
    lines.append(f"Tọa độ chiếu PCA mẫu thứ 1: ({z_pca_1[0]:.4f}, {z_pca_1[1]:.4f})")
    lines.append(f"LDA m+ = ({m_pos[0]:.4f}, {m_pos[1]:.4f}), m- = ({m_neg[0]:.4f}, {m_neg[1]:.4f})")
    lines.append(f"LDA SW (reg={reg_used}) = [[{SW[0,0]:.4f}, {SW[0,1]:.4f}], [{SW[1,0]:.4f}, {SW[1,1]:.4f}]]")
    lines.append(f"LDA w (‖w‖=1) = ({w_lda[0]:.4f}, {w_lda[1]:.4f})")
    lines.append(f"Giá trị chiếu LDA 6 mẫu: {np.round(proj_lda, 4).tolist()}")

    out_txt = os.path.join(TAB_DIR, 'b7_hand_calc.txt')
    with open(out_txt, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    detail = {
        'seed': int(SEED),
        'top2_cols': top2_cols,
        'fisher_scores': [float(fisher[top2_idx[0]]), float(fisher[top2_idx[1]])],
        'mu_tr': mu_tr.tolist(),
        'sd_tr': sd_tr.tolist(),
        'idx': idx,
        'samples': [
            {
                'k': k + 1,
                'idx': int(idx[k]),
                'raw': X6_raw[k].tolist(),
                'x': X6[k].tolist(),
                'y_01': int(y6_01[k]),
                'y_pm1': int(y6_pm1[k]),
            }
            for k in range(6)
        ],
        'b71a': {
            'w0': w_tilde.tolist(),
            'eta': float(eta),
            'z0': z_lg.tolist(),
            'yhat0': yhat_lg.tolist(),
            'err0': err_lg.tolist(),
            'loss_i0': loss_i_lg.tolist(),
            'J0': float(J0_lg),
            'grad0': grad_lg.tolist(),
            'w1': w1_tilde.tolist(),
            'z1': z1_lg.tolist(),
            'yhat1': yhat1_lg.tolist(),
            'J1': float(J1_lg),
        },
        'b71b': {
            'w0': [0.0, 0.0, 0.0],
            'steps': pla_steps,
            'final_w': w_pla.tolist(),
            'final_err': int(pla_err),
        },
        'b72': {
            'x1': x1.tolist(),
            'y1': int(y1),
            'eta': float(eta_mlp),
            'W1': W1.tolist(),
            'b1': b1.tolist(),
            'w2': w2.tolist(),
            'b2': float(b2),
            'z1': z1.tolist(),
            'a1': a1.tolist(),
            'z2': float(z2),
            'yhat': float(yhat1),
            'J0': float(J0_mlp),
            'delta2': float(delta2),
            'delta1': delta1.tolist(),
            'grad_w2': grad_w2.tolist(),
            'grad_b2': float(grad_b2),
            'grad_W1': grad_W1.tolist(),
            'grad_b1': grad_b1.tolist(),
            'num_grad_W1_00': float(num_grad_W1_00),
            'abs_diff_fd': float(abs(grad_W1[0, 0] - num_grad_W1_00)),
            'W1_new': W1_new.tolist(),
            'b1_new': b1_new.tolist(),
            'w2_new': w2_new.tolist(),
            'b2_new': float(b2_new),
            'a1_new': a1_new.tolist(),
            'yhat_new': float(yhat_new),
            'J1': float(J1_mlp),
        },
        'b73': {
            'mu6': mu6.tolist(),
            'Xc6': Xc6.tolist(),
            'cov6': cov6.tolist(),
            'cov_trace': float(np.trace(cov6)),
            'cov_det': float(np.linalg.det(cov6)),
            'eigvals': eigvals.tolist(),
            'eigvecs': eigvecs.tolist(),
            'var_ratio': var_ratio.tolist(),
            'z_pca_1': z_pca_1.tolist(),
            'z_pca_all': z_pca_all.tolist(),
            'm_pos': m_pos.tolist(),
            'm_neg': m_neg.tolist(),
            'm_diff': m_diff.tolist(),
            'S_pos': S_pos.tolist(),
            'S_neg': S_neg.tolist(),
            'SW': SW.tolist(),
            'SW_det': float(np.linalg.det(SW)),
            'SW_inv': np.linalg.inv(SW).tolist(),
            'reg_used': bool(reg_used),
            'w_lda_unnorm': w_lda_unnorm.tolist(),
            'w_lda': w_lda.tolist(),
            'proj_lda': proj_lda.tolist(),
            'm_proj_pos': float(m_pos @ w_lda),
            'm_proj_neg': float(m_neg @ w_lda),
        },
    }
    out_json = os.path.join(TAB_DIR, 'b7_hand_calc_detail.json')
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(detail, f, ensure_ascii=False, indent=2)

    print('\n'.join(lines))
    print(f"\n✓ Đã lưu đối chiếu tính tay: {out_txt} & {out_json}")


if __name__ == '__main__':
    run_hand_calc()
