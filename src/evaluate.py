"""
evaluate.py – Đánh giá mô hình, Bootstrap CI và Yêu cầu R1–R4 (Khối B8–B9)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Sẽ triển khai đầy đủ trong Giai đoạn 2:
  - R1: Đường Precision-Recall, ROC, AP, ROC-AUC, P/R@0.1%, 0.5%, 1%
  - R2: Chọn ngưỡng theo chi phí phụ thuộc Amount (c ∈ {2, 5, 10})
  - R3: So sánh train thuần vs resampling (chỉ resample trên train)
  - R4: Phân tích trôi dữ liệu / PSI giữa train, val, test
  - Bootstrap 95% CI trên tập test (chỉ dùng 1 lần ở cuối)
"""

SEED = 2037

if __name__ == '__main__':
    print("evaluate.py – khung Giai đoạn 2 (SEED =", SEED, ")")
