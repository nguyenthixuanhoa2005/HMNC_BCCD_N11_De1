"""
optim_linear.py – Gradient Descent cho Logistic Regression
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Triển khai từ đầu bằng NumPy:
  - Sigmoid, BCE có trọng số lớp + L2
  - Batch GD, SGD, Mini-batch GD
  - Momentum (vanilla)
  - Gradient check (sai phân trung tâm, float64, sai số ≤1e-6)
  - So sánh với sklearn LogisticRegression (B3.4)

Quy ước:
  x̃ = (x, 1)  → véc-tơ đặc trưng có bias (theo đề bài)
  w̃ = (w, b)  → véc-tơ trọng số tương ứng
"""

import numpy as np
import logging

log = logging.getLogger(__name__)

SEED = 2037


# ── Hàm cơ sở ─────────────────────────────────────────────────────────────────
def sigmoid(z: np.ndarray) -> np.ndarray:
    """σ(z) = 1 / (1 + e^{-z}), ổn định số học."""
    # Clipping để tránh overflow
    z = np.clip(z, -500, 500)
    return 1.0 / (1.0 + np.exp(-z))


def add_bias(X: np.ndarray) -> np.ndarray:
    """Thêm cột 1 vào cuối: x̃ = (x, 1)."""
    return np.hstack([X, np.ones((X.shape[0], 1), dtype=np.float64)])


def bce_weighted_loss(w: np.ndarray, X_tilde: np.ndarray, y: np.ndarray,
                      lam: float, class_weight: dict) -> float:
    """
    BCE có trọng số lớp + L2 (không phạt bias).

    L = -1/N * Σ_i [ wc_i * (y_i log ŷ_i + (1-y_i) log(1-ŷ_i)) ]
        + λ/2 * ||w_{1:d}||²

    class_weight: {0: w0, 1: w1}
    w : shape (d+1,)  – w[:-1] là trọng số, w[-1] là bias
    """
    n = len(y)
    yhat = sigmoid(X_tilde @ w)
    yhat = np.clip(yhat, 1e-15, 1 - 1e-15)

    sample_w = np.where(y == 1, class_weight[1], class_weight[0])
    bce = -np.mean(sample_w * (y * np.log(yhat) + (1 - y) * np.log(1 - yhat)))

    # L2 chỉ phạt w[:-1] (không phạt bias)
    l2 = (lam / 2.0) * np.dot(w[:-1], w[:-1])
    return float(bce + l2)


def bce_weighted_grad(w: np.ndarray, X_tilde: np.ndarray, y: np.ndarray,
                      lam: float, class_weight: dict) -> np.ndarray:
    """
    Gradient của BCE có trọng số lớp + L2.

    ∂L/∂w̃_j = 1/N * Σ_i [ wc_i * (ŷ_i - y_i) * x̃_{ij} ]  + λ * w_j  (j < d)
    ∂L/∂b    = 1/N * Σ_i [ wc_i * (ŷ_i - y_i) ]              (bias)
    """
    n = len(y)
    yhat = sigmoid(X_tilde @ w)
    yhat = np.clip(yhat, 1e-15, 1 - 1e-15)
    sample_w = np.where(y == 1, class_weight[1], class_weight[0])

    residual = sample_w * (yhat - y)                     # (n,)
    grad = (X_tilde.T @ residual) / n                    # (d+1,)

    # L2 chỉ cho trọng số (không bias)
    reg = lam * w.copy()
    reg[-1] = 0.0                                         # bias không bị phạt
    return grad + reg


# ── Gradient Check ─────────────────────────────────────────────────────────────
def gradient_check(w: np.ndarray, X_tilde: np.ndarray, y: np.ndarray,
                   lam: float, class_weight: dict,
                   eps: float = 1e-5, n_check: int = 20) -> dict:
    """
    Sai phân trung tâm, float64.
    grad_num[j] = (L(w + eps*e_j) - L(w - eps*e_j)) / (2*eps)
    Sai số tương đối: ||grad_ana - grad_num|| / (||grad_ana|| + ||grad_num|| + 1e-10)

    Yêu cầu đề: sai số ≤ 1e-6
    """
    rng = np.random.default_rng(SEED)
    idx = rng.choice(len(w), size=min(n_check, len(w)), replace=False)

    grad_ana = bce_weighted_grad(w, X_tilde, y, lam, class_weight)
    grad_num = np.zeros_like(w)

    for j in idx:
        w_plus  = w.copy(); w_plus[j]  += eps
        w_minus = w.copy(); w_minus[j] -= eps
        grad_num[j] = (
            bce_weighted_loss(w_plus,  X_tilde, y, lam, class_weight) -
            bce_weighted_loss(w_minus, X_tilde, y, lam, class_weight)
        ) / (2 * eps)

    # Chỉ so sánh các chỉ số đã kiểm tra
    diff = grad_ana[idx] - grad_num[idx]
    rel_err = np.linalg.norm(diff) / (
        np.linalg.norm(grad_ana[idx]) + np.linalg.norm(grad_num[idx]) + 1e-10
    )

    result = {
        'relative_error': rel_err,
        'pass': rel_err <= 1e-6,
        'max_abs_diff': np.abs(diff).max(),
    }
    log.info(f"Gradient check: rel_err={rel_err:.2e}  "
             f"{'✓ PASS (≤1e-6)' if result['pass'] else '✗ FAIL'}")
    return result


# ── Batch Gradient Descent ────────────────────────────────────────────────────
class BatchGD:
    """Batch Gradient Descent cho Logistic Regression."""

    def __init__(self, lr: float = 1e-3, lam: float = 1e-4,
                 max_iter: int = 1000, tol: float = 1e-6,
                 class_weight: dict = None, seed: int = SEED):
        self.lr           = lr
        self.lam          = lam
        self.max_iter     = max_iter
        self.tol          = tol
        self.class_weight = class_weight or {0: 1.0, 1: 1.0}
        self.seed         = seed
        self.w_           = None
        self.loss_history = []

    def fit(self, X: np.ndarray, y: np.ndarray):
        rng = np.random.default_rng(self.seed)
        X_tilde = add_bias(X)
        d = X_tilde.shape[1]

        # Khởi tạo trọng số ~ N(0, 0.01)
        self.w_ = rng.normal(0, 0.01, size=d).astype(np.float64)
        self.loss_history = []

        for it in range(self.max_iter):
            loss = bce_weighted_loss(self.w_, X_tilde, y, self.lam, self.class_weight)
            grad = bce_weighted_grad(self.w_, X_tilde, y, self.lam, self.class_weight)
            self.loss_history.append(loss)

            w_new = self.w_ - self.lr * grad
            if np.linalg.norm(w_new - self.w_) < self.tol:
                self.w_ = w_new
                log.info(f"[BatchGD] Hội tụ tại bước {it+1}, loss={loss:.6f}")
                break
            self.w_ = w_new

            if (it + 1) % 100 == 0:
                log.info(f"[BatchGD] iter={it+1:5d}  loss={loss:.6f}")

        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return sigmoid(add_bias(X) @ self.w_)

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        return (self.predict_proba(X) >= threshold).astype(int)


# ── Stochastic Gradient Descent ───────────────────────────────────────────────
class SGD:
    """Stochastic Gradient Descent (batch_size=1) cho Logistic Regression."""

    def __init__(self, lr: float = 1e-3, lam: float = 1e-4,
                 max_epochs: int = 50, tol: float = 1e-6,
                 class_weight: dict = None, seed: int = SEED):
        self.lr           = lr
        self.lam          = lam
        self.max_epochs   = max_epochs
        self.tol          = tol
        self.class_weight = class_weight or {0: 1.0, 1: 1.0}
        self.seed         = seed
        self.w_           = None
        self.loss_history = []   # loss mỗi epoch

    def fit(self, X: np.ndarray, y: np.ndarray):
        rng = np.random.default_rng(self.seed)
        X_tilde = add_bias(X)
        n, d    = X_tilde.shape
        self.w_ = rng.normal(0, 0.01, size=d).astype(np.float64)
        self.loss_history = []

        for epoch in range(self.max_epochs):
            order = rng.permutation(n)      # xáo trộn mini-batch SEED-based
            for i in order:
                xi = X_tilde[i:i+1]        # (1, d)
                yi = y[i:i+1]
                grad = bce_weighted_grad(self.w_, xi, yi, self.lam, self.class_weight)
                self.w_ -= self.lr * grad

            loss = bce_weighted_loss(self.w_, X_tilde, y, self.lam, self.class_weight)
            self.loss_history.append(loss)

            if epoch > 0 and abs(self.loss_history[-2] - loss) < self.tol:
                log.info(f"[SGD] Hội tụ tại epoch {epoch+1}, loss={loss:.6f}")
                break
            if (epoch + 1) % 10 == 0:
                log.info(f"[SGD] epoch={epoch+1:3d}  loss={loss:.6f}")

        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return sigmoid(add_bias(X) @ self.w_)

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        return (self.predict_proba(X) >= threshold).astype(int)


# ── Mini-batch Gradient Descent ───────────────────────────────────────────────
class MiniBatchGD:
    """Mini-batch Gradient Descent cho Logistic Regression."""

    def __init__(self, lr: float = 1e-3, lam: float = 1e-4,
                 batch_size: int = 256, max_epochs: int = 50,
                 tol: float = 1e-6, class_weight: dict = None, seed: int = SEED):
        self.lr           = lr
        self.lam          = lam
        self.batch_size   = batch_size
        self.max_epochs   = max_epochs
        self.tol          = tol
        self.class_weight = class_weight or {0: 1.0, 1: 1.0}
        self.seed         = seed
        self.w_           = None
        self.loss_history = []
        self.update_count = 0        # tổng số cập nhật gradient

    def fit(self, X: np.ndarray, y: np.ndarray):
        rng = np.random.default_rng(self.seed)
        X_tilde = add_bias(X)
        n, d    = X_tilde.shape
        self.w_ = rng.normal(0, 0.01, size=d).astype(np.float64)
        self.loss_history = []
        self.update_count = 0

        for epoch in range(self.max_epochs):
            order = rng.permutation(n)
            X_sh  = X_tilde[order]
            y_sh  = y[order]

            for start in range(0, n, self.batch_size):
                xb = X_sh[start : start + self.batch_size]
                yb = y_sh[start : start + self.batch_size]
                grad = bce_weighted_grad(self.w_, xb, yb, self.lam, self.class_weight)
                self.w_ -= self.lr * grad
                self.update_count += 1

            loss = bce_weighted_loss(self.w_, X_tilde, y, self.lam, self.class_weight)
            self.loss_history.append(loss)

            if epoch > 0 and abs(self.loss_history[-2] - loss) < self.tol:
                log.info(f"[MiniBatch] Hội tụ tại epoch {epoch+1}, loss={loss:.6f}")
                break
            if (epoch + 1) % 10 == 0:
                log.info(f"[MiniBatch] epoch={epoch+1:3d}  loss={loss:.6f}  "
                         f"updates={self.update_count:,}")

        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return sigmoid(add_bias(X) @ self.w_)

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        return (self.predict_proba(X) >= threshold).astype(int)


# ── Momentum (Vanilla) ────────────────────────────────────────────────────────
class MomentumGD:
    """
    Gradient Descent với Momentum (mini-batch).

    Cập nhật:
        v ← γ*v + η*∇L(w)      (theo slide Ch.1)
        w ← w − v

    Ghi chú: sklearn/PyTorch dùng dạng khác; giải thích trong báo cáo.
    """

    def __init__(self, lr: float = 1e-3, gamma: float = 0.9,
                 lam: float = 1e-4, batch_size: int = 256,
                 max_epochs: int = 50, tol: float = 1e-6,
                 class_weight: dict = None, seed: int = SEED):
        self.lr           = lr
        self.gamma        = gamma
        self.lam          = lam
        self.batch_size   = batch_size
        self.max_epochs   = max_epochs
        self.tol          = tol
        self.class_weight = class_weight or {0: 1.0, 1: 1.0}
        self.seed         = seed
        self.w_           = None
        self.loss_history = []
        self.update_count = 0

    def fit(self, X: np.ndarray, y: np.ndarray):
        rng = np.random.default_rng(self.seed)
        X_tilde = add_bias(X)
        n, d    = X_tilde.shape
        self.w_ = rng.normal(0, 0.01, size=d).astype(np.float64)
        v       = np.zeros(d, dtype=np.float64)         # vận tốc momentum
        self.loss_history = []
        self.update_count = 0

        for epoch in range(self.max_epochs):
            order = rng.permutation(n)
            X_sh  = X_tilde[order]
            y_sh  = y[order]

            for start in range(0, n, self.batch_size):
                xb = X_sh[start : start + self.batch_size]
                yb = y_sh[start : start + self.batch_size]
                grad = bce_weighted_grad(self.w_, xb, yb, self.lam, self.class_weight)
                v    = self.gamma * v + self.lr * grad   # cập nhật vận tốc
                self.w_ -= v                              # cập nhật trọng số
                self.update_count += 1

            loss = bce_weighted_loss(self.w_, X_tilde, y, self.lam, self.class_weight)
            self.loss_history.append(loss)

            if epoch > 0 and abs(self.loss_history[-2] - loss) < self.tol:
                log.info(f"[Momentum] Hội tụ tại epoch {epoch+1}, loss={loss:.6f}")
                break
            if (epoch + 1) % 10 == 0:
                log.info(f"[Momentum] epoch={epoch+1:3d}  loss={loss:.6f}  "
                         f"updates={self.update_count:,}")

        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return sigmoid(add_bias(X) @ self.w_)

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        return (self.predict_proba(X) >= threshold).astype(int)


# ── Chỉ số đánh giá ───────────────────────────────────────────────────────────
def average_precision(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Average Precision (AP) = diện tích dưới đường cong Precision-Recall."""
    # Sắp xếp theo điểm giảm dần
    order = np.argsort(-y_score)
    y_sorted = y_true[order]
    tp_cum = np.cumsum(y_sorted)
    fp_cum = np.cumsum(1 - y_sorted)

    precision = tp_cum / (tp_cum + fp_cum + 1e-15)
    recall    = tp_cum / (y_true.sum() + 1e-15)

    # Thêm điểm (0, 1)
    recall    = np.concatenate([[0], recall])
    precision = np.concatenate([[1], precision])

    _trapz = getattr(np, 'trapezoid', None) or getattr(np, 'trapz')
    ap = _trapz(precision, recall)
    return float(ap)


# ── Demo / kiểm thử nhanh ─────────────────────────────────────────────────────
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s [%(levelname)s] %(message)s')
    rng = np.random.default_rng(SEED)

    # Dữ liệu giả để kiểm thử
    n, d = 500, 10
    X_demo = rng.standard_normal((n, d))
    w_true = rng.standard_normal(d + 1)
    y_demo = (sigmoid(add_bias(X_demo) @ w_true) > 0.5).astype(float)

    cw = {0: 1.0, 1: float(np.sum(y_demo == 0)) / float(np.sum(y_demo == 1) + 1)}
    lam = 1e-4

    # Gradient check
    w0 = rng.normal(0, 0.01, d + 1).astype(np.float64)
    result = gradient_check(w0, add_bias(X_demo), y_demo, lam, cw)
    assert result['pass'], f"Gradient check FAIL: {result['relative_error']:.2e}"

    # Kiểm thử Batch GD
    model = BatchGD(lr=0.1, lam=lam, max_iter=200, class_weight=cw, seed=SEED)
    model.fit(X_demo, y_demo)
    ap = average_precision(y_demo, model.predict_proba(X_demo))
    log.info(f"[Demo] BatchGD AP (train) = {ap:.4f}")

    log.info("optim_linear.py – tất cả kiểm thử OK.")
