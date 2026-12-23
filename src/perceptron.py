"""
perceptron.py – PLA, Pocket Algorithm và Kiểm tra khả tách tuyến tính (Khối B4)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Quy ước (theo đề bài B4.1):
  Nhãn      : y ∈ {-1, +1}  (+1 = gian lận, -1 = hợp lệ)
  Véc-tơ    : x̃ = (x, 1)    (bias ở cuối)
  Trọng số  : w̃ = (w, b)
  Khởi tạo  : w̃_0 = 0
  Sai       : y * (w̃^T x̃) ≤ 0  (kể cả g = 0)
  Điều kiện dừng: hết lỗi trên tập huấn luyện (PLA) hoặc đủ số epoch/cập nhật tối đa
"""

import logging
import os
from typing import List
import numpy as np

log = logging.getLogger(__name__)
SEED = int(os.environ.get('SEED', 2037))


def to_pm1(y: np.ndarray) -> np.ndarray:
    """Chuyển nhãn {0, 1} → {-1, +1}."""
    return np.where(y == 1, 1.0, -1.0).astype(np.float64)


def add_bias(X: np.ndarray) -> np.ndarray:
    """x̃ = (x, 1) – bias ở cuối."""
    return np.hstack([X, np.ones((X.shape[0], 1), dtype=np.float64)])


def sign(z: np.ndarray) -> np.ndarray:
    """Quy ước dấu: +1 nếu z > 0, -1 nếu z ≤ 0."""
    return np.where(z > 0.0, 1.0, -1.0)


def count_errors(w_tilde: np.ndarray, X_tilde: np.ndarray, y_pm1: np.ndarray) -> int:
    """Đếm số mẫu phân loại sai: y_i * (w̃^T x̃_i) ≤ 0."""
    return int(np.sum(y_pm1 * (X_tilde @ w_tilde) <= 0.0))


class PLA:
    """
    Perceptron Learning Algorithm (Rosenblatt, 1958).
    Cập nhật mỗi mẫu sai: w̃ ← w̃ + η * y_i * x̃_i  khi  y_i * (w̃^T x̃_i) ≤ 0.
    """

    def __init__(self, eta: float = 1.0, max_iter: int = 15,
                 shuffle: bool = False, seed: int = SEED):
        self.eta = eta
        self.max_iter = max_iter
        self.shuffle = shuffle
        self.seed = seed
        self.w_ = None
        self.updates_per_epoch: List[int] = []
        self.errors_per_epoch: List[int] = []
        self.converged = False
        self.n_iter_ = 0

    def fit(self, X: np.ndarray, y: np.ndarray, w_init: np.ndarray = None):
        rng = np.random.default_rng(self.seed)
        y_pm1 = to_pm1(y) if set(np.unique(y)).issubset({0, 1}) else y.astype(np.float64)
        X_tilde = add_bias(X)
        n, d = X_tilde.shape

        self.w_ = np.zeros(d, dtype=np.float64) if w_init is None else w_init.astype(np.float64).copy()
        self.updates_per_epoch = []
        self.errors_per_epoch = []
        self.converged = False

        for epoch in range(self.max_iter):
            order = rng.permutation(n) if self.shuffle else np.arange(n)
            n_upd = 0
            for i in order:
                xi, yi = X_tilde[i], y_pm1[i]
                if yi * (self.w_ @ xi) <= 0.0:
                    self.w_ += self.eta * yi * xi
                    n_upd += 1

            err_end = count_errors(self.w_, X_tilde, y_pm1)
            self.updates_per_epoch.append(n_upd)
            self.errors_per_epoch.append(err_end)
            self.n_iter_ = epoch + 1

            if n_upd == 0:
                self.converged = True
                log.info(f"[PLA] Hội tụ tại epoch {epoch + 1}, 0 lỗi.")
                break

        if not self.converged:
            log.info(f"[PLA] Không hội tụ sau {self.max_iter} epoch. "
                     f"Cập nhật cuối={self.updates_per_epoch[-1]}, lỗi cuối={self.errors_per_epoch[-1]}")
        return self

    def decision_function(self, X: np.ndarray) -> np.ndarray:
        return add_bias(X) @ self.w_

    def predict(self, X: np.ndarray) -> np.ndarray:
        return sign(self.decision_function(X))

    def predict_01(self, X: np.ndarray) -> np.ndarray:
        return ((self.predict(X) + 1.0) // 2).astype(int)


class Pocket:
    """
    Pocket Algorithm (Gallant, 1990): duyệt ngẫu nhiên từng mẫu sai,
    sau mỗi bước cập nhật kiểm tra số lỗi toàn tập và giữ lại w̃_best tốt nhất.
    """

    def __init__(self, eta: float = 1.0, max_iter: int = 300,
                 shuffle: bool = True, seed: int = SEED):
        self.eta = eta
        self.max_iter = max_iter
        self.shuffle = shuffle
        self.seed = seed
        self.w_ = None
        self.w_best_ = None
        self.best_errors_ = np.inf
        self.errors_per_update: List[int] = []
        self.best_errors_history: List[int] = []
        self.n_iter_ = 0

    def fit(self, X: np.ndarray, y: np.ndarray):
        rng = np.random.default_rng(self.seed)
        y_pm1 = to_pm1(y) if set(np.unique(y)).issubset({0, 1}) else y.astype(np.float64)
        X_tilde = add_bias(X)
        n, d = X_tilde.shape

        self.w_ = np.zeros(d, dtype=np.float64)
        self.w_best_ = self.w_.copy()
        init_err = count_errors(self.w_, X_tilde, y_pm1)
        self.best_errors_ = init_err
        self.errors_per_update = [init_err]
        self.best_errors_history = [init_err]

        for step in range(self.max_iter):
            order = rng.permutation(n) if self.shuffle else np.arange(n)
            margins = y_pm1 * (X_tilde @ self.w_)
            mis_mask = margins[order] <= 0.0
            if not np.any(mis_mask):
                self.w_best_ = self.w_.copy()
                self.best_errors_ = 0
                break

            i = int(order[np.argmax(mis_mask)])
            self.w_ = self.w_ + self.eta * y_pm1[i] * X_tilde[i]
            n_err = count_errors(self.w_, X_tilde, y_pm1)
            if n_err < self.best_errors_:
                self.best_errors_ = n_err
                self.w_best_ = self.w_.copy()
            self.errors_per_update.append(n_err)
            self.best_errors_history.append(self.best_errors_)
            self.n_iter_ = step + 1

        return self

    def decision_function(self, X: np.ndarray, use_best: bool = True) -> np.ndarray:
        w = self.w_best_ if use_best else self.w_
        return add_bias(X) @ w

    def predict(self, X: np.ndarray, use_best: bool = True) -> np.ndarray:
        return sign(self.decision_function(X, use_best))

    def predict_01(self, X: np.ndarray, use_best: bool = True) -> np.ndarray:
        return ((self.predict(X, use_best) + 1.0) // 2).astype(int)


def check_linear_separability(X: np.ndarray, y: np.ndarray,
                              n_neg_sample: int = 5000, seed: int = SEED) -> dict:
    """
    Kiểm tra khả tách tuyến tính bằng bài toán LP khả thi [3, §8.6.1]:
      Tìm w̃ sao cho y_i * (w̃^T x̃_i) ≥ 1  ∀i  ⇔  -(y_i x̃_i)^T w̃ ≤ -1.
    Giữ toàn bộ mẫu dương (gian lận) + n_neg_sample mẫu âm (hợp lệ):
    nếu tập con đã infeasible thì toàn bộ tập huấn luyện chắc chắn không khả tách.
    """
    from scipy.optimize import linprog

    rng = np.random.default_rng(seed)
    y_pm1 = to_pm1(y) if set(np.unique(y)).issubset({0, 1}) else y.astype(np.float64)
    X_tilde = add_bias(X)

    pos_idx = np.flatnonzero(y_pm1 == 1.0)
    neg_idx = np.flatnonzero(y_pm1 == -1.0)
    if len(neg_idx) > n_neg_sample:
        neg_idx = rng.choice(neg_idx, size=n_neg_sample, replace=False)
    idx = np.concatenate([pos_idx, neg_idx])

    Xs, ys = X_tilde[idx], y_pm1[idx]
    A_ub = -(ys[:, None] * Xs)
    b_ub = -np.ones(len(idx))
    c = np.zeros(Xs.shape[1])

    res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=(None, None), method='highs', options={'disp': False})
    separable = (res.status == 0)
    log.info(f"[LP] n_checked={len(idx)} (pos={len(pos_idx)}, neg={len(neg_idx)}): "
             f"separable={separable}, status={res.status}, msg='{res.message}'")
    return {
        'n_checked': int(len(idx)),
        'n_pos': int(len(pos_idx)),
        'n_neg': int(len(neg_idx)),
        'separable': separable,
        'status': int(res.status),
        'message': str(res.message),
    }


def experiment_multi_seed(X_train: np.ndarray, y_train: np.ndarray,
                          X_val: np.ndarray, y_val: np.ndarray,
                          seeds: list = None, max_iter: int = 15,
                          shuffle: bool = True, model_class=None) -> dict:
    """Chạy PLA hoặc Pocket qua nhiều seed, báo cáo TB ± SD số lỗi train/val và AP_val."""
    from sklearn.metrics import average_precision_score

    if seeds is None:
        seeds = [SEED + i for i in range(5)]
    if model_class is None:
        model_class = PLA

    y_tr_pm1 = to_pm1(y_train)
    y_va_pm1 = to_pm1(y_val)
    X_tr_t = add_bias(X_train)
    X_va_t = add_bias(X_val)

    train_errs, val_errs, val_aps = [], [], []
    for s in seeds:
        m = model_class(max_iter=max_iter, shuffle=shuffle, seed=s)
        m.fit(X_train, y_train)
        w_use = m.w_best_ if hasattr(m, 'w_best_') else m.w_
        train_errs.append(count_errors(w_use, X_tr_t, y_tr_pm1))
        val_errs.append(count_errors(w_use, X_va_t, y_va_pm1))
        val_aps.append(float(average_precision_score(y_val, X_va_t @ w_use)))

    return {
        'seeds': seeds,
        'mean_train_err': float(np.mean(train_errs)),
        'std_train_err': float(np.std(train_errs, ddof=1)) if len(seeds) > 1 else 0.0,
        'mean_val_err': float(np.mean(val_errs)),
        'std_val_err': float(np.std(val_errs, ddof=1)) if len(seeds) > 1 else 0.0,
        'mean_ap_val': float(np.mean(val_aps)),
        'std_ap_val': float(np.std(val_aps, ddof=1)) if len(seeds) > 1 else 0.0,
    }


def invariance_lr_check(X: np.ndarray, y: np.ndarray, lrs: list = None) -> dict:
    """
    Kiểm chứng tính bất biến theo η khi w̃_0 = 0 (B4.3 & Slide Ch.2.4):
      1. Với w̃_0 = 0: số lỗi theo epoch y hệt nhau và w̃(η)/‖w̃(η)‖ trùng nhau với mọi η > 0.
      2. Đối chứng khi w̃_0 ≠ 0: tính bất biến bị phá vỡ.
    """
    if lrs is None:
        lrs = [0.01, 0.1, 1.0, 5.0]

    rng = np.random.default_rng(SEED)
    y_pm1 = to_pm1(y)
    pos_idx = np.flatnonzero(y_pm1 == 1.0)
    neg_idx = rng.choice(np.flatnonzero(y_pm1 == -1.0), size=min(1000, int((y_pm1 == -1.0).sum())), replace=False)
    idx = np.concatenate([pos_idx, neg_idx])
    rng.shuffle(idx)
    Xs, ys = X[idx], y_pm1[idx]

    weights_zero, errs_zero = [], []
    for lr in lrs:
        pla = PLA(eta=lr, max_iter=10, shuffle=False, seed=SEED).fit(Xs, ys)
        weights_zero.append(pla.w_ / (np.linalg.norm(pla.w_) + 1e-15))
        errs_zero.append(pla.errors_per_epoch[-1])

    diffs_zero = [float(np.linalg.norm(weights_zero[k] - weights_zero[0])) for k in range(1, len(lrs))]

    # Khi w̃_0 ≠ 0
    w_nonzero = rng.normal(0.0, 1.0, size=Xs.shape[1] + 1)
    weights_nz = []
    for lr in lrs:
        pla_nz = PLA(eta=lr, max_iter=10, shuffle=False, seed=SEED).fit(Xs, ys, w_init=w_nonzero)
        weights_nz.append(pla_nz.w_ / (np.linalg.norm(pla_nz.w_) + 1e-15))
    diffs_nz = [float(np.linalg.norm(weights_nz[k] - weights_nz[0])) for k in range(1, len(lrs))]

    return {
        'lrs': lrs,
        'max_diff_w0_zero': max(diffs_zero),
        'errors_w0_zero': errs_zero,
        'max_diff_w0_nonzero': max(diffs_nz),
    }


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
    rng = np.random.default_rng(SEED)
    X_d = rng.standard_normal((400, 5))
    y_d = (X_d[:, 0] - 0.5 * X_d[:, 1] > 0).astype(int)
    inv = invariance_lr_check(X_d, y_d)
    print("Demo invariance:", inv)
