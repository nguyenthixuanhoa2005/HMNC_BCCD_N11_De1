"""
data_prep.py – Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Thực hiện:
  E1 – Tải dữ liệu, kiểm tra kích thước và SHA-256
  E2 – Kiểm tra và xử lý trùng lặp
  E3 – Chia tập theo thời gian 60/20/20 (không xáo trộn)
  EDA – Thống kê mô tả, ≥4 hình, nhận xét định lượng

Yêu cầu: creditcard.csv nằm cùng thư mục hoặc chỉ định DATA_PATH.
"""

import hashlib
import logging
import os
import sys

import matplotlib
matplotlib.use('Agg')          # không cần display
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

# ── Cấu hình ──────────────────────────────────────────────────────────────────
SEED       = int(os.environ.get('SEED', 2037))
G          = SEED - 2026
ROOT_DIR      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH     = os.path.join(ROOT_DIR, 'data', 'creditcard.csv')
PROCESSED_DIR = os.path.join(ROOT_DIR, 'data', 'processed')
FIGURES_DIR   = os.path.join(ROOT_DIR, 'results', 'figures')
TABLES_DIR    = os.path.join(ROOT_DIR, 'results', 'tables')
TRAIN_FRAC    = 0.60
VAL_FRAC      = 0.20
TEST_FRAC     = 0.20

for _d in (PROCESSED_DIR, FIGURES_DIR, TABLES_DIR):
    os.makedirs(_d, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(TABLES_DIR, 'data_prep.log'), mode='w', encoding='utf-8'),
        logging.StreamHandler(sys.stdout),
    ]
)
log = logging.getLogger(__name__)
np.random.seed(SEED)

# ── E1: Tải và kiểm tra dữ liệu ───────────────────────────────────────────────
def load_and_verify(path: str) -> pd.DataFrame:
    """Tải dữ liệu, kiểm tra kích thước, tính SHA-256."""
    log.info("=" * 60)
    log.info("E1 – Tải dữ liệu")
    log.info("=" * 60)

    if not os.path.isfile(path):
        log.error(f"Không tìm thấy file: {path}")
        log.error("Tải về từ: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud")
        sys.exit(1)

    # SHA-256
    sha256 = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            sha256.update(chunk)
    digest = sha256.hexdigest()
    file_size_mb = os.path.getsize(path) / (1024 ** 2)

    log.info(f"File   : {path}")
    log.info(f"Kích thước: {file_size_mb:.2f} MB")
    log.info(f"SHA-256: {digest}")

    df = pd.read_csv(path)
    log.info(f"Hình dạng (shape): {df.shape}")
    log.info(f"Cột: {list(df.columns)}")

    # Kiểm tra cột bắt buộc
    required = {'Time', 'Amount', 'Class'} | {f'V{i}' for i in range(1, 29)}
    missing_cols = required - set(df.columns)
    if missing_cols:
        log.error(f"Thiếu cột: {missing_cols}")
        sys.exit(1)

    # Thống kê cơ bản
    n_total  = len(df)
    n_fraud  = df['Class'].sum()
    n_legit  = n_total - n_fraud
    frac_fraud = n_fraud / n_total

    log.info(f"Tổng giao dịch : {n_total:,}")
    log.info(f"Gian lận (1)   : {n_fraud:,}  ({frac_fraud*100:.4f}%)")
    log.info(f"Hợp lệ (0)     : {n_legit:,}  ({(1-frac_fraud)*100:.4f}%)")
    log.info(f"Phép tính 'luôn đoán hợp lệ': accuracy = {(1 - frac_fraud)*100:.4f}%  → AP ≈ {frac_fraud:.4f}")

    # Giá trị thiếu
    missing = df.isnull().sum()
    if missing.any():
        log.warning(f"Giá trị thiếu:\n{missing[missing > 0]}")
    else:
        log.info("Không có giá trị thiếu (NaN).")

    # Thống kê Time và Amount
    log.info(f"Time: min={df['Time'].min():.0f}s, max={df['Time'].max():.0f}s "
             f"({df['Time'].max()/3600:.1f} giờ)")
    log.info(f"Amount: min={df['Amount'].min():.2f}, max={df['Amount'].max():.2f}, "
             f"mean={df['Amount'].mean():.2f}, median={df['Amount'].median():.2f}")

    return df


# ── E2: Xử lý trùng lặp ───────────────────────────────────────────────────────
def handle_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Phát hiện và loại bỏ dòng trùng lặp trước khi chia."""
    log.info("=" * 60)
    log.info("E2 – Kiểm tra trùng lặp")
    log.info("=" * 60)

    n_before = len(df)
    dup_mask  = df.duplicated()
    n_dup     = dup_mask.sum()

    log.info(f"Số dòng trước khi xử lý : {n_before:,}")
    log.info(f"Số dòng trùng lặp        : {n_dup:,}")

    if n_dup > 0:
        # Phân tích trùng theo nhãn
        dup_fraud = df[dup_mask & (df['Class'] == 1)]
        dup_legit = df[dup_mask & (df['Class'] == 0)]
        log.info(f"  Trong đó trùng gian lận : {len(dup_fraud):,}")
        log.info(f"  Trong đó trùng hợp lệ   : {len(dup_legit):,}")

        df = df[~dup_mask].reset_index(drop=True)
        log.info(f"Số dòng sau khi loại trùng: {len(df):,}")
    else:
        log.info("Không có dòng trùng lặp.")

    return df


# ── E3: Chia tập theo thời gian ───────────────────────────────────────────────
def split_by_time(df: pd.DataFrame):
    """
    Chia tập KHÔNG xáo trộn, theo thứ tự thời gian (sort Time).
    Train: 60%, Val: 20%, Test: 20%.
    SEED = 2037 được chốt cho các phép ngẫu nhiên khác (mini-batch, v.v.).
    """
    log.info("=" * 60)
    log.info("E3 – Chia tập theo thời gian (60/20/20)")
    log.info("=" * 60)

    # Sort theo Time
    df_sorted = df.sort_values('Time').reset_index(drop=True)
    n = len(df_sorted)

    n_train = int(np.floor(TRAIN_FRAC * n))
    n_val   = int(np.floor(VAL_FRAC   * n))
    n_test  = n - n_train - n_val

    train = df_sorted.iloc[:n_train].copy()
    val   = df_sorted.iloc[n_train : n_train + n_val].copy()
    test  = df_sorted.iloc[n_train + n_val :].copy()

    # Kiểm tra không trùng lặp giữa các tập
    idx_train = set(train.index)
    idx_val   = set(val.index)
    idx_test  = set(test.index)
    assert len(idx_train & idx_val)  == 0, "Trùng lặp train-val!"
    assert len(idx_train & idx_test) == 0, "Trùng lặp train-test!"
    assert len(idx_val   & idx_test) == 0, "Trùng lặp val-test!"
    assert len(idx_train) + len(idx_val) + len(idx_test) == n

    # Bảng tổng hợp
    rows = []
    for name, subset in [('Train', train), ('Val', val), ('Test', test)]:
        nf = subset['Class'].sum()
        rows.append({
            'Tập'       : name,
            'n'         : len(subset),
            'n_fraud'   : nf,
            'tỉ_lệ_%'   : f"{nf / len(subset) * 100:.4f}",
            'Time_min'  : f"{subset['Time'].min():.0f}",
            'Time_max'  : f"{subset['Time'].max():.0f}",
        })

    summary = pd.DataFrame(rows)
    log.info(f"\n{summary.to_string(index=False)}")
    summary.to_csv(os.path.join(TABLES_DIR, 'split_summary.csv'), index=False)

    # Kiểm tra Time không chồng lấp giữa val và test
    assert train['Time'].max() <= val['Time'].min(), "Time chồng train-val!"
    assert val['Time'].max()   <= test['Time'].min(), "Time chồng val-test!"
    log.info("✓ Không có trùng lặp chỉ số; Time tăng dần giữa các tập.")

    return train, val, test


# ── EDA: Khám phá dữ liệu ─────────────────────────────────────────────────────
def run_eda(df: pd.DataFrame, train: pd.DataFrame):
    """
    ≥4 hình với nhận xét định lượng; fit thống kê chỉ trên train.
    """
    log.info("=" * 60)
    log.info("EDA – Khám phá dữ liệu")
    log.info("=" * 60)

    fig_paths = []

    # ── Hình 1: Phân phối nhãn (imbalance) ────────────────────────────────────
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
    counts = df['Class'].value_counts()
    axes[0].bar(['Hợp lệ (0)', 'Gian lận (1)'], counts.values,
                color=['steelblue', 'tomato'], edgecolor='black')
    axes[0].set_title('Hình 1a: Số lượng giao dịch theo nhãn')
    axes[0].set_ylabel('Số giao dịch')
    axes[0].set_ylim(0, counts.max() * 1.12)
    for i, v in enumerate(counts.values):
        axes[0].text(i, v + counts.max() * 0.02, f'{v:,}', ha='center', fontsize=10, fontweight='bold')

    wedges, _, autotexts = axes[1].pie(
        counts.values,
        colors=['steelblue', 'tomato'],
        autopct='%1.3f%%',
        startangle=90,
        explode=(0, 0.08),
        pctdistance=0.65,
    )
    axes[1].legend(
        wedges,
        [f'Hợp lệ (0): {counts[0]:,}', f'Gian lận (1): {counts[1]:,}'],
        loc='lower center', bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=9
    )
    axes[1].set_title('Hình 1b: Tỉ lệ nhãn')
    fig.suptitle('Phân phối nhãn – Mất cân bằng nghiêm trọng', fontsize=12, fontweight='bold')
    plt.tight_layout()
    p = os.path.join(FIGURES_DIR, 'fig1_class_distribution.png')
    fig.savefig(p, dpi=150, bbox_inches='tight')
    plt.close(fig)
    fig_paths.append(p)
    log.info(f"[Hình 1] Tỉ lệ gian lận: {df['Class'].mean()*100:.4f}%  "
             f"→ 'Luôn đoán hợp lệ' đạt accuracy {(1-df['Class'].mean())*100:.4f}%  "
             f"nhưng AP ≈ {df['Class'].mean():.4f}")

    # ── Hình 2: Phân phối Amount (hợp lệ vs gian lận) ─────────────────────────
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    for ax, (cls, label, color) in zip(axes,
            [(0, 'Hợp lệ (0)', 'steelblue'), (1, 'Gian lận (1)', 'tomato')]):
        subset = df[df['Class'] == cls]['Amount']
        ax.hist(subset, bins=60, color=color, edgecolor='none', alpha=0.8)
        ax.set_xlabel('Amount (EUR)')
        ax.set_ylabel('Tần suất')
        ax.set_title(f'{label}\nMean={subset.mean():.2f}  Median={subset.median():.2f}  '
                     f'Max={subset.max():.2f} EUR')
        ax.set_yscale('log')
    fig.suptitle('Phân phối Amount (thang log) theo nhãn', fontsize=12, fontweight='bold')
    plt.tight_layout()
    p = os.path.join(FIGURES_DIR, 'fig2_amount_by_class.png')
    fig.savefig(p, dpi=150, bbox_inches='tight')
    plt.close(fig)
    fig_paths.append(p)
    median_legit = df[df['Class']==0]['Amount'].median()
    median_fraud = df[df['Class']==1]['Amount'].median()
    log.info(f"[Hình 2] Median Amount – hợp lệ: {median_legit:.2f} EUR, "
             f"gian lận: {median_fraud:.2f} EUR  "
             f"(gian lận {'cao' if median_fraud > median_legit else 'thấp'} hơn)")

    # Thống kê ngoại lai theo quy tắc IQR trên train
    q1_a, q3_a = train['Amount'].quantile([0.25, 0.75])
    iqr_a = q3_a - q1_a
    upper_a = q3_a + 1.5 * iqr_a
    pct_out_a = (train['Amount'] > upper_a).mean() * 100
    out_rows = [{'Bien': 'Amount', 'Q1': round(q1_a, 2), 'Q3': round(q3_a, 2),
                 'IQR': round(iqr_a, 2), 'Nguong_tren_IQR': round(upper_a, 2),
                 'Ti_le_ngoai_lai_%': round(pct_out_a, 2)}]
    for col in ['V1', 'V2', 'V14', 'V17']:
        q1, q3 = train[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        pct_o = ((train[col] < q1 - 1.5 * iqr) | (train[col] > q3 + 1.5 * iqr)).mean() * 100
        out_rows.append({'Bien': col, 'Q1': round(q1, 3), 'Q3': round(q3, 3),
                         'IQR': round(iqr, 3), 'Nguong_tren_IQR': round(q3 + 1.5 * iqr, 3),
                         'Ti_le_ngoai_lai_%': round(pct_o, 2)})
    pd.DataFrame(out_rows).to_csv(os.path.join(TABLES_DIR, 'eda_outliers.csv'), index=False)
    log.info(f"[Ngoại lai train] Amount > {upper_a:.2f} EUR chiếm {pct_out_a:.2f}% (xử lý bằng log1p + z-score).")

    # ── Hình 3: Mật độ giao dịch theo giờ trong ngày ──────────────────────────
    fig, axes = plt.subplots(2, 1, figsize=(12, 6), sharex=True)
    for ax, (cls, label, color) in zip(axes,
            [(0, 'Hợp lệ (0)', 'steelblue'), (1, 'Gian lận (1)', 'tomato')]):
        hour = (df[df['Class'] == cls]['Time'] % 86400) / 3600
        ax.hist(hour, bins=48, color=color, edgecolor='none', alpha=0.8, density=True)
        ax.set_ylabel('Mật độ')
        ax.set_title(f'{label}')
        ax.axvspan(0, 6, alpha=0.1, color='gray', label='Đêm (0-6h)')
        ax.legend(fontsize=8)
    axes[1].set_xlabel('Giờ trong ngày')
    fig.suptitle('Hình 3: Mật độ giao dịch theo giờ (Time mod 86400)\n'
                 'Giả định: Time = 0 ứng với nửa đêm', fontsize=12, fontweight='bold')
    plt.tight_layout()
    p = os.path.join(FIGURES_DIR, 'fig3_time_of_day.png')
    fig.savefig(p, dpi=150, bbox_inches='tight')
    plt.close(fig)
    fig_paths.append(p)
    # Nhận xét định lượng
    hour_fraud = (df[df['Class']==1]['Time'] % 86400) / 3600
    pct_night_fraud = (hour_fraud < 6).mean() * 100
    log.info(f"[Hình 3] {pct_night_fraud:.1f}% giao dịch gian lận xảy ra từ 0–6h "
             f"(giả định giờ bắt đầu dataset).")

    # ── Hình 4: Tương quan top đặc trưng với Class (Fisher score) ─────────────
    features = [f'V{i}' for i in range(1, 29)] + ['Amount']
    mu0 = train[train['Class']==0][features].mean()
    mu1 = train[train['Class']==1][features].mean()
    var0 = train[train['Class']==0][features].var(ddof=1)
    var1 = train[train['Class']==1][features].var(ddof=1)
    n0 = (train['Class']==0).sum()
    n1 = (train['Class']==1).sum()
    pooled_var = ((n0 - 1) * var0 + (n1 - 1) * var1) / (n0 + n1 - 2)
    fisher = (mu1 - mu0) ** 2 / (pooled_var + 1e-12)
    fisher = fisher.sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(12, 5))
    top_n = 15
    colors = ['tomato' if v > 0 else 'steelblue'
              for v in (mu1 - mu0)[fisher.index[:top_n]]]
    ax.bar(range(top_n), fisher.values[:top_n], color=colors, edgecolor='black', linewidth=0.5)
    ax.set_xticks(range(top_n))
    ax.set_xticklabels(fisher.index[:top_n], rotation=45, ha='right')
    ax.set_ylabel('Fisher Score (phân biệt lớp)')
    ax.set_title(f'Hình 4: Top {top_n} đặc trưng theo Fisher score '
                 f'(đỏ = trung bình cao hơn ở gian lận)', fontsize=11, fontweight='bold')
    ax.set_yscale('log')
    plt.tight_layout()
    p = os.path.join(FIGURES_DIR, 'fig4_fisher_scores.png')
    fig.savefig(p, dpi=150, bbox_inches='tight')
    plt.close(fig)
    fig_paths.append(p)
    log.info(f"[Hình 4] Top-3 đặc trưng phân biệt: {', '.join(fisher.index[:3].tolist())}  "
             f"(Fisher score: {fisher.values[0]:.2f}, {fisher.values[1]:.2f}, {fisher.values[2]:.2f})")

    # ── Hình 5: Heatmap tương quan Time, V1–V28, Amount ───────────────────────
    fig, ax = plt.subplots(figsize=(11, 9))
    corr_cols = ['Time'] + [f'V{i}' for i in range(1, 29)] + ['Amount']
    corr_matrix = train[corr_cols].corr()
    im = ax.imshow(corr_matrix, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
    ax.set_xticks(range(len(corr_cols)))
    ax.set_yticks(range(len(corr_cols)))
    ax.set_xticklabels(corr_cols, rotation=60, ha='right', fontsize=7.5)
    ax.set_yticklabels(corr_cols, fontsize=7.5)
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title('Ma trận tương quan Time, V1–V28 và Amount (tập train)\n'
                 'V1–V28 trực giao lẫn nhau, nhưng Amount tương quan với V2, V5, V7, V20', fontsize=10.5, fontweight='bold')
    plt.tight_layout()
    p = os.path.join(FIGURES_DIR, 'fig5_correlation_heatmap.png')
    fig.savefig(p, dpi=150, bbox_inches='tight')
    plt.close(fig)
    fig_paths.append(p)
    v_corr = train[[f'V{i}' for i in range(1, 29)]].corr().values
    off_diag = v_corr[np.triu_indices(28, k=1)]
    log.info(f"[Hình 5] |Tương quan| trung bình (ngoài đường chéo V1–V28): "
             f"{np.abs(off_diag).mean():.4f}; corr(V2, Amount)={corr_matrix.loc['V2','Amount']:.4f}")

    # ── Thống kê mô tả ──────────────────────────────────────────────────────────
    desc = df[['Time', 'Amount', 'V1', 'V2', 'V3', 'V14', 'V17', 'Class']].describe().round(4)
    log.info(f"\nThống kê mô tả (trích):\n{desc}")
    desc.to_csv(os.path.join(TABLES_DIR, 'eda_describe.csv'), index_label='Thong_ke')

    # Vấn đề dữ liệu được phát hiện
    log.info("\n── Vấn đề dữ liệu được phát hiện ──")
    log.info("1. Mất cân bằng nghiêm trọng: 0,17% gian lận → không dùng accuracy, dùng AP.")
    log.info("2. Amount phân phối lệch phải mạnh → cần log-transform hoặc z-score trên train.")
    log.info("3. V1–V28 đã qua PCA của Worldline trên toàn bộ dữ liệu → data leakage tiềm ẩn "
             "(không thể khắc phục, cần nêu trong hạn chế).")
    log.info("4. Dữ liệu chỉ 2 ngày → không đánh giá được trôi dữ liệu dài hạn.")

    return fig_paths


# ── Tiền xử lý: z-score Amount (fit trên train only) ──────────────────────────
def preprocess(train: pd.DataFrame, val: pd.DataFrame, test: pd.DataFrame):
    """
    Chuẩn hóa Amount bằng z-score, fit CHỈ trên train.
    Log-transform Amount (log1p) trước z-score.
    """
    log.info("=" * 60)
    log.info("Tiền xử lý – Chuẩn hóa (fit train only)")
    log.info("=" * 60)

    # Thêm đặc trưng log_amount
    for split in [train, val, test]:
        split['log_amount'] = np.log1p(split['Amount'])

    # Fit scaler trên train
    mu_train  = train['log_amount'].mean()
    std_train = train['log_amount'].std(ddof=1)

    for split in [train, val, test]:
        split['amount_scaled'] = (split['log_amount'] - mu_train) / std_train

    log.info(f"log_amount – mean_train={mu_train:.4f}, std_train={std_train:.4f}")
    log.info("→ Chuẩn hóa Amount: fit trên train, transform val và test.")

    return train, val, test


# ── Lưu tập dữ liệu ───────────────────────────────────────────────────────────
def save_splits(train, val, test):
    for name, df in [('train', train), ('val', val), ('test', test)]:
        path = os.path.join(PROCESSED_DIR, f'{name}.csv')
        df.to_csv(path, index=False)
        log.info(f"Lưu {name}.csv → {path}  ({len(df):,} dòng)")


# ── Main ───────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    log.info(f"Nhóm {G} | SEED = {SEED}")

    df    = load_and_verify(DATA_PATH)
    df    = handle_duplicates(df)
    train, val, test = split_by_time(df)
    fig_paths        = run_eda(df, train)
    train, val, test = preprocess(train, val, test)
    save_splits(train, val, test)

    log.info("=" * 60)
    log.info("✓ data_prep.py hoàn tất.")
    log.info(f"  Các hình: {[os.path.basename(p) for p in fig_paths]}")
    log.info(f"  SEED = {SEED} đã được chốt.")
    log.info("=" * 60)
