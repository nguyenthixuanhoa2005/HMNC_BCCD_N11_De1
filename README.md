# Đề 1 – Phát hiện giao dịch gian lận thẻ tín dụng
**Nhóm 11** | `G = 11` | `SEED = 2037` | Học phần: Học máy nâng cao (`004295`)

---

## 📁 Cấu trúc thư mục (Phụ lục 2)

```
HMNC_BCCD_N11_De1/
├── .gitignore
├── .env                              # Biến môi trường (SEED=2037, đường dẫn)
├── README.md                         # Hướng dẫn cài đặt, chạy lại & ánh xạ kết quả
├── requirements.txt                  # Thư viện Python (pip)
├── environment.yml                   # Môi trường Conda (tùy chọn)
├── run_all.py                        # Chạy lại toàn bộ pipeline thí nghiệm
├── data/
│   ├── download_data.py              # Tải / kiểm tra kích thước & SHA-256
│   ├── creditcard.csv                # Dữ liệu gốc (143.84 MB, bỏ qua khi nén nộp)
│   └── processed/                    # train/val/test (.csv & _eng.csv, tự sinh)
├── src/
│   ├── __init__.py
│   ├── data_prep.py                  # Đọc, làm sạch, EDA, chia 60/20/20 (B1)
│   ├── features.py                   # Đặc trưng mới, PCA, LDA, chọn đặc trưng (B6)
│   ├── optim_linear.py               # Batch GD, SGD, Mini-batch, Momentum, NAG, Adam (B3)
│   ├── perceptron.py                 # PLA, Pocket, LP khả tách, bất biến η (B4)
│   ├── b3_b4_experiments.py          # Bộ thực nghiệm tổng hợp B3.1–B3.4 & B4.2–B4.4
│   ├── mlp.py                        # MLP NumPy thuần, BP, grad_check, ablation (B5)
│   ├── hand_calc.py                  # Đối chiếu tính tay cho Phụ lục A (B7)
│   └── evaluate.py                   # Đánh giá Test, R1–R4, Bootstrap, DeLong, PSI (B8–B9)
├── notebooks/                        # (tùy chọn) EDA, thử nghiệm
├── results/
│   ├── figures/                      # Toàn bộ 19 biểu đồ PNG độ phân giải 150 DPI
│   └── tables/                       # Toàn bộ 26 bảng CSV, TXT, JSON & log
└── report/
    ├── gen_final_report.py           # Sinh báo cáo Word chuẩn OMML & định dạng Đề bài
    ├── HMNC_BCCD_N11_De1.docx        # Báo cáo Word cuối kỳ
    └── HMNC_BCCD_N11_De1.pdf         # Bản xuất PDF đối chiếu dàn trang
```

---

## ⚙️ Môi trường & Cài đặt

- **Python đã kiểm thử**: `3.15.2` (tương thích `3.10+`)
- **Các thư viện chính**: `numpy`, `pandas`, `scipy`, `scikit-learn`, `matplotlib`, `python-docx`, `lxml`
- **Cài đặt thư viện**:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 📥 Nguồn dữ liệu & Kiểm tra toàn vẹn

- **Tên bộ dữ liệu**: Credit Card Fraud Detection – Machine Learning Group (ULB) & Worldline (`DbCL v1.0`, trích dẫn Dal Pozzolo et al. `[4]`)
- **Kaggle**: `https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud`
- **OpenML (không cần đăng nhập)**: `https://www.openml.org/d/1597` (`fetch_openml(data_id=1597)`)
- **Ngày tải kiểm chứng gần nhất**: `28/11/2026` (kiểm tra lại `04/12/2026`)
- **Kích thước & Toàn vẹn**: `143.84 MB` | `284,807` dòng × `31` cột | `SHA-256`: `76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89`
- **Tải / kiểm tra tự động**:

```powershell
.\.venv\Scripts\python.exe data\download_data.py
```

---

## 🚀 Tái lập toàn bộ kết quả & Sinh báo cáo

```powershell
# Chạy lại toàn bộ 7 bước thí nghiệm với SEED=2037
.\.venv\Scripts\python.exe run_all.py --seed 2037

# Sinh lại báo cáo Word từ các bảng và hình ảnh đã tạo
.\.venv\Scripts\python.exe report\gen_final_report.py
```

- **Thời gian chạy toàn bộ `run_all.py --seed 2037` trên CPU**: `2421.08 giây` (~`40,4 phút`, đạt chuẩn `≤ 60 phút`).
- **Hạt giống cố định**: `SEED = 2026 + 11 = 2037` (được truyền qua biến môi trường `os.environ['SEED']` cho mọi script con).

---

## 📊 Ánh xạ đầy đủ tệp kết quả với báo cáo

### Biểu đồ (`results/figures/`)

| Tệp biểu đồ | Số hình & Mục báo cáo | Nội dung |
|-------------|-----------------------|----------|
| `fig1_class_distribution.png` | `Hình 1.1` (Mục 1.3) | Phân phối nhãn mất cân bằng nghiêm trọng (0,1667% gian lận) |
| `fig2_amount_by_class.png` | `Hình 1.2` (Mục 1.3) | Phân phối số tiền giao dịch `Amount (EUR)` theo nhãn |
| `fig3_time_of_day.png` | `Hình 1.3` (Mục 1.3) | Mật độ giao dịch theo giờ trong ngày (`Time mod 86400`) |
| `fig4_fisher_scores.png` | `Hình 1.4` (Mục 1.3) | Top-15 đặc trưng phân biệt mạnh nhất theo Fisher Score |
| `fig5_correlation_heatmap.png` | `Hình 1.5` (Mục 1.3) | Ma trận tương quan đầy đủ 30 biến (`Time`, `V1–V28`, `Amount`) |
| `fig_b61_v_variance.png` | `Hình 3.1` (Mục 3.1) | Kiểm chứng phương sai giảm dần của `V1–V28` |
| `fig_b63_pca_variance.png` | `Hình 3.2` (Mục 3.3) | Phương sai giải thích từng thành phần & tích lũy PCA (`k_90=26, k_95=29`) |
| `fig_b64_lda_projection.png` | `Hình 3.3` (Mục 3.3) | Phân bố giá trị chiếu Fisher LDA 1D trên tập kiểm định Val |
| `fig_b65_hughes_learning.png` | `Hình 3.4` (Mục 3.4) | Hiệu ứng số chiều Hughes và đường cong học theo quy mô dữ liệu |
| `fig_b31_gd_sgd_minibatch.png` | `Hình 4.1` (Mục 4.1) | Quỹ đạo mất mát Batch GD, Mini-batch GD (`B=2048`) và SGD (`B=1`) |
| `fig_b32_gd_momentum_adam.png` | `Hình 4.2` (Mục 4.1) | Hội tụ Batch GD vs Momentum vs Nesterov NAG vs Adam |
| `fig_b33_lr_zscore.png` | `Hình 4.3` (Mục 4.2) | Ảnh hưởng tốc độ học $\eta$ và chuẩn hóa z-score ($\kappa_H$) |
| `fig_b43_pla_pocket_errors.png` | `Hình 4.4` (Mục 4.3) | Diễn biến số lỗi của PLA qua epoch và Pocket qua bước cập nhật |
| `fig_b44_decision_boundary_2d.png` | `Hình 4.5` (Mục 4.4) | Biên quyết định 2D trên `(V17, V14)` của Pocket, Logistic và MLP |
| `fig_b54_mlp_learning_curve.png` | `Hình 5.1` (Mục 5.3) | Đường cong học theo bộ tối ưu và chính quy hóa MLP |
| `fig_r1_pr_roc.png` | `Hình 6.1` (Mục 6.1) | Đường cong Precision–Recall và ROC trên tập kiểm tra cho 8 mô hình |
| `fig_r2_cost_curve.png` | `Hình 6.2` (Mục 6.2) | Đường chi phí theo ngưỡng $\tau$ và độ nhạy $c \in \{2; 5; 10\}$ EUR |
| `fig_r3_reliability.png` | `Hình 6.3` (Mục 6.3) | Biểu đồ độ tin cậy (Reliability Diagram, 6 bin đều) cho R3 |
| `fig_r4_label_fraction.png` | `Hình 6.4` (Mục 6.4) | Độ nhạy AP test của MLP theo tỉ lệ nhãn gian lận (5 seed) |

### Bảng số liệu (`results/tables/`)

| Tệp bảng/log | Số bảng & Mục báo cáo | Nội dung |
|--------------|-----------------------|----------|
| `split_summary.csv` | `Bảng 1.4` (Mục 1.4) | Thống kê chia tập `Train / Val / Test` (60/20/20 theo thời gian) |
| `eda_describe.csv`, `eda_outliers.csv` | `Bảng 1.2–1.3` (Mục 1.3) | Thống kê mô tả 8 biến và tỉ lệ ngoại lai IQR trên `train` |
| `data_prep.log` | `Bảng 1.1` / `Phụ lục D` | Nhật ký kiểm tra SHA-256, làm sạch, chống rò rỉ và chuẩn hóa |
| `b61_v_pca_verify.csv`, `b61_redundant_pairs.csv` | `Bảng 3.2` (Mục 3.1) | Phương sai `V1–V28` và top cặp đặc trưng tương quan |
| `b62_new_features.csv`, `b62_fisher_all.csv` | `Bảng 3.1, 3.3` (Mục 3.1–3.2) | Bảng xếp hạng Fisher 36 biến và 6 đặc trưng mới |
| `b63_pca_summary.csv`, `b63_pca_loadings_top10.csv` | `Bảng 3.4–3.5` (Mục 3.3) | Đối chứng PCA vs `sklearn` (`1,52e-14`) và loadings PC1–PC2 |
| `b64_feature_selection.csv`, `b65_feature_groups_compare.csv` | `Bảng 3.6` (Mục 3.4) | Chọn đặc trưng Fisher-15 vs L1-ISTA (22) và so sánh 5 nhóm trên `val` |
| `b31..b34*.csv` | `Bảng 4.1–4.4` (Mục 4.1–4.2) | Kết quả B3.1–B3.4: tốc độ hội tụ, $\kappa_H$, `grad_check`, đối chứng `sklearn` |
| `b42..b44*.csv` | `Bảng 4.5–4.7` (Mục 4.3–4.4) | Kiểm tra LP khả tách, đa hạt giống PLA/Pocket, bất biến $\eta$, so sánh Val 2D |
| `b52..b55*.csv` | `Bảng 5.1–5.5` (Chương 5) | `grad_check` MLP, bảng biến mất gradient, kiến trúc/khởi tạo, ablation chính quy hóa |
| `b7_hand_calc.txt`, `b7_hand_calc_detail.json` | `Bảng A.1–A.4` (Phụ lục A) | Đối chiếu tính tay đầy đủ B7.1–B7.3 trên 6 mẫu (`SEED=2037`) |
| `b91_test_summary.csv`, `b91_paired_test.csv` | `Bảng 6.1–6.2` (Mục 6.1) | Bảng tổng hợp TEST (CI 95%, P@k, R@k) và kiểm định Bootstrap/DeLong/McNemar |
| `r2_cost_threshold.csv`, `r3_imbalance_calibration.csv` | `Bảng 6.3–6.4` (Mục 6.2–6.3) | Bảng tối ưu chi phí R2 và hiệu chỉnh xác suất Brier/Dal Pozzolo R3 |
| `r4_pca_val_selection.csv`, `r4_pca_thresholds.csv`, `r4_label_fraction.csv` | `Bảng 6.5–6.7` (Mục 6.4) | Chọn $k$ & ngưỡng bất thường PCA trên `val` và đường cong nhãn R4 |
| `b92_error_10_samples.csv`, `b92_psi_drift.csv` | `Bảng 6.8–6.9` (Mục 6.5) | Phân tích 10 lỗi tiêu biểu (5 FP, 5 FN) và chỉ số trôi phân phối PSI |
