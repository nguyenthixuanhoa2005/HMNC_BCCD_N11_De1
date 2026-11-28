"""
features.py – Xây dựng đặc trưng mới, PCA và LDA tự cài đặt (Khối B6)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Sẽ triển khai đầy đủ trong Giai đoạn 2:
  - ≥5 đặc trưng mới (giờ trong ngày sin/cos, log1p(Amount), cờ ban đêm, Mahalanobis, mật độ cửa sổ)
  - Fisher score trước/sau (hiệp phương sai chia n-1 theo B7.3)
  - PCA tự cài bằng NumPy (SVD / trị riêng hiệp phương sai) + đối chứng sklearn
  - LDA Fisher 1 chiều tự cài + đối chứng
  - So sánh 4 nhóm đặc trưng
"""

SEED = 2037

if __name__ == '__main__':
    print("features.py – khung Giai đoạn 2 (SEED =", SEED, ")")
