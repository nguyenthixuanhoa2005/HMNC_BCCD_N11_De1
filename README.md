# Đề 1 – Phát hiện giao dịch gian lận thẻ tín dụng
**Nhóm 11** | `G = 11` | `SEED = 2037` | Học phần: Học máy nâng cao (`004295`)

---

## 📁 Cấu trúc thư mục (theo Phụ lục 2)

```
HMNC_BCCD_N11_De1/
├── .gitignore
├── .env                              # Biến môi trường (SEED=2037, đường dẫn)
├── README.md                         # Hướng dẫn cài đặt & chạy lại
├── requirements.txt                  # Thư viện Python (pip)
├── environment.yml                   # Môi trường Conda (tùy chọn)
├── run_all.py                        # Chạy lại toàn bộ pipeline
├── data/
│   ├── download_data.py              # Tải / kiểm tra kích thước & SHA-256
│   ├── creditcard.csv                # Dữ liệu gốc (để trống khi nộp .zip / ignore trong git)
│   └── processed/                    # train.csv, val.csv, test.csv (tự sinh)
├── src/
│   ├── __init__.py
│   ├── data_prep.py                  # Đọc, làm sạch, EDA, chia 60/20/20 (SEED=2037)
│   ├── features.py                   # Đặc trưng mới, PCA, LDA, chọn đặc trưng (B6)
│   ├── optim_linear.py               # GD, SGD, Mini-batch, Momentum (B3)
│   ├── perceptron.py                 # PLA, Pocket, kiểm tra khả tách LP (B4)
│   ├── mlp.py                        # MLP NumPy thuần, BP, grad_check (B5)
│   ├── evaluate.py                   # AP, Bootstrap CI, R1–R4 (B8–B9)
│   └── hand_calc.py                  # Đối chiếu tính tay cho Phụ lục A (B7)
├── notebooks/                        # (tùy chọn) EDA, thử nghiệm
├── results/
│   ├── figures/                      # Các hình trong báo cáo
│   └── tables/                       # Các bảng CSV & log
└── report/                           # Báo cáo tiến độ & script sinh báo cáo
```

---

## ⚙️ Môi trường & Cài đặt

- **Python**: `3.10+` (đã kiểm thử trên Python `3.15.2`)
- **Cài đặt thư viện**:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 📥 Nguồn dữ liệu

- **Tên**: Credit Card Fraud Detection – Machine Learning Group (ULB) & Worldline
- **Kaggle**: `https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud`
- **OpenML (không cần đăng nhập)**: `https://www.openml.org/d/1597` (`fetch_openml(data_id=1597)`)
- **Tải / kiểm tra tự động**:

```powershell
python data/download_data.py
```

---

## 🚀 Chạy lại toàn bộ

```powershell
python run_all.py --seed 2037
```

*(Thời gian chạy toàn bộ Giai đoạn 1 trên máy cá nhân: < 1 phút)*

---

## 📊 Ánh xạ tệp kết quả với báo cáo

| Tệp kết quả | Nội dung |
|-------------|----------|
| `results/figures/fig1_class_distribution.png` | Hình 1: Phân phối nhãn mất cân bằng |
| `results/figures/fig2_amount_by_class.png` | Hình 2: Phân phối Amount theo nhãn |
| `results/figures/fig3_time_of_day.png` | Hình 3: Mật độ giao dịch theo giờ |
| `results/figures/fig4_fisher_scores.png` | Hình 4: Top-15 đặc trưng theo Fisher score |
| `results/figures/fig5_correlation_heatmap.png` | Hình 5: Ma trận tương quan V1–V14 |
| `results/tables/split_summary.csv` | Bảng thống kê chia tập 60/20/20 |
| `results/tables/eda_describe.csv` | Bảng thống kê mô tả dữ liệu |
