"""
mlp.py – Mạng Neural nhiều lớp tự cài đặt bằng NumPy (Khối B5)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | SEED = 2037

Sẽ triển khai đầy đủ trong Giai đoạn 2:
  - Forward theo lô, BP1–BP4, mini-batch phân tầng
  - ≥2 hàm kích hoạt ẩn (ReLU, Tanh/LeakyReLU), tầng ra Sigmoid + BCE có trọng số
  - Gradient check sai phân trung tâm (float64, sai số ≤ 1e-6)
  - Đối chứng sklearn MLPClassifier
"""

SEED = 2037

if __name__ == '__main__':
    print("mlp.py – khung Giai đoạn 2 (SEED =", SEED, ")")
