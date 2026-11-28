"""
run_all.py – Chạy toàn bộ pipeline Đề 1 (tái lập kết quả, Phụ lục D)
Nhóm 11 | SEED = 2037

Cách chạy:
    python run_all.py --seed 2037
"""

import argparse
import subprocess
import sys
import time
import os

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))


def run_step(label: str, script_rel_path: str):
    script_path = os.path.join(ROOT_DIR, script_rel_path)
    print(f"\n{'='*60}\n▶ {label}: {script_rel_path}\n{'='*60}")
    t0 = time.time()
    res = subprocess.run([sys.executable, script_path], cwd=ROOT_DIR)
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

    # Giai đoạn 1 (đã hoàn thiện)
    run_step("Tải / kiểm tra dữ liệu", os.path.join("data", "download_data.py"))
    run_step("EDA & chia dữ liệu", os.path.join("src", "data_prep.py"))
    run_step("Kiểm thử GD / Logistic", os.path.join("src", "optim_linear.py"))
    run_step("Kiểm thử PLA / Pocket", os.path.join("src", "perceptron.py"))

    # Giai đoạn 2 (sẽ kích hoạt khi hoàn thiện các module B5–B8)
    print("\n[Giai đoạn 2] Các module features.py, mlp.py, evaluate.py, hand_calc.py đang ở khung chờ.")
    print(f"Tổng thời gian chạy: {time.time() - t_start:.2f}s")


if __name__ == '__main__':
    main()
