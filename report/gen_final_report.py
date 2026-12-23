"""
gen_final_report.py – Sinh báo cáo chuyên đề Đề 1 hoàn chỉnh (Word OMML + chuẩn Bảng 3 & Phụ lục 1–5)
Nhóm 11 | SEED = 2037
Đầu ra: report/HMNC_BCCD_N11_De1.docx
"""

import os
import sys

REPORT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(REPORT_DIR)
sys.path.insert(0, REPORT_DIR)

from omml_helper import setup_document
from ch_front_and_theory import build_front_matter, build_ch1_and_ch2
from ch_experiments_body import build_ch3_to_conclusion
from ch_appendices import build_appendices


def main():
    doc = setup_document()
    build_front_matter(doc, ROOT_DIR)
    build_ch1_and_ch2(doc, ROOT_DIR)
    build_ch3_to_conclusion(doc, ROOT_DIR)
    build_appendices(doc, ROOT_DIR)

    out_docx = os.path.join(REPORT_DIR, 'HMNC_BCCD_N11_De1.docx')
    doc.save(out_docx)
    print(f"✓ Đã sinh báo cáo Word thành công: {out_docx}")


if __name__ == '__main__':
    main()
