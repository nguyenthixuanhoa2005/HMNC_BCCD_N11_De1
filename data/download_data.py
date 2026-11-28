"""
download_data.py – Tải và kiểm tra bộ dữ liệu Đề 1 (Credit Card Fraud Detection)
Nhóm 11 | SEED = 2037

Hỗ trợ 2 cách:
  1. Nếu đã có data/creditcard.csv: kiểm tra kích thước & in mã băm SHA-256.
  2. Nếu chưa có: tự động tải từ OpenML (data_id=1597, không cần đăng nhập Kaggle)
     và lưu ra data/creditcard.csv.
"""

import hashlib
import os
import sys
import pandas as pd

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(DATA_DIR, 'creditcard.csv')


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    if os.path.isfile(CSV_PATH):
        size_mb = os.path.getsize(CSV_PATH) / (1024 ** 2)
        digest = sha256_file(CSV_PATH)
        print(f"Đã có tệp: {CSV_PATH}")
        print(f"Kích thước: {size_mb:.2f} MB")
        print(f"SHA-256   : {digest}")
        return

    print("Chưa thấy data/creditcard.csv. Đang tải từ OpenML (data_id=1597)...")
    try:
        from sklearn.datasets import fetch_openml
    except ImportError:
        print("Lỗi: chưa cài scikit-learn. Chạy: pip install -r requirements.txt")
        sys.exit(1)

    bunch = fetch_openml(data_id=1597, as_frame=True, parser='auto')
    df = bunch.frame.copy()
    if 'Class' in df.columns:
        df['Class'] = df['Class'].astype(int)
    df.to_csv(CSV_PATH, index=False)

    size_mb = os.path.getsize(CSV_PATH) / (1024 ** 2)
    digest = sha256_file(CSV_PATH)
    print(f"Đã lưu    : {CSV_PATH} ({len(df):,} dòng)")
    print(f"Kích thước: {size_mb:.2f} MB")
    print(f"SHA-256   : {digest}")


if __name__ == '__main__':
    main()
