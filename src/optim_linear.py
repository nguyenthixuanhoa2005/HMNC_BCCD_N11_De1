"""
optim_linear.py – Gradient Descent cho Logistic Regression
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Triển khai từ đầu bằng NumPy:
  - Sigmoid ổn định số học, BCE có trọng số lớp + L2 (không phạt bias)
  - Batch GD, SGD, Mini-batch GD
  - Momentum (Polyak), Nesterov Accelerated Gradient (NAG), Adam
  - Gradient check (sai phân trung tâm, float64, sai số ≤ 1e-6)

Quy ước:
  x̃ = (x, 1)  → véc-tơ đặc trưng có bias ở cuối (theo đề bài)
  w̃ = (w, b)  → véc-tơ trọng số tương ứng
"""

import logging
import os
import numpy as np

log = logging.getLogger(__name__)
SEED = int(os.environ.get('SEED', 2037))


def balanced_class_weights(y: np.ndarray) -> dict:
    """Trọng số cân bằng kiểu sklearn: w_c = N / (2 * n_c), bảo đảm Σ w_{y_i} = N."""
    n = len(y)
    n0 = max(int(np.sum(y == 0)), 1)
    n1 = max(int(np.sum(y == 1)), 1)
    return {0: n / (2.0 * n0), 1: n / (2.0 * n1)}


def sigmoid(z: np.ndarray) -> np.ndarray:
    """σ(z) = 1 / (1 + e^{-z}), tính ổn định số học không overflow."""
    z = np.asarray(z, dtype=np.float64)
    zc = np.clip(z, -500.0, 500.0)
    return np.where(
        zc >= 0.0,
        1.0 / (1.0 + np.exp(-zc)),
        np.exp(zc) / (1.0 + np.exp(zc)),
    )


def add_bias(X: np.ndarray) -> np.ndarray:
    """Thêm cột 1 vào cuối: x̃ = (x, 1)."""
    return np.hstack([X, np.ones((X.shape[0], 1), dtype=np.float64)])


def bce_weighted_loss(w: np.ndarray, X_tilde: np.ndarray, y: np.ndarray,
                      lam: float, class_weight: dict) -> float:
    """
    BCE có trọng số lớp + L2 (không phạt bias).

    J(w̃) = -(1/N) * Σ_i [ wc_i * (y_i ln ŷ_i + (1-y_i) ln(1-ŷ_i)) ] + (λ/2) * ||w||^2
    w : shape (d+1,) – w[:-1] là trọng số w, w[-1] là bias b.
    """
    z = np.clip(X_tilde @ w, -500.0, 500.0)
    # log(1 + exp(z)) - y * z ổn định số học chính xác hơn clipping yhat
    softplus = np.where(z > 0.0, z + np.log1p(np.exp(-z)), np.log1p(np.exp(z)))
    bce_i = softplus - y * z
    sample_w = np.where(y == 1, class_weight[1], class_weight[0])
    bce = float(np.mean(sample_w * bce_i))
    l2 = 0.5 * lam * float(np.dot(w[:-1], w[:-1]))
    return bce + l2


def bce_weighted_grad(w: np.ndarray, X_tilde: np.ndarray, y: np.ndarray,
                      lam: float, class_weight: dict) -> np.ndarray:
    """
    Gradient của BCE có trọng số lớp + L2 (không phạt bias):
      ∇_{w̃} J(w̃) = (1/N) * X̃^T [ wc ⊙ (ŷ - y) ] + λ * (w, 0)^T
    """
    n = len(y)
    yhat = sigmoid(X_tilde @ w)
    sample_w = np.where(y == 1, class_weight[1], class_weight[0])
    residual = sample_w * (yhat - y)
    grad = (X_tilde.T @ residual) / n
    reg = lam * w.copy()
    reg[-1] = 0.0
    return grad + reg


def gradient_check(w: np.ndarray, X_tilde: np.ndarray, y: np.ndarray,
                   lam: float, class_weight: dict,
                   eps: float = 1e-5, n_check: int = None) -> dict:
    """
    Kiểm tra gradient bằng sai phân trung tâm (float64) trên toàn bộ hoặc n_check tham số.
    Yêu cầu đề (B3.4): sai số tương đối ≤ 1e-6.
    """
    if n_check is None or n_check >= len(w):
        idx = np.arange(len(w))
    else:
        rng = np.random.default_rng(SEED)
        idx = rng.choice(len(w), size=n_check, replace=False)

    grad_ana = bce_weighted_grad(w, X_tilde, y, lam, class_weight)
    grad_num = np.zeros_like(w, dtype=np.float64)

    for j in idx:
        w_plus = w.copy()
        w_plus[j] += eps
        w_minus = w.copy()
        w_minus[j] -= eps
        grad_num[j] = (
            bce_weighted_loss(w_plus, X_tilde, y, lam, class_weight) -
            bce_weighted_loss(w_minus, X_tilde, y, lam, class_weight)
        ) / (2.0 * eps)

    diff = grad_ana[idx] - grad_num[idx]
    rel_err = float(
        np.linalg.norm(diff) /
        (np.linalg.norm(grad_ana[idx]) + np.linalg.norm(grad_num[idx]) + 1e-12)
    )
    result = {
        'relative_error': rel_err,
        'pass': rel_err <= 1e-6,
        'max_abs_diff': float(np.abs(diff).max()),
        'n_checked': len(idx),
    }
    log.info(f"Gradient check ({len(idx)} tham số): rel_err={rel_err:.2e} "
             f"{'✓ PASS (≤1e-6)' if result['pass'] else '✗ FAIL'}")
    return result


class _LinearLogisticBase:
    """Lớp cơ sở cho các bộ tối ưu Logistic Regression tự cài bằng NumPy."""

    def __init__(self, lr: float = 1e-2, lam: float = 1e-4,
                 class_weight: dict = None, seed: int = SEED):
        self.lr = lr
        self.lam = lam
        self.class_weight = class_weight
        self.seed = seed
        self.w_ = None
        self.loss_history = []
        self.update_count = 0

    def _resolve_cw(self, y: np.ndarray) -> dict:
        return self.class_weight if self.class_weight is not None else balanced_class_weights(y)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return sigmoid(add_bias(X) @ self.w_)

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        return (self.predict_proba(X) >= threshold).astype(int)


class BatchGD(_LinearLogisticBase):
    """Batch Gradient Descent cho Logistic Regression."""

    def __init__(self, lr: float = 1e-1, lam: float = 1e-4,
                 max_iter: int = 500, tol: float = 1e-7,
                 class_weight: dict = None, seed: int = SEED):
        super().__init__(lr, lam, class_weight, seed)
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X: np.ndarray, y: np.ndarray, w_init: np.ndarray = None):
        rng = np.random.default_rng(self.seed)
        X_tilde = add_bias(X)
        cw = self._resolve_cw(y)
        d = X_tilde.shape[1]
        self.w_ = w_init.copy() if w_init is not None else rng.normal(0.0, 0.01, size=d).astype(np.float64)
        self.loss_history = []
        self.update_count = 0

        for _ in range(self.max_iter):
            loss = bce_weighted_loss(self.w_, X_tilde, y, self.lam, cw)
            self.loss_history.append(loss)
            grad = bce_weighted_grad(self.w_, X_tilde, y, self.lam, cw)
            if not np.isfinite(loss) or not np.all(np.isfinite(grad)):
                break
            w_new = self.w_ - self.lr * grad
            self.update_count += 1
            if np.linalg.norm(w_new - self.w_) < self.tol:
                self.w_ = w_new
                break
            self.w_ = w_new
        return self


class SGD(_LinearLogisticBase):
    """Stochastic Gradient Descent (batch_size = 1) cho Logistic Regression."""

    def __init__(self, lr: float = 1e-3, lam: float = 1e-4,
                 max_epochs: int = 5, tol: float = 1e-6,
                 class_weight: dict = None, seed: int = SEED, log_every: int = 10000):
        super().__init__(lr, lam, class_weight, seed)
        self.max_epochs = max_epochs
        self.tol = tol
        self.log_every = log_every
        self.step_loss_history = []

    def fit(self, X: np.ndarray, y: np.ndarray, w_init: np.ndarray = None):
        rng = np.random.default_rng(self.seed)
        X_tilde = add_bias(X)
        cw = self._resolve_cw(y)
        n, d = X_tilde.shape
        self.w_ = w_init.copy() if w_init is not None else rng.normal(0.0, 0.01, size=d).astype(np.float64)
        self.loss_history = []
        self.step_loss_history = []
        self.update_count = 0

        for epoch in range(self.max_epochs):
            order = rng.permutation(n)
            for idx_step, i in enumerate(order):
                xi = X_tilde[i:i + 1]
                yi = y[i:i + 1]
                grad = bce_weighted_grad(self.w_, xi, yi, self.lam, cw)
                self.w_ -= self.lr * grad
                self.update_count += 1
                if self.log_every and (self.update_count % self.log_every == 0):
                    self.step_loss_history.append((
                        self.update_count,
                        bce_weighted_loss(self.w_, X_tilde, y, self.lam, cw)
                    ))
            loss = bce_weighted_loss(self.w_, X_tilde, y, self.lam, cw)
            self.loss_history.append(loss)
            if epoch > 0 and abs(self.loss_history[-2] - loss) < self.tol:
                break
        return self


class MiniBatchGD(_LinearLogisticBase):
    """Mini-batch Gradient Descent cho Logistic Regression."""

    def __init__(self, lr: float = 1e-2, lam: float = 1e-4,
                 batch_size: int = 2048, max_epochs: int = 20, tol: float = 1e-6,
                 class_weight: dict = None, seed: int = SEED):
        super().__init__(lr, lam, class_weight, seed)
        self.batch_size = batch_size
        self.max_epochs = max_epochs
        self.tol = tol

    def fit(self, X: np.ndarray, y: np.ndarray, w_init: np.ndarray = None):
        rng = np.random.default_rng(self.seed)
        X_tilde = add_bias(X)
        cw = self._resolve_cw(y)
        n, d = X_tilde.shape
        self.w_ = w_init.copy() if w_init is not None else rng.normal(0.0, 0.01, size=d).astype(np.float64)
        self.loss_history = []
        self.update_count = 0

        for epoch in range(self.max_epochs):
            order = rng.permutation(n)
            X_sh, y_sh = X_tilde[order], y[order]
            for start in range(0, n, self.batch_size):
                xb = X_sh[start:start + self.batch_size]
                yb = y_sh[start:start + self.batch_size]
                grad = bce_weighted_grad(self.w_, xb, yb, self.lam, cw)
                self.w_ -= self.lr * grad
                self.update_count += 1
            loss = bce_weighted_loss(self.w_, X_tilde, y, self.lam, cw)
            self.loss_history.append(loss)
            if epoch > 0 and abs(self.loss_history[-2] - loss) < self.tol:
                break
        return self


class MomentumGD(_LinearLogisticBase):
    """
    Gradient Descent với Momentum (Polyak, 1964) theo Slide Chương 1:
      v ← γ * v + η * ∇J(w̃)
      w̃ ← w̃ - v
    """

    def __init__(self, lr: float = 1e-2, gamma: float = 0.9, lam: float = 1e-4,
                 batch_size: int = None, max_iter: int = 500, tol: float = 1e-7,
                 class_weight: dict = None, seed: int = SEED):
        super().__init__(lr, lam, class_weight, seed)
        self.gamma = gamma
        self.batch_size = batch_size
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X: np.ndarray, y: np.ndarray, w_init: np.ndarray = None):
        rng = np.random.default_rng(self.seed)
        X_tilde = add_bias(X)
        cw = self._resolve_cw(y)
        n, d = X_tilde.shape
        self.w_ = w_init.copy() if w_init is not None else rng.normal(0.0, 0.01, size=d).astype(np.float64)
        v = np.zeros(d, dtype=np.float64)
        self.loss_history = []
        self.update_count = 0

        if self.batch_size is None or self.batch_size >= n:
            for _ in range(self.max_iter):
                self.loss_history.append(bce_weighted_loss(self.w_, X_tilde, y, self.lam, cw))
                grad = bce_weighted_grad(self.w_, X_tilde, y, self.lam, cw)
                v = self.gamma * v + self.lr * grad
                self.w_ -= v
                self.update_count += 1
                if np.linalg.norm(v) < self.tol:
                    break
        else:
            for _ in range(self.max_iter):
                order = rng.permutation(n)
                X_sh, y_sh = X_tilde[order], y[order]
                for start in range(0, n, self.batch_size):
                    xb = X_sh[start:start + self.batch_size]
                    yb = y_sh[start:start + self.batch_size]
                    grad = bce_weighted_grad(self.w_, xb, yb, self.lam, cw)
                    v = self.gamma * v + self.lr * grad
                    self.w_ -= v
                    self.update_count += 1
                self.loss_history.append(bce_weighted_loss(self.w_, X_tilde, y, self.lam, cw))
        return self


class NesterovGD(_LinearLogisticBase):
    """
    Nesterov Accelerated Gradient (NAG, 1983) theo Slide Chương 1:
      v ← γ * v + η * ∇J(w̃ - γ * v)
      w̃ ← w̃ - v
    """

    def __init__(self, lr: float = 5e-2, gamma: float = 0.9, lam: float = 1e-4,
                 max_iter: int = 500, tol: float = 1e-7,
                 class_weight: dict = None, seed: int = SEED):
        super().__init__(lr, lam, class_weight, seed)
        self.gamma = gamma
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X: np.ndarray, y: np.ndarray, w_init: np.ndarray = None):
        rng = np.random.default_rng(self.seed)
        X_tilde = add_bias(X)
        cw = self._resolve_cw(y)
        d = X_tilde.shape[1]
        self.w_ = w_init.copy() if w_init is not None else rng.normal(0.0, 0.01, size=d).astype(np.float64)
        v = np.zeros(d, dtype=np.float64)
        self.loss_history = []
        self.update_count = 0

        for _ in range(self.max_iter):
            self.loss_history.append(bce_weighted_loss(self.w_, X_tilde, y, self.lam, cw))
            w_look = self.w_ - self.gamma * v
            grad = bce_weighted_grad(w_look, X_tilde, y, self.lam, cw)
            v = self.gamma * v + self.lr * grad
            self.w_ -= v
            self.update_count += 1
            if np.linalg.norm(v) < self.tol:
                break
        return self


class AdamGD(_LinearLogisticBase):
    """
    Adam (Kingma & Ba, 2014) theo Slide Chương 1:
      m_t = β1*m_{t-1} + (1-β1)*g_t
      v_t = β2*v_{t-1} + (1-β2)*g_t^2
      m̂_t = m_t / (1 - β1^t),  v̂_t = v_t / (1 - β2^t)
      w̃   ← w̃ - η * m̂_t / (sqrt(v̂_t) + ε)
    """

    def __init__(self, lr: float = 5e-2, beta1: float = 0.9, beta2: float = 0.999,
                 eps: float = 1e-8, lam: float = 1e-4, batch_size: int = None,
                 max_iter: int = 500, tol: float = 1e-7,
                 class_weight: dict = None, seed: int = SEED):
        super().__init__(lr, lam, class_weight, seed)
        self.beta1 = beta1
        self.beta2 = beta2
        self.eps = eps
        self.batch_size = batch_size
        self.max_iter = max_iter
        self.tol = tol

    def fit(self, X: np.ndarray, y: np.ndarray, w_init: np.ndarray = None):
        rng = np.random.default_rng(self.seed)
        X_tilde = add_bias(X)
        cw = self._resolve_cw(y)
        n, d = X_tilde.shape
        self.w_ = w_init.copy() if w_init is not None else rng.normal(0.0, 0.01, size=d).astype(np.float64)
        m = np.zeros(d, dtype=np.float64)
        v = np.zeros(d, dtype=np.float64)
        self.loss_history = []
        self.update_count = 0

        if self.batch_size is None or self.batch_size >= n:
            for t in range(1, self.max_iter + 1):
                self.loss_history.append(bce_weighted_loss(self.w_, X_tilde, y, self.lam, cw))
                g = bce_weighted_grad(self.w_, X_tilde, y, self.lam, cw)
                m = self.beta1 * m + (1.0 - self.beta1) * g
                v = self.beta2 * v + (1.0 - self.beta2) * (g ** 2)
                mh = m / (1.0 - self.beta1 ** t)
                vh = v / (1.0 - self.beta2 ** t)
                step = self.lr * mh / (np.sqrt(vh) + self.eps)
                self.w_ -= step
                self.update_count += 1
                if np.linalg.norm(g) < self.tol:
                    break
        else:
            t = 0
            for _ in range(self.max_iter):
                order = rng.permutation(n)
                X_sh, y_sh = X_tilde[order], y[order]
                for start in range(0, n, self.batch_size):
                    t += 1
                    xb = X_sh[start:start + self.batch_size]
                    yb = y_sh[start:start + self.batch_size]
                    g = bce_weighted_grad(self.w_, xb, yb, self.lam, cw)
                    m = self.beta1 * m + (1.0 - self.beta1) * g
                    v = self.beta2 * v + (1.0 - self.beta2) * (g ** 2)
                    mh = m / (1.0 - self.beta1 ** t)
                    vh = v / (1.0 - self.beta2 ** t)
                    self.w_ -= self.lr * mh / (np.sqrt(vh) + self.eps)
                    self.update_count += 1
                self.loss_history.append(bce_weighted_loss(self.w_, X_tilde, y, self.lam, cw))
        return self


def bootstrap_ap_stats(y_true: np.ndarray, y_score: np.ndarray,
                       n_boot: int = 1000, seed: int = SEED) -> tuple:
    """Bootstrap AP nhanh chính xác O(n) dùng bincount (khớp sklearn đến 1e-15)."""
    from sklearn.metrics import average_precision_score
    y_arr = np.asarray(y_true, dtype=int)
    s_arr = np.asarray(y_score, dtype=np.float64)
    n = len(y_arr)
    if np.ptp(s_arr) == 0.0:
        ap0 = float(y_arr.mean())
        return ap0, 0.0, ap0, ap0

    rng = np.random.default_rng(seed)
    aps = np.empty(n_boot, dtype=np.float64)
    # Đường nhanh chính xác khi mọi điểm dự báo phân biệt (không trùng điểm số)
    order = np.argsort(-s_arr, kind='mergesort')
    s_sorted = s_arr[order]
    no_ties = bool(np.all(np.diff(s_sorted) < 0.0))

    if no_ties:
        y_sorted = y_arr[order]
        cnt_ok = 0
        for b in range(n_boot):
            idx = rng.integers(0, n, size=n)
            c = np.bincount(idx, minlength=n)[order]
            c_pos = c * y_sorted
            tot_p = int(c_pos.sum())
            if tot_p == 0:
                continue
            cum_t = np.cumsum(c)
            cum_p = np.cumsum(c_pos)
            m = c_pos > 0
            aps[cnt_ok] = float(np.sum((c_pos[m] / tot_p) * (cum_p[m] / cum_t[m])))
            cnt_ok += 1
        aps = aps[:cnt_ok]
    else:
        cnt_ok = 0
        for _ in range(n_boot):
            idx = rng.integers(0, n, size=n)
            if y_arr[idx].sum() == 0:
                continue
            aps[cnt_ok] = average_precision_score(y_arr[idx], s_arr[idx])
            cnt_ok += 1
        aps = aps[:cnt_ok]

    lo, hi = np.percentile(aps, [2.5, 97.5])
    return float(np.mean(aps)), float(np.std(aps, ddof=1)), float(lo), float(hi)


def average_precision(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Average Precision (AP) = diện tích dưới đường cong Precision-Recall."""
    order = np.argsort(-y_score)
    y_sorted = y_true[order]
    tp_cum = np.cumsum(y_sorted)
    fp_cum = np.cumsum(1 - y_sorted)
    precision = tp_cum / (tp_cum + fp_cum + 1e-15)
    recall = tp_cum / (y_true.sum() + 1e-15)
    recall = np.concatenate([[0], recall])
    precision = np.concatenate([[1], precision])
    _trapz = getattr(np, 'trapezoid', None) or getattr(np, 'trapz')
    return float(_trapz(precision, recall))


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
    rng = np.random.default_rng(SEED)
    n, d = 500, 10
    X_demo = rng.standard_normal((n, d))
    w_true = rng.standard_normal(d + 1)
    y_demo = (sigmoid(add_bias(X_demo) @ w_true) > 0.5).astype(float)
    cw = balanced_class_weights(y_demo)
    w0 = rng.normal(0, 0.01, d + 1).astype(np.float64)
    res = gradient_check(w0, add_bias(X_demo), y_demo, 1e-4, cw)
    assert res['pass']
    model = NesterovGD(lr=0.1, lam=1e-4, max_iter=200, class_weight=cw, seed=SEED).fit(X_demo, y_demo)
    log.info(f"[Demo] NesterovGD AP (train) = {average_precision(y_demo, model.predict_proba(X_demo)):.4f}")
