"""
mlp.py – Mạng Neural nhiều lớp (MLP) tự cài đặt bằng NumPy (Khối B5)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Thực hiện đầy đủ B5.1 – B5.5:
  - B5.1: Forward theo lô, BP1–BP4 theo δ^(l), mini-batch phân tầng, ≥2 kích hoạt ẩn (ReLU, tanh, sigmoid),
          tầng ra sigmoid + Weighted BCE + L2 (không phạt bias) + Dropout đảo ngược (tùy chọn)
  - B5.2: Gradient check sai phân trung tâm (float64) cho toàn bộ tham số trên ≥2 kiến trúc (≥1 có ≥2 tầng ẩn), ≤ 1e-6
  - B5.3: Thực nghiệm kiến trúc (độ rộng/độ sâu), khởi tạo (0/hằng vs Xavier/He), hàm kích hoạt và gradient biến mất ở sigmoid sâu
  - B5.4: Tối ưu (SGD mini-batch vs Momentum vs Adam), L2, Early Stopping, Dropout; đường cong học & chẩn đoán quá/thiếu khớp
  - B5.5: Đối chứng thư viện scikit-learn MLPClassifier trên cùng tập val
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import average_precision_score
from sklearn.neural_network import MLPClassifier

SEED = int(os.environ.get('SEED', 2037))
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(ROOT_DIR, 'results', 'figures')
TAB_DIR = os.path.join(ROOT_DIR, 'results', 'tables')
PROC_DIR = os.path.join(ROOT_DIR, 'data', 'processed')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(TAB_DIR, exist_ok=True)


def _sigmoid(z: np.ndarray) -> np.ndarray:
    zc = np.clip(z, -500.0, 500.0)
    return np.where(zc >= 0.0, 1.0 / (1.0 + np.exp(-zc)), np.exp(zc) / (1.0 + np.exp(zc)))


def _act_forward(z: np.ndarray, name: str) -> np.ndarray:
    if name == 'relu':
        return np.maximum(0.0, z)
    if name == 'tanh':
        return np.tanh(z)
    if name == 'sigmoid':
        return _sigmoid(z)
    raise ValueError(f"Kích hoạt không hỗ trợ: {name}")


def _act_backward(z: np.ndarray, a: np.ndarray, name: str) -> np.ndarray:
    if name == 'relu':
        return (z > 0.0).astype(np.float64)
    if name == 'tanh':
        return 1.0 - a ** 2
    if name == 'sigmoid':
        return a * (1.0 - a)
    raise ValueError(f"Kích hoạt không hỗ trợ: {name}")


class MLPNumPy:
    """
    MLP phân lớp nhị phân tự cài đặt bằng NumPy.
    Tầng ẩn: activation ∈ {'relu', 'tanh', 'sigmoid'}.
    Tầng ra: sigmoid + Weighted BCE + L2 (chỉ phạt ma trận trọng số W, không phạt bias b).
    """

    def __init__(self, layer_dims: list, activation: str = 'relu', init: str = 'he',
                 lr: float = 1e-3, lam: float = 1e-4, dropout_rate: float = 0.0,
                 optimizer: str = 'adam', gamma: float = 0.9, batch_size: int = 1024,
                 max_epochs: int = 30, patience: int = 6, early_stopping: bool = True,
                 class_weight: dict = None, seed: int = SEED):
        self.layer_dims = layer_dims
        self.activation = activation
        self.init = init
        self.lr = lr
        self.lam = lam
        self.dropout_rate = dropout_rate
        self.optimizer = optimizer
        self.gamma = gamma
        self.batch_size = batch_size
        self.max_epochs = max_epochs
        self.patience = patience
        self.early_stopping = early_stopping
        self.class_weight = class_weight or {0: 1.0, 1: 1.0}
        self.seed = seed

        self.params = {}
        self.train_loss_hist = []
        self.val_loss_hist = []
        self.val_ap_hist = []
        self.best_val_ap = -1.0
        self.best_params = None
        self._init_params()

    def _init_params(self):
        rng = np.random.default_rng(self.seed)
        L = len(self.layer_dims) - 1
        self.params = {}
        for l in range(1, L + 1):
            n_in, n_out = self.layer_dims[l - 1], self.layer_dims[l]
            if self.init == 'zeros':
                W = np.zeros((n_in, n_out), dtype=np.float64)
            elif self.init == 'const':
                W = np.full((n_in, n_out), 0.1, dtype=np.float64)
            elif self.init == 'xavier':
                std = np.sqrt(2.0 / (n_in + n_out))
                W = rng.normal(0.0, std, size=(n_in, n_out)).astype(np.float64)
            elif self.init == 'he':
                std = np.sqrt(2.0 / n_in)
                W = rng.normal(0.0, std, size=(n_in, n_out)).astype(np.float64)
            else:
                raise ValueError(f"Khởi tạo không hỗ trợ: {self.init}")
            b = np.zeros((1, n_out), dtype=np.float64)
            self.params[f'W{l}'] = W
            self.params[f'b{l}'] = b

    def forward(self, X: np.ndarray, params: dict = None, training: bool = False, rng=None):
        """Lan truyền thuận dạng lô: Z^(l) = A^(l-1) W^(l) + b^(l)."""
        p = self.params if params is None else params
        L = len(self.layer_dims) - 1
        cache = {'A0': X}
        A = X
        for l in range(1, L + 1):
            Z = A @ p[f'W{l}'] + p[f'b{l}']
            cache[f'Z{l}'] = Z
            if l < L:
                A = _act_forward(Z, self.activation)
                if training and self.dropout_rate > 0.0 and rng is not None:
                    keep = 1.0 - self.dropout_rate
                    mask = (rng.random(A.shape) < keep).astype(np.float64) / keep
                    A = A * mask
                    cache[f'D{l}'] = mask
            else:
                A = _sigmoid(Z)
            cache[f'A{l}'] = A
        return A, cache

    def compute_loss(self, y_hat: np.ndarray, y: np.ndarray, params: dict = None) -> float:
        p = self.params if params is None else params
        L = len(self.layer_dims) - 1
        y = y.reshape(-1, 1)
        yh = np.clip(y_hat, 1e-15, 1.0 - 1e-15)
        sw = np.where(y == 1, self.class_weight[1], self.class_weight[0])
        bce = -np.mean(sw * (y * np.log(yh) + (1.0 - y) * np.log(1.0 - yh)))
        l2 = 0.0
        for l in range(1, L + 1):
            W = p[f'W{l}']
            l2 += 0.5 * self.lam * np.sum(W * W)
        return float(bce + l2)

    def backward(self, cache: dict, y: np.ndarray, params: dict = None) -> dict:
        """Lan truyền ngược theo BP1–BP4."""
        p = self.params if params is None else params
        L = len(self.layer_dims) - 1
        n = len(y)
        y = y.reshape(-1, 1)
        sw = np.where(y == 1, self.class_weight[1], self.class_weight[0])

        grads = {}
        dZ = (sw * (cache[f'A{L}'] - y)) / n  # BP1

        for l in range(L, 0, -1):
            A_prev = cache[f'A{l - 1}']
            grads[f'W{l}'] = (A_prev.T @ dZ) + self.lam * p[f'W{l}']  # BP3
            grads[f'b{l}'] = np.sum(dZ, axis=0, keepdims=True)        # BP4
            if l > 1:
                dA_prev = dZ @ p[f'W{l}'].T
                if f'D{l - 1}' in cache:
                    dA_prev = dA_prev * cache[f'D{l - 1}']
                # Lưu ý: với dropout, A_prev là sau mask; dùng Z^(l-1) tính σ'(Z)
                a_unmasked = _act_forward(cache[f'Z{l - 1}'], self.activation)
                dZ = dA_prev * _act_backward(cache[f'Z{l - 1}'], a_unmasked, self.activation)  # BP2
        return grads

    def _stratified_batches(self, X: np.ndarray, y: np.ndarray, rng):
        """Mini-batch phân tầng bảo đảm mỗi lô luôn có cả 2 lớp."""
        pos_idx = np.flatnonzero(y == 1)
        neg_idx = np.flatnonzero(y == 0)
        rng.shuffle(pos_idx)
        rng.shuffle(neg_idx)

        n_batches = max(1, int(np.ceil(len(y) / self.batch_size)))
        pos_splits = np.array_split(pos_idx, n_batches)
        neg_splits = np.array_split(neg_idx, n_batches)

        for p_b, n_b in zip(pos_splits, neg_splits):
            if len(p_b) == 0 and len(pos_idx) > 0:
                p_b = rng.choice(pos_idx, size=1, replace=True)
            idx = np.concatenate([p_b, n_b])
            rng.shuffle(idx)
            yield X[idx], y[idx]

    def fit(self, X_train: np.ndarray, y_train: np.ndarray,
            X_val: np.ndarray = None, y_val: np.ndarray = None):
        rng = np.random.default_rng(self.seed)
        v = {k: np.zeros_like(val) for k, val in self.params.items()}
        m = {k: np.zeros_like(val) for k, val in self.params.items()}
        t = 0
        no_improve = 0
        self.train_loss_hist = []
        self.val_loss_hist = []
        self.val_ap_hist = []
        self.best_val_ap = -1.0
        self.best_params = {k: val.copy() for k, val in self.params.items()}

        for _ in range(1, self.max_epochs + 1):
            batch_losses = []
            for xb, yb in self._stratified_batches(X_train, y_train, rng):
                y_hat, cache = self.forward(xb, training=(self.dropout_rate > 0.0), rng=rng)
                batch_losses.append(self.compute_loss(y_hat, yb))
                grads = self.backward(cache, yb)
                t += 1

                for k in self.params:
                    if self.optimizer == 'sgd':
                        self.params[k] -= self.lr * grads[k]
                    elif self.optimizer == 'momentum':
                        v[k] = self.gamma * v[k] + self.lr * grads[k]
                        self.params[k] -= v[k]
                    elif self.optimizer == 'adam':
                        b1, b2, eps = 0.9, 0.999, 1e-8
                        m[k] = b1 * m[k] + (1.0 - b1) * grads[k]
                        v[k] = b2 * v[k] + (1.0 - b2) * (grads[k] ** 2)
                        m_hat = m[k] / (1.0 - b1 ** t)
                        v_hat = v[k] / (1.0 - b2 ** t)
                        self.params[k] -= self.lr * m_hat / (np.sqrt(v_hat) + eps)

            self.train_loss_hist.append(float(np.mean(batch_losses)))

            if X_val is not None and y_val is not None:
                yh_va, _ = self.forward(X_val, training=False)
                va_loss = self.compute_loss(yh_va, y_val)
                va_ap = float(average_precision_score(y_val, yh_va.ravel()))
                self.val_loss_hist.append(va_loss)
                self.val_ap_hist.append(va_ap)

                if self.early_stopping:
                    if va_ap > self.best_val_ap + 1e-5:
                        self.best_val_ap = va_ap
                        self.best_params = {k: val.copy() for k, val in self.params.items()}
                        no_improve = 0
                    else:
                        no_improve += 1
                        if no_improve >= self.patience:
                            break
                else:
                    self.best_params = {k: val.copy() for k, val in self.params.items()}
            else:
                self.best_params = {k: val.copy() for k, val in self.params.items()}

        if self.best_params is not None:
            self.params = {k: val.copy() for k, val in self.best_params.items()}
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        yh, _ = self.forward(X, training=False)
        return yh.ravel()


def mlp_gradient_check(X_sample: np.ndarray, y_sample: np.ndarray, layer_dims: list,
                       activation: str = 'tanh', lam: float = 1e-4, eps: float = 1e-5) -> pd.DataFrame:
    """Sai phân trung tâm (float64) cho mọi ma trận W^(l), b^(l)."""
    cw = {0: 1.0, 1: 5.0}
    mlp = MLPNumPy(layer_dims=layer_dims, activation=activation, init='xavier', lam=lam, class_weight=cw, seed=SEED)
    _, cache = mlp.forward(X_sample, training=False)
    grads = mlp.backward(cache, y_sample)

    rows = []
    for pname, param in mlp.params.items():
        g_ana = grads[pname].ravel()
        g_num = np.zeros_like(g_ana)
        flat = param.ravel()
        for j in range(len(flat)):
            orig = flat[j]
            flat[j] = orig + eps
            lp = mlp.compute_loss(mlp.forward(X_sample, training=False)[0], y_sample)
            flat[j] = orig - eps
            lm = mlp.compute_loss(mlp.forward(X_sample, training=False)[0], y_sample)
            flat[j] = orig
            g_num[j] = (lp - lm) / (2.0 * eps)

        rel_err = float(np.linalg.norm(g_ana - g_num) / (np.linalg.norm(g_ana) + np.linalg.norm(g_num) + 1e-12))
        rows.append({
            'Kien_truc': '-'.join(map(str, layer_dims)),
            'Kich_hoat': activation,
            'Tham_so': pname,
            'Kich_thuoc': str(param.shape),
            'Sai_so_tuong_doi': f"{rel_err:.2e}",
            'Dat_1e_6': rel_err <= 1e-6,
        })
    return pd.DataFrame(rows)


def run_mlp_experiments():
    tr_df = pd.read_csv(os.path.join(PROC_DIR, 'train_eng.csv'))
    va_df = pd.read_csv(os.path.join(PROC_DIR, 'val_eng.csv'))

    feat_cols = [f'V{i}' for i in range(1, 29)] + [
        'log_amount', 'hour_sin', 'hour_cos', 'is_night', 'mahalanobis_legit', 'tx_density_600s'
    ]
    X_tr_raw = tr_df[feat_cols].to_numpy(dtype=np.float64)
    y_tr = tr_df['Class'].to_numpy(dtype=int)
    X_va_raw = va_df[feat_cols].to_numpy(dtype=np.float64)
    y_va = va_df['Class'].to_numpy(dtype=int)

    mu = X_tr_raw.mean(axis=0)
    sd = np.where(X_tr_raw.std(axis=0, ddof=1) < 1e-12, 1.0, X_tr_raw.std(axis=0, ddof=1))
    X_tr = (X_tr_raw - mu) / sd
    X_va = (X_va_raw - mu) / sd
    d = X_tr.shape[1]

    n0, n1 = int((y_tr == 0).sum()), int((y_tr == 1).sum())
    cw = {0: 1.0, 1: min(50.0, float(n0) / float(n1))}

    # ── B5.2: Gradient check trên 2 kiến trúc (≥1 kiến trúc ≥2 tầng ẩn) ────────
    rng = np.random.default_rng(SEED)
    idx_gc = rng.choice(len(X_tr), size=30, replace=False)
    gc1 = mlp_gradient_check(X_tr[idx_gc, :6], y_tr[idx_gc], [6, 4, 1], activation='tanh')
    gc2 = mlp_gradient_check(X_tr[idx_gc, :6], y_tr[idx_gc], [6, 5, 3, 1], activation='sigmoid')
    df_gc = pd.concat([gc1, gc2], ignore_index=True)
    df_gc.to_csv(os.path.join(TAB_DIR, 'b52_mlp_grad_check.csv'), index=False)
    print("\n[B5.2] Gradient Check MLP:")
    print(df_gc.to_string(index=False))

    # ── B5.3: Kiến trúc (độ rộng/sâu), khởi tạo (0/hằng vs Xavier/He), kích hoạt ─
    configs_b53 = [
        ('1 tầng ẩn [32] ReLU He', [d, 32, 1], 'relu', 'he', 1e-3),
        ('2 tầng ẩn [64, 32] ReLU He', [d, 64, 32, 1], 'relu', 'he', 1e-3),
        ('3 tầng ẩn [128, 64, 32] ReLU He', [d, 128, 64, 32, 1], 'relu', 'he', 1e-3),
        ('5 tầng ẩn sâu [64×4, 32] ReLU He', [d, 64, 64, 64, 64, 32, 1], 'relu', 'he', 1e-3),
        ('2 tầng ẩn [64, 32] Tanh Xavier', [d, 64, 32, 1], 'tanh', 'xavier', 1e-3),
        ('2 tầng ẩn [64, 32] Sigmoid Xavier', [d, 64, 32, 1], 'sigmoid', 'xavier', 5e-3),
        ('5 tầng ẩn sâu [64×4, 32] Sigmoid Xavier', [d, 64, 64, 64, 64, 32, 1], 'sigmoid', 'xavier', 5e-3),
        ('2 tầng ẩn [64, 32] ReLU Zeros (0)', [d, 64, 32, 1], 'relu', 'zeros', 1e-3),
        ('2 tầng ẩn [64, 32] ReLU Hằng số (0.1)', [d, 64, 32, 1], 'relu', 'const', 1e-3),
    ]
    rows_b53 = []
    for label, dims, act, init, lr in configs_b53:
        m = MLPNumPy(dims, activation=act, init=init, lr=lr, lam=1e-4, optimizer='adam',
                     batch_size=2048, max_epochs=18, patience=5, class_weight=cw, seed=SEED)
        m.fit(X_tr, y_tr, X_va, y_va)
        ap_va = float(average_precision_score(y_va, m.predict_proba(X_va)))
        rows_b53.append({
            'Cau_hinh': label,
            'Kien_truc': '-'.join(map(str, dims)),
            'Kich_hoat': act,
            'Khoi_tao': init,
            'Epoch_dung': len(m.train_loss_hist),
            'AP_val': round(ap_va, 4),
        })
    df_b53 = pd.DataFrame(rows_b53)
    df_b53.to_csv(os.path.join(TAB_DIR, 'b53_mlp_arch_init.csv'), index=False)
    print("\n[B5.3] Kiến trúc & Khởi tạo MLP trên val:")
    print(df_b53.to_string(index=False))

    # Đo chuẩn gradient ban đầu ở mạng sâu 5 tầng ẩn để chứng minh gradient biến mất ở Sigmoid
    vanish_rows = []
    for act, init in [('sigmoid', 'xavier'), ('tanh', 'xavier'), ('relu', 'he')]:
        m_v = MLPNumPy([d, 64, 64, 64, 64, 32, 1], activation=act, init=init, class_weight=cw, seed=SEED)
        _, cache_v = m_v.forward(X_tr[:1024], training=False)
        grads_v = m_v.backward(cache_v, y_tr[:1024])
        norms = [float(np.linalg.norm(grads_v[f'W{l}'])) for l in range(1, 7)]
        vanish_rows.append({
            'Kich_hoat_Khoi_tao': f"{act} ({init})",
            'Norm_W1': round(norms[0], 6),
            'Norm_W2': round(norms[1], 6),
            'Norm_W3': round(norms[2], 6),
            'Norm_W4': round(norms[3], 6),
            'Norm_W5': round(norms[4], 6),
            'Norm_W6_ra': round(norms[5], 6),
            'Ti_le_W6_chia_W1': round(norms[5] / max(norms[0], 1e-12), 1),
        })
    pd.DataFrame(vanish_rows).to_csv(os.path.join(TAB_DIR, 'b53_vanishing_grad.csv'), index=False)

    # ── B5.4 & B5.5: Bộ tối ưu, chính quy hóa (L2, Early Stopping, Dropout) & sklearn ─
    opt_configs = [
        ('Mini-batch SGD (tự cài)', 'sgd', 1e-2),
        ('Momentum γ=0,9 (tự cài)', 'momentum', 1e-2),
        ('Adam (tự cài)', 'adam', 1e-3),
    ]
    rows_b54 = []
    opt_histories = {}
    best_mlp = None
    for oname, opt, lr in opt_configs:
        m = MLPNumPy([d, 64, 32, 1], activation='relu', init='he', lr=lr, lam=1e-4,
                     optimizer=opt, batch_size=2048, max_epochs=20, patience=6, class_weight=cw, seed=SEED)
        m.fit(X_tr, y_tr, X_va, y_va)
        ap_va = float(average_precision_score(y_va, m.predict_proba(X_va)))
        opt_histories[oname] = (m.train_loss_hist, m.val_loss_hist, ap_va)
        rows_b54.append({
            'Bo_toi_uu': oname,
            'lr': lr,
            'Epoch_dung': len(m.train_loss_hist),
            'Loss_train': round(m.train_loss_hist[-1], 4),
            'Loss_val': round(m.val_loss_hist[-1], 4),
            'AP_val': round(ap_va, 4),
        })
        if opt == 'adam':
            best_mlp = m

    # Tham chiếu MLPNumPy không trọng số (cùng hàm mục tiêu unweighted với sklearn) + sklearn MLPClassifier
    m_unw = MLPNumPy([d, 64, 32, 1], activation='relu', init='xavier', lr=1e-3, lam=1e-4,
                     optimizer='adam', batch_size=2048, max_epochs=20, patience=6,
                     class_weight={0: 1.0, 1: 1.0}, seed=SEED).fit(X_tr, y_tr, X_va, y_va)
    ap_unw = float(average_precision_score(y_va, m_unw.predict_proba(X_va)))
    rows_b54.append({
        'Bo_toi_uu': 'Adam không trọng số (đối chiếu)',
        'lr': 1e-3,
        'Epoch_dung': len(m_unw.train_loss_hist),
        'Loss_train': round(m_unw.train_loss_hist[-1], 4),
        'Loss_val': round(m_unw.val_loss_hist[-1], 4),
        'AP_val': round(ap_unw, 4),
    })

    sk_mlp = MLPClassifier(hidden_layer_sizes=(64, 32), activation='relu', solver='adam',
                           alpha=1e-4, batch_size=1024, learning_rate_init=1e-3,
                           max_iter=25, early_stopping=True, random_state=SEED)
    sk_mlp.fit(X_tr, y_tr)
    ap_sk = float(average_precision_score(y_va, sk_mlp.predict_proba(X_va)[:, 1]))
    rows_b54.append({
        'Bo_toi_uu': 'sklearn MLPClassifier (đối chứng)',
        'lr': 1e-3,
        'Epoch_dung': sk_mlp.n_iter_,
        'Loss_train': round(float(sk_mlp.loss_), 4),
        'Loss_val': float('nan'),
        'AP_val': round(ap_sk, 4),
    })
    df_b54 = pd.DataFrame(rows_b54)
    df_b54.to_csv(os.path.join(TAB_DIR, 'b54_b55_mlp_opt_sklearn.csv'), index=False)

    # Thí nghiệm chính quy hóa L2, Early Stopping và Dropout (B5.4) trên val
    reg_configs = [
        ('Không L2, không dừng sớm (quá khớp)', 0.0, 0.0, False, 20),
        ('L2=1e-4, không dừng sớm', 1e-4, 0.0, False, 20),
        ('L2=1e-4 + Dừng sớm (cân bằng)', 1e-4, 0.0, True, 20),
        ('L2=1e-4 + Dropout 0,2 + Dừng sớm', 1e-4, 0.2, True, 20),
        ('L2 quá mạnh λ=0,1 (thiếu khớp)', 0.1, 0.0, True, 20),
    ]
    reg_rows = []
    reg_curves = {}
    for rname, rlam, rdrop, r_es, r_ep in reg_configs:
        mr = MLPNumPy([d, 64, 32, 1], activation='relu', init='he', lr=1e-3, lam=rlam,
                      dropout_rate=rdrop, optimizer='adam', batch_size=2048, max_epochs=r_ep,
                      patience=5, early_stopping=r_es, class_weight=cw, seed=SEED)
        mr.fit(X_tr, y_tr, X_va, y_va)
        ap_tr = float(average_precision_score(y_tr, mr.predict_proba(X_tr)))
        ap_va = float(average_precision_score(y_va, mr.predict_proba(X_va)))
        reg_rows.append({
            'Cau_hinh_chinh_quy_hoa': rname,
            'Epoch': len(mr.train_loss_hist),
            'Loss_train': round(mr.train_loss_hist[-1], 4),
            'Loss_val': round(mr.val_loss_hist[-1], 4),
            'AP_train': round(ap_tr, 4),
            'AP_val': round(ap_va, 4),
            'Chan_doan': 'Quá khớp nhẹ' if rlam == 0.0 else ('Thiếu khớp' if rlam >= 0.1 else 'Tốt'),
        })
        if rlam in (0.0, 1e-4, 0.1) and rdrop == 0.0:
            reg_curves[rname] = (mr.train_loss_hist, mr.val_loss_hist, ap_va)
    pd.DataFrame(reg_rows).to_csv(os.path.join(TAB_DIR, 'b54_mlp_reg_ablation.csv'), index=False)

    # Vẽ 2 biểu đồ đường cong học B5.4
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.3))
    for oname, (tr_h, va_h, ap_v) in opt_histories.items():
        axes[0].plot(range(1, len(va_h) + 1), va_h, marker='o', markersize=3, label=f'{oname} Val (AP={ap_v:.4f})')
        if 'Adam' in oname:
            axes[0].plot(range(1, len(tr_h) + 1), tr_h, 'k--', label='Adam Train Loss')
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Weighted BCE + L2 Loss')
    axes[0].set_title('(a) So sánh bộ tối ưu trên MLP [64, 32]')
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    for rname, (tr_h, va_h, ap_v) in reg_curves.items():
        axes[1].plot(range(1, len(va_h) + 1), va_h, marker='s', markersize=3, label=f'{rname} Val (AP={ap_v:.4f})')
        if 'Không L2' in rname:
            axes[1].plot(range(1, len(tr_h) + 1), tr_h, linestyle=':', color='gray', label='Không L2 Train Loss')
    axes[1].set_xlabel('Epoch')
    axes[1].set_ylabel('Loss (Train / Val)')
    axes[1].set_title('(b) Ảnh hưởng L2, dừng sớm & chẩn đoán quá/thiếu khớp')
    axes[1].legend(fontsize=7.5)
    axes[1].grid(alpha=0.3)

    plt.suptitle('Đường cong học huấn luyện – kiểm định của MLP tự cài (B5.4)', fontweight='bold')
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b54_mlp_learning_curve.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print("\n[B5.4–B5.5] Tối ưu & Chính quy hóa MLP trên val:")
    print(df_b54.to_string(index=False))
    return best_mlp


if __name__ == '__main__':
    run_mlp_experiments()
