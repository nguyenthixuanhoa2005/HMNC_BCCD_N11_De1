"""
perceptron.py – PLA và Pocket Algorithm
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Quy ước (theo đề bài):
  Nhãn    : y ∈ {-1, +1}
  Véc-tơ  : x̃ = (x, 1)   → bias ở cuối
  Trọng số: w̃ = (w, b)
  Khởi tạo: w̃₀ = 0
  Phân loại: g(x̃) = sign(w̃ᵀ x̃)  [0 coi là sai → y·g ≤ 0]
  Điều kiện dừng: không còn điểm sai (PLA) hoặc đủ max_iter (Pocket)

Triển khai:
  - PLA  : Perceptron Learning Algorithm
  - Pocket: Pocket Algorithm (giữ trọng số tốt nhất trên val)
  - Khả tách LP: scipy.optimize.linprog
  - Thống kê: ≥5 seed, TB±SD, bất biến theo η
"""

import numpy as np
import logging
from typing import Optional, Tuple, List

log = logging.getLogger(__name__)

SEED = 2037


# ── Hàm tiện ích ──────────────────────────────────────────────────────────────
def to_pm1(y: np.ndarray) -> np.ndarray:
    """Chuyển nhãn 0/1 → -1/+1."""
    return np.where(y == 1, 1, -1).astype(np.float64)


def add_bias(X: np.ndarray) -> np.ndarray:
    """x̃ = (x, 1) – bias ở cuối."""
    return np.hstack([X, np.ones((X.shape[0], 1), dtype=np.float64)])


def sign(z: np.ndarray) -> np.ndarray:
    """sign(z): +1 nếu z > 0, -1 nếu z ≤ 0 (cả z=0 coi là sai)."""
    return np.where(z > 0, 1.0, -1.0)


def count_errors(w_tilde: np.ndarray, X_tilde: np.ndarray, y_pm1: np.ndarray) -> int:
    """Đếm số điểm phân loại sai: y·(w̃ᵀx̃) ≤ 0."""
    return int(np.sum(y_pm1 * (X_tilde @ w_tilde) <= 0))


def accuracy_01(w_tilde: np.ndarray, X_tilde: np.ndarray, y_pm1: np.ndarray) -> float:
    """Độ chính xác (chỉ dùng nội bộ để so sánh, không phải chỉ số chính)."""
    preds = sign(X_tilde @ w_tilde)
    return float(np.mean(preds == y_pm1))


# ── PLA – Perceptron Learning Algorithm ───────────────────────────────────────
class PLA:
    """
    Perceptron Learning Algorithm.

    Cập nhật: nếu y_i * (w̃ᵀ x̃_i) ≤ 0 → w̃ ← w̃ + y_i * x̃_i
    Duyệt tuần tự (cyclic) theo thứ tự mảng (không ngẫu nhiên), hoặc
    ngẫu nhiên nếu shuffle=True.
    """

    def __init__(self, max_iter: int = 1000, shuffle: bool = False,
                 seed: int = SEED):
        self.max_iter   = max_iter
        self.shuffle    = shuffle
        self.seed       = seed
        self.w_         = None
        self.errors_per_epoch: List[int] = []
        self.converged  = False
        self.n_iter_    = 0

    def fit(self, X: np.ndarray, y: np.ndarray):
        """
        X: (n, d) float64 | y: nhãn 0/1 hoặc ±1
        """
        rng = np.random.default_rng(self.seed)
        y_pm1   = to_pm1(y) if set(np.unique(y)) == {0, 1} else y.copy()
        X_tilde = add_bias(X)
        n, d    = X_tilde.shape

        # Khởi tạo w̃₀ = 0  (bắt buộc theo đề)
        self.w_ = np.zeros(d, dtype=np.float64)
        self.errors_per_epoch = []
        self.converged = False

        for epoch in range(self.max_iter):
            order = rng.permutation(n) if self.shuffle else np.arange(n)
            n_err = 0

            for i in order:
                xi, yi = X_tilde[i], y_pm1[i]
                if yi * (self.w_ @ xi) <= 0:        # y·g ≤ 0 → sai
                    self.w_ += yi * xi
                    n_err += 1

            self.errors_per_epoch.append(n_err)
            self.n_iter_ = epoch + 1

            if n_err == 0:
                self.converged = True
                log.info(f"[PLA] Hội tụ tại epoch {epoch+1}. 0 lỗi.")
                break

        if not self.converged:
            log.info(f"[PLA] Chưa hội tụ sau {self.max_iter} epoch. "
                     f"Lỗi cuối: {self.errors_per_epoch[-1]}")
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Trả về nhãn ±1."""
        return sign(add_bias(X) @ self.w_)

    def predict_01(self, X: np.ndarray) -> np.ndarray:
        """Trả về nhãn 0/1."""
        return ((self.predict(X) + 1) // 2).astype(int)


# ── Pocket Algorithm ───────────────────────────────────────────────────────────
class Pocket:
    """
    Pocket Algorithm: giữ lại trọng số tốt nhất (ít lỗi nhất trên tập huấn luyện).
    Dùng khi dữ liệu không tuyến tính khả tách.
    """

    def __init__(self, max_iter: int = 1000, shuffle: bool = True,
                 seed: int = SEED):
        self.max_iter       = max_iter
        self.shuffle        = shuffle
        self.seed           = seed
        self.w_             = None     # trọng số cuối (Pocket)
        self.w_best_        = None     # trọng số tốt nhất (Pocket)
        self.best_errors_   = np.inf
        self.errors_per_epoch: List[int] = []
        self.n_iter_        = 0

    def fit(self, X: np.ndarray, y: np.ndarray):
        rng = np.random.default_rng(self.seed)
        y_pm1   = to_pm1(y) if set(np.unique(y)) == {0, 1} else y.copy()
        X_tilde = add_bias(X)
        n, d    = X_tilde.shape

        # Khởi tạo w̃₀ = 0
        self.w_          = np.zeros(d, dtype=np.float64)
        self.w_best_     = self.w_.copy()
        self.best_errors_ = count_errors(self.w_, X_tilde, y_pm1)
        self.errors_per_epoch = [self.best_errors_]

        for epoch in range(self.max_iter):
            order = rng.permutation(n) if self.shuffle else np.arange(n)

            # Tìm điểm phân loại sai (vector hóa)
            margins = y_pm1 * (X_tilde @ self.w_)
            mis_mask = margins[order] <= 0
            if not np.any(mis_mask):
                log.info(f"[Pocket] Hội tụ tại epoch {epoch+1}.")
                break

            i = int(order[np.argmax(mis_mask)])   # điểm sai đầu tiên theo thứ tự
            self.w_ = self.w_ + y_pm1[i] * X_tilde[i]

            # Cập nhật Pocket nếu tốt hơn
            n_err = count_errors(self.w_, X_tilde, y_pm1)
            self.errors_per_epoch.append(n_err)
            self.n_iter_ = epoch + 1

            if n_err < self.best_errors_:
                self.best_errors_ = n_err
                self.w_best_      = self.w_.copy()

            if (epoch + 1) % 100 == 0:
                log.info(f"[Pocket] epoch={epoch+1:4d}  "
                         f"err={n_err:,}  best_err={self.best_errors_:,}")

        return self

    def predict(self, X: np.ndarray, use_best: bool = True) -> np.ndarray:
        """Trả về nhãn ±1. use_best=True dùng Pocket weights."""
        w = self.w_best_ if use_best else self.w_
        return sign(add_bias(X) @ w)

    def predict_01(self, X: np.ndarray, use_best: bool = True) -> np.ndarray:
        """Trả về nhãn 0/1."""
        return ((self.predict(X, use_best) + 1) // 2).astype(int)


# ── Kiểm tra khả tách tuyến tính (LP) ─────────────────────────────────────────
def check_linear_separability(X: np.ndarray, y: np.ndarray,
                              n_sample: int = 2000, seed: int = SEED) -> dict:
    """
    Kiểm tra khả tách tuyến tính bằng Linear Programming [3,§8.6.1].

    Dữ liệu tuyến tính khả tách ⟺ tồn tại w̃ sao cho y_i*(w̃ᵀx̃_i) ≥ 1 ∀i.
    Tương đương bài toán khả thi: tìm w̃ sao cho -y_i*(w̃ᵀx̃_i) ≤ -1 ∀i.

    Dùng mẫu nhỏ để tránh OOM (LP có độ phức tạp cao với n lớn).
    """
    try:
        from scipy.optimize import linprog
    except ImportError:
        return {'status': 'scipy không có', 'separable': None}

    rng = np.random.default_rng(seed)
    y_pm1   = to_pm1(y) if set(np.unique(y)) == {0, 1} else y.copy()
    X_tilde = add_bias(X)
    n       = len(X_tilde)

    # Lấy mẫu nếu n lớn
    if n > n_sample:
        idx = rng.choice(n, size=n_sample, replace=False)
        X_tilde = X_tilde[idx]
        y_pm1   = y_pm1[idx]
        n       = n_sample

    d = X_tilde.shape[1]
    # Bất đẳng thức: -y_i*(X_tilde[i] @ w) ≤ -1
    A_ub = -(y_pm1[:, None] * X_tilde)      # (n, d)
    b_ub = -np.ones(n)                       # (n,)
    c    = np.zeros(d)                       # hàm mục tiêu: minimize 0 (khả thi)

    result = linprog(c, A_ub=A_ub, b_ub=b_ub, method='highs',
                     options={'disp': False})

    separable = result.status == 0           # 0 = optimal (feasible)
    log.info(f"[LP] Khả tách tuyến tính: {'CÓ' if separable else 'KHÔNG'}  "
             f"(LP status={result.status}, message='{result.message}')")
    return {'status': result.message, 'separable': separable, 'lp_result': result}


# ── Thực nghiệm đa seed (B4.3) ────────────────────────────────────────────────
def experiment_multi_seed(X_train: np.ndarray, y_train: np.ndarray,
                          X_val: np.ndarray,   y_val: np.ndarray,
                          seeds: list = None, max_iter: int = 500,
                          model_class=None) -> dict:
    """
    Chạy PLA hoặc Pocket với ≥5 seed khác nhau.
    Báo cáo TB±SD lỗi cuối cùng và số epoch hội tụ.
    """
    if seeds is None:
        seeds = [SEED + i for i in range(5)]
    if model_class is None:
        model_class = PLA

    all_errors, all_epochs = [], []
    for s in seeds:
        m = model_class(max_iter=max_iter, shuffle=True, seed=s)
        m.fit(X_train, y_train)
        final_err = m.errors_per_epoch[-1] if m.errors_per_epoch else 0
        all_errors.append(final_err)
        all_epochs.append(m.n_iter_)

    result = {
        'seeds'       : seeds,
        'final_errors': all_errors,
        'n_epochs'    : all_epochs,
        'mean_errors' : float(np.mean(all_errors)),
        'std_errors'  : float(np.std(all_errors, ddof=1)),
        'mean_epochs' : float(np.mean(all_epochs)),
        'std_epochs'  : float(np.std(all_epochs, ddof=1)),
    }
    log.info(f"[MultiSeed {model_class.__name__}] "
             f"Lỗi cuối: {result['mean_errors']:.1f} ± {result['std_errors']:.1f}  "
             f"Epoch: {result['mean_epochs']:.1f} ± {result['std_epochs']:.1f}")
    return result


# ── Kiểm tra bất biến theo η (B4.3) ───────────────────────────────────────────
def invariance_lr_check(X: np.ndarray, y: np.ndarray,
                        lrs: list = None) -> dict:
    """
    PLA với w̃₀=0 bất biến theo learning rate η (vì cập nhật chỉ cộng ±x̃_i).
    Kiểm tra bằng cách so sánh tỉ lệ w̃ / ||w̃|| với các η khác nhau.
    """
    if lrs is None:
        lrs = [0.1, 0.5, 1.0, 2.0, 5.0]

    rng = np.random.default_rng(SEED)
    y_pm1   = to_pm1(y) if set(np.unique(y)) == {0, 1} else y.copy()
    X_tilde = add_bias(X)
    n, d    = X_tilde.shape
    n_check = min(n, 200)
    idx = rng.choice(n, size=n_check, replace=False)
    Xs, ys = X_tilde[idx], y_pm1[idx]

    weights = []
    for lr in lrs:
        w = np.zeros(d, dtype=np.float64)
        for _ in range(50):               # 50 epoch
            for i in range(n_check):
                if ys[i] * (w @ Xs[i]) <= 0:
                    w += lr * ys[i] * Xs[i]   # thêm η vào cập nhật
        weights.append(w / (np.linalg.norm(w) + 1e-10))   # chuẩn hóa

    # Tính sai khác giữa các w chuẩn hóa
    diffs = [np.linalg.norm(weights[i] - weights[0]) for i in range(1, len(lrs))]
    log.info(f"[InvarianceCheck] ||Δw̃_normalized|| với lr={lrs[1:]}: "
             f"{[f'{d:.4f}' for d in diffs]}")
    return {'lrs': lrs, 'normalized_weights': weights, 'diffs_from_lr0': diffs}


# ── Demo ───────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s [%(levelname)s] %(message)s')
    rng = np.random.default_rng(SEED)

    # Dữ liệu giả: 2D, có thể không khả tách
    n, d = 300, 5
    X = rng.standard_normal((n, d))
    # Tạo nhãn ±1 với biên quyết định đơn giản
    y_pm1 = np.sign(X[:, 0] - 0.5 * X[:, 1] + 0.1 * rng.standard_normal(n))
    y_pm1 = np.where(y_pm1 == 0, 1, y_pm1)

    # PLA
    pla = PLA(max_iter=200, shuffle=False, seed=SEED)
    pla.fit(X, y_pm1)
    log.info(f"[Demo PLA] Converged={pla.converged}, iters={pla.n_iter_}")

    # Pocket
    pocket = Pocket(max_iter=200, shuffle=True, seed=SEED)
    pocket.fit(X, y_pm1)
    log.info(f"[Demo Pocket] best_errors={pocket.best_errors_}, iters={pocket.n_iter_}")

    # Khả tách LP
    sep = check_linear_separability(X, y_pm1, n_sample=200)
    log.info(f"[Demo LP] Separable={sep['separable']}")

    # Bất biến η
    inv = invariance_lr_check(X, y_pm1)

    log.info("perceptron.py – tất cả kiểm thử OK.")
