"""
run_all.py – Chạy lại toàn bộ pipeline Đề 1 (tái lập mọi kết quả, Phụ lục D)
Nhóm 11 | SEED = 2037

Cách chạy:
    python run_all.py --seed 2037
"""

import argparse
import os
import subprocess
import sys
import time

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))


def run_step(label: str, script_rel_path: str):
    script_path = os.path.join(ROOT_DIR, script_rel_path)
    print(f"\n{'='*60}\n▶ {label}: {script_rel_path}\n{'='*60}")
    t0 = time.time()
    res = subprocess.run([sys.executable, '-u', script_path], cwd=ROOT_DIR)
    if res.returncode != 0:
        print(f"✗ Lỗi ở bước {label} (exit code {res.returncode})")
        sys.exit(res.returncode)
    print(f"✓ Hoàn tất {label} trong {time.time() - t0:.2f}s")


def main():
    parser = argparse.ArgumentParser(description='Chạy lại toàn bộ thực nghiệm Nhóm 11 – Đề 1')
    parser.add_argument('--seed', type=int, default=2037, help='Hạt giống ngẫu nhiên (mặc định 2037)')
    args = parser.parse_args()
    os.environ['SEED'] = str(args.seed)

    t_start = time.time()
    print(f"Bắt đầu run_all.py | Nhóm 11 | SEED = {args.seed}")

    run_step("B1.2 – Tải / kiểm tra dữ liệu", os.path.join("data", "download_data.py"))
    run_step("B1.3–B1.4 – EDA & chia dữ liệu", os.path.join("src", "data_prep.py"))
    run_step("B6 – Đặc trưng mới, PCA & LDA", os.path.join("src", "features.py"))
    run_step("B3–B4 – GD, Momentum, Adam & PLA/Pocket", os.path.join("src", "b3_b4_experiments.py"))
    run_step("B5 – MLP NumPy & đối chứng sklearn", os.path.join("src", "mlp.py"))
    run_step("B7 – Tính tay đối chiếu (Phụ lục A)", os.path.join("src", "hand_calc.py"))
    run_step("B8–B9 – R1–R4, Bootstrap CI & PSI", os.path.join("src", "evaluate.py"))

    print(f"\n✓ Toàn bộ pipeline hoàn tất trong {time.time() - t_start:.2f}s (≤ 60 phút)")


if __name__ == '__main__':
    main()
