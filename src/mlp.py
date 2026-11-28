"""
mlp.py – Mạng Neural nhiều lớp (MLP) tự cài đặt bằng NumPy (Khối B5)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Thực hiện đầy đủ B5.1 – B5.5:
  - B5.1: Forward theo lô, BP1–BP4 theo δ^(l), mini-batch phân tầng, ≥2 kích hoạt ẩn, sigmoid+BCE trọng số
  - B5.2: Gradient check sai phân trung tâm (float64) cho toàn bộ tham số trên 2 kiến trúc (≥2 tầng ẩn), ≤ 1e-6
  - B5.3: Thực nghiệm ≥3 kiến trúc, khởi tạo 0 vs Xavier/He, ≥2 hàm kích hoạt (ReLU, tanh, sigmoid)
  - B5.4: So sánh SGD mini-batch, Momentum, Adam; L2 & Early Stopping; đường cong học train–val
  - B5.5: Đối chứng sklearn MLPClassifier trên cùng tập val
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import average_precision_score
from sklearn.neural_network import MLPClassifier

SEED = 2037
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(ROOT_DIR, 'results', 'figures')
TAB_DIR = os.path.join(ROOT_DIR, 'results', 'tables')
PROC_DIR = os.path.join(ROOT_DIR, 'data', 'processed')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(TAB_DIR, exist_ok=True)


# ── Hàm kích hoạt & đạo hàm ──────────────────────────────────────────────────
def _sigmoid(z: np.ndarray) -> np.ndarray:
    z = np.clip(z, -500.0, 500.0)
    return 1.0 / (1.0 + np.exp(-z))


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


# ── Lớp MLPNumPy ─────────────────────────────────────────────────────────────
class MLPNumPy:
    """
    MLP phân lớp nhị phân tự cài đặt bằng NumPy.
    Tầng ẩn: activation ∈ {'relu', 'tanh', 'sigmoid'}.
    Tầng ra: sigmoid + Weighted BCE + L2 (không phạt bias).
    """

    def __init__(self, layer_dims: list, activation: str = 'relu', init: str = 'he',
                 lr: float = 1e-3, lam: float = 1e-4, optimizer: str = 'adam',
                 gamma: float = 0.9, batch_size: int = 1024, max_epochs: int = 30,
                 patience: int = 6, class_weight: dict = None, seed: int = SEED):
        self.layer_dims = layer_dims
        self.activation = activation
        self.init = init
        self.lr = lr
        self.lam = lam
        self.optimizer = optimizer
        self.gamma = gamma
        self.batch_size = batch_size
        self.max_epochs = max_epochs
        self.patience = patience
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
            elif self.init == 'xavier':
                std = np.sqrt(1.0 / n_in)
                W = rng.normal(0.0, std, size=(n_in, n_out)).astype(np.float64)
            elif self.init == 'he':
                std = np.sqrt(2.0 / n_in)
                W = rng.normal(0.0, std, size=(n_in, n_out)).astype(np.float64)
            else:
                raise ValueError(f"Khởi tạo không hỗ trợ: {self.init}")
            b = np.zeros((1, n_out), dtype=np.float64)
            self.params[f'W{l}'] = W
            self.params[f'b{l}'] = b

    def forward(self, X: np.ndarray, params: dict = None):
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
        # BP1 ở tầng ra (sigmoid + weighted BCE): δ^(L) = (1/N) * wc * (ŷ - y)
        dZ = (sw * (cache[f'A{L}'] - y)) / n

        for l in range(L, 0, -1):
            A_prev = cache[f'A{l - 1}']
            # BP3 & BP4
            grads[f'W{l}'] = (A_prev.T @ dZ) + self.lam * p[f'W{l}']
            grads[f'b{l}'] = np.sum(dZ, axis=0, keepdims=True)
            if l > 1:
                # BP2: δ^(l-1) = (δ^(l) W^(l)ᵀ) ⊙ σ'(Z^(l-1))
                dA_prev = dZ @ p[f'W{l}'].T
                dZ = dA_prev * _act_backward(cache[f'Z{l - 1}'], cache[f'A{l - 1}'], self.activation)
        return grads

    def _stratified_batches(self, X: np.ndarray, y: np.ndarray, rng):
        """Mini-batch phân tầng để mỗi lô luôn có đủ cả 2 lớp (y=0 và y=1)."""
        pos_idx = np.flatnonzero(y == 1)
        neg_idx = np.flatnonzero(y == 0)
        rng.shuffle(pos_idx)
        rng.shuffle(neg_idx)

        n_batches = max(1, int(np.ceil(len(y) / self.batch_size)))
        pos_splits = np.array_split(pos_idx, n_batches)
        neg_splits = np.array_split(neg_idx, n_batches)

        for p_b, n_b in zip(pos_splits, neg_splits):
            # Nếu ít pos hơn số batch, bổ sung ngẫu nhiên 1 mẫu pos để lô luôn đủ 2 lớp
            if len(p_b) == 0 and len(pos_idx) > 0:
                p_b = rng.choice(pos_idx, size=1, replace=True)
            idx = np.concatenate([p_b, n_b])
            rng.shuffle(idx)
            yield X[idx], y[idx]

    def fit(self, X_train: np.ndarray, y_train: np.ndarray,
            X_val: np.ndarray = None, y_val: np.ndarray = None):
        rng = np.random.default_rng(self.seed)
        L = len(self.layer_dims) - 1

        # Bộ đệm cho Momentum / Adam
        v = {k: np.zeros_like(val) for k, val in self.params.items()}
        m = {k: np.zeros_like(val) for k, val in self.params.items()}
        t = 0
        no_improve = 0
        self.best_val_ap = -1.0
        self.best_params = {k: val.copy() for k, val in self.params.items()}

        for epoch in range(1, self.max_epochs + 1):
            for xb, yb in self._stratified_batches(X_train, y_train, rng):
                y_hat, cache = self.forward(xb)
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

            yh_tr, _ = self.forward(X_train)
            tr_loss = self.compute_loss(yh_tr, y_train)
            self.train_loss_hist.append(tr_loss)

            if X_val is not None and y_val is not None:
                yh_va, _ = self.forward(X_val)
                va_loss = self.compute_loss(yh_va, y_val)
                va_ap = float(average_precision_score(y_val, yh_va.ravel()))
                self.val_loss_hist.append(va_loss)
                self.val_ap_hist.append(va_ap)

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

        # Khôi phục trọng số tốt nhất trên val
        if self.best_params is not None:
            self.params = {k: val.copy() for k, val in self.best_params.items()}
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        yh, _ = self.forward(X)
        return yh.ravel()


# ── B5.2: Gradient Check toàn bộ tham số cho 2 kiến trúc ─────────────────────
def mlp_gradient_check(X_sample: np.ndarray, y_sample: np.ndarray, layer_dims: list,
                       activation: str = 'tanh', lam: float = 1e-4, eps: float = 1e-5) -> pd.DataFrame:
    """Sai phân trung tâm (float64) cho mọi ma trận W^(l), b^(l)."""
    cw = {0: 1.0, 1: 5.0}
    mlp = MLPNumPy(layer_dims=layer_dims, activation=activation, init='xavier', lam=lam, class_weight=cw, seed=SEED)
    yh, cache = mlp.forward(X_sample)
    grads = mlp.backward(cache, y_sample)

    rows = []
    for pname, param in mlp.params.items():
        g_ana = grads[pname].ravel()
        g_num = np.zeros_like(g_ana)
        flat = param.ravel()
        for j in range(len(flat)):
            orig = flat[j]
            flat[j] = orig + eps
            lp = mlp.compute_loss(mlp.forward(X_sample)[0], y_sample)
            flat[j] = orig - eps
            lm = mlp.compute_loss(mlp.forward(X_sample)[0], y_sample)
            flat[j] = orig
            g_num[j] = (lp - lm) / (2.0 * eps)

        rel_err = float(np.linalg.norm(g_ana - g_num) / (np.linalg.norm(g_ana) + np.linalg.norm(g_num) + 1e-12))
        rows.append({
            'Kien_truc': '-'.join(map(str, layer_dims)),
            'Tham_so': pname,
            'Kich_thuoc': str(param.shape),
            'Sai_so_tuong_doi': f"{rel_err:.2e}",
            'Dat_1e_6': rel_err <= 1e-6,
        })
    return pd.DataFrame(rows)


def run_mlp_experiments():
    tr_df = pd.read_csv(os.path.join(PROC_DIR, 'train_eng.csv'))
    va_df = pd.read_csv(os.path.join(PROC_DIR, 'val_eng.csv'))

    feat_cols = [f'V{i}' for i in range(1, 29)] + ['log_amount', 'hour_sin', 'hour_cos', 'is_night', 'mahalanobis_legit', 'tx_density_600s']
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

    # B5.2: Gradient check trên 2 kiến trúc (mẫu nhỏ 30 dòng, 6 chiều)
    rng = np.random.default_rng(SEED)
    idx_gc = rng.choice(len(X_tr), size=30, replace=False)
    gc1 = mlp_gradient_check(X_tr[idx_gc, :6], y_tr[idx_gc], [6, 4, 1], activation='tanh')
    gc2 = mlp_gradient_check(X_tr[idx_gc, :6], y_tr[idx_gc], [6, 5, 3, 1], activation='tanh')
    df_gc = pd.concat([gc1, gc2], ignore_index=True)
    df_gc.to_csv(os.path.join(TAB_DIR, 'b52_mlp_grad_check.csv'), index=False)
    print("\n[B5.2] Gradient Check MLP:")
    print(df_gc.to_string(index=False))

    # B5.3: Thực nghiệm kiến trúc, khởi tạo, kích hoạt
    configs_b53 = [
        ('1 tầng ẩn [32] ReLU He', [d, 32, 1], 'relu', 'he', 1e-3),
        ('2 tầng ẩn [64, 32] ReLU He', [d, 64, 32, 1], 'relu', 'he', 1e-3),
        ('3 tầng ẩn [128, 64, 32] ReLU He', [d, 128, 64, 32, 1], 'relu', 'he', 1e-3),
        ('2 tầng ẩn [64, 32] Tanh Xavier', [d, 64, 32, 1], 'tanh', 'xavier', 1e-3),
        ('2 tầng ẩn [64, 32] Sigmoid Xavier', [d, 64, 32, 1], 'sigmoid', 'xavier', 5e-3),
        ('2 tầng ẩn [64, 32] ReLU Zeros (đối xứng)', [d, 64, 32, 1], 'relu', 'zeros', 1e-3),
    ]
    rows_b53 = []
    for label, dims, act, init, lr in configs_b53:
        m = MLPNumPy(dims, activation=act, init=init, lr=lr, lam=1e-4, optimizer='adam',
                     batch_size=1024, max_epochs=25, patience=6, class_weight=cw, seed=SEED)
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

    # B5.4: Tối ưu (SGD vs Momentum vs Adam) & Đường cong học
    opt_configs = [
        ('Mini-batch SGD', 'sgd', 1e-2),
        ('Momentum (gamma=0.9)', 'momentum', 1e-2),
        ('Adam (tu cai)', 'adam', 1e-3),
    ]
    rows_b54 = []
    fig, ax = plt.subplots(figsize=(8, 4.2))
    best_mlp = None
    for oname, opt, lr in opt_configs:
        m = MLPNumPy([d, 64, 32, 1], activation='relu', init='he', lr=lr, lam=1e-4,
                     optimizer=opt, batch_size=1024, max_epochs=25, patience=8, class_weight=cw, seed=SEED)
        m.fit(X_tr, y_tr, X_va, y_va)
        ap_va = float(average_precision_score(y_va, m.predict_proba(X_va)))
        rows_b54.append({
            'Bo_toi_uu': oname,
            'lr': lr,
            'Epoch_dung': len(m.train_loss_hist),
            'Loss_cuoi_train': round(m.train_loss_hist[-1], 4),
            'AP_val': round(ap_va, 4),
        })
        ax.plot(range(1, len(m.val_loss_hist) + 1), m.val_loss_hist, marker='o', markersize=3, label=f'{oname} Val (AP={ap_va:.4f})')
        if opt == 'adam':
            ax.plot(range(1, len(m.train_loss_hist) + 1), m.train_loss_hist, linestyle='--', color='black', label='Adam Train Loss')
            best_mlp = m

    ax.set_xlabel('Epoch')
    ax.set_ylabel('Weighted BCE + L2 Loss (Val)')
    ax.set_title('Đường cong học kiểm định của MLP theo bộ tối ưu (B5.4)')
    ax.legend()
    ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, 'fig_b54_mlp_learning_curve.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)

    # B5.5: Đối chứng sklearn MLPClassifier cùng kiến trúc (64, 32)
    sk_mlp = MLPClassifier(hidden_layer_sizes=(64, 32), activation='relu', solver='adam',
                           alpha=1e-4, batch_size=1024, learning_rate_init=1e-3,
                           max_iter=25, early_stopping=True, random_state=SEED)
    sk_mlp.fit(X_tr, y_tr)
    ap_sk = float(average_precision_score(y_va, sk_mlp.predict_proba(X_va)[:, 1]))
    rows_b54.append({
        'Bo_toi_uu': 'sklearn MLPClassifier (đối chứng)',
        'lr': 1e-3,
        'Epoch_dung': sk_mlp.n_iter_,
        'Loss_cuoi_train': round(float(sk_mlp.loss_), 4),
        'AP_val': round(ap_sk, 4),
    })
    df_b54 = pd.DataFrame(rows_b54)
    df_b54.to_csv(os.path.join(TAB_DIR, 'b54_b55_mlp_opt_sklearn.csv'), index=False)
    print("\n[B5.4–B5.5] Tối ưu MLP & Đối chứng sklearn trên val:")
    print(df_b54.to_string(index=False))
    return best_mlp


if __name__ == '__main__':
    run_mlp_experiments()
