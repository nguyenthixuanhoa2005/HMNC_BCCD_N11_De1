"""
gen_final_report.py – Sinh Báo cáo Chuyên đề Cuối kỳ bản Word (.docx)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | G = 11 | SEED = 2037

Đọc trực tiếp 100% số liệu & hình ảnh từ results/tables/ và results/figures/.
Xuất ra: report/HMNC_BCCD_N11_De1.docx
"""

import os
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

REPORT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(REPORT_DIR)
FIG_DIR = os.path.join(ROOT_DIR, 'results', 'figures')
TAB_DIR = os.path.join(ROOT_DIR, 'results', 'tables')
OUT_DOCX = os.path.join(REPORT_DIR, 'HMNC_BCCD_N11_De1.docx')


def set_cell_bg(cell, hex_color: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), hex_color)
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:val'), 'clear')
    tcPr.append(shd)


def set_cell_margins(cell, top=45, bottom=45, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def fmt_run(run, size=11.5, bold=False, italic=False, color=None):
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return run


def add_h1(doc, text, page_break=True):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    fmt_run(p.add_run(text), size=14.0, bold=True, color='1F3864')
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    fmt_run(p.add_run(text), size=12.0, bold=True, color='2E75B6')
    return p


def add_p(doc, text, bold=False, italic=False, size=12.0, space_after=6.0, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.38
    fmt_run(p.add_run(text), size=size, bold=bold, italic=italic)
    return p


def add_formula(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    fmt_run(p.add_run(text), size=11.0, italic=True, color='1F3864')
    return p


def add_code_snippet(doc, title: str, code: str):
    add_p(doc, title, bold=True, size=9.5, space_after=1.5)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(code.strip())
    r.font.name = 'Consolas'
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor.from_string('1F3864')
    return p


def add_figure(doc, fname, caption, width_cm=15.0):
    fpath = os.path.join(FIG_DIR, fname)
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    if os.path.isfile(fpath):
        p_img.add_run().add_picture(fpath, width=Cm(width_cm))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(6)
    fmt_run(p_cap.add_run(caption), size=9.5, italic=True, color='333333')


def add_table(doc, headers, rows, col_widths=None, header_bg='1F3864'):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        c = tbl.rows[0].cells[j]
        c.text = ''
        set_cell_bg(c, header_bg)
        set_cell_margins(c)
        c.paragraphs[0].paragraph_format.space_after = Pt(0)
        fmt_run(c.paragraphs[0].add_run(h), size=9.5, bold=True, color='FFFFFF')
        if col_widths:
            c.width = Cm(col_widths[j])
    for i, rdata in enumerate(rows):
        bg = 'F2F6FA' if i % 2 == 1 else 'FFFFFF'
        for j, val in enumerate(rdata):
            c = tbl.rows[i + 1].cells[j]
            c.text = ''
            set_cell_bg(c, bg)
            set_cell_margins(c)
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            fmt_run(c.paragraphs[0].add_run(str(val)), size=9.2)
            if col_widths:
                c.width = Cm(col_widths[j])
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)
    return tbl


def df_to_table(doc, df: pd.DataFrame, caption: str, col_widths=None):
    add_p(doc, caption, bold=True, size=10.0, space_after=2.0)
    headers = list(df.columns)
    rows = [[str(v) for v in row] for row in df.to_numpy()]
    add_table(doc, headers, rows, col_widths=col_widths)


def main():
    # Nạp toàn bộ bảng kết quả thật
    split_df = pd.read_csv(os.path.join(TAB_DIR, 'split_summary.csv'))
    eda_df = pd.read_csv(os.path.join(TAB_DIR, 'eda_describe.csv'))
    b62_df = pd.read_csv(os.path.join(TAB_DIR, 'b62_new_features.csv'))
    b63_df = pd.read_csv(os.path.join(TAB_DIR, 'b63_pca_summary.csv'))
    b63_load = pd.read_csv(os.path.join(TAB_DIR, 'b63_pca_loadings_top10.csv'))
    b64_df = pd.read_csv(os.path.join(TAB_DIR, 'b64_feature_selection.csv'))
    b65_df = pd.read_csv(os.path.join(TAB_DIR, 'b65_feature_groups_compare.csv'))
    b32_df = pd.read_csv(os.path.join(TAB_DIR, 'b32_gd_variants.csv'))
    b33_df = pd.read_csv(os.path.join(TAB_DIR, 'b33_lr_experiment.csv'))
    b34_df = pd.read_csv(os.path.join(TAB_DIR, 'b34_sklearn_compare.csv'))
    b43_df = pd.read_csv(os.path.join(TAB_DIR, 'b43_perceptron_multiseed.csv'))
    b52_df = pd.read_csv(os.path.join(TAB_DIR, 'b52_mlp_grad_check.csv'))
    b53_df = pd.read_csv(os.path.join(TAB_DIR, 'b53_mlp_arch_init.csv'))
    b54_df = pd.read_csv(os.path.join(TAB_DIR, 'b54_b55_mlp_opt_sklearn.csv'))
    r2_df = pd.read_csv(os.path.join(TAB_DIR, 'r2_cost_threshold.csv'))
    r3_df = pd.read_csv(os.path.join(TAB_DIR, 'r3_imbalance_calibration.csv'))
    r4_df = pd.read_csv(os.path.join(TAB_DIR, 'r4_label_fraction.csv'))
    b91_df = pd.read_csv(os.path.join(TAB_DIR, 'b91_test_summary.csv'))
    pair_df = pd.read_csv(os.path.join(TAB_DIR, 'b91_paired_test.csv'))
    err_df = pd.read_csv(os.path.join(TAB_DIR, 'b92_error_10_samples.csv'))
    psi_df = pd.read_csv(os.path.join(TAB_DIR, 'b92_psi_drift.csv'))
    with open(os.path.join(TAB_DIR, 'b7_hand_calc.txt'), 'r', encoding='utf-8') as f:
        b7_text = f.read()

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Cm(2.5)
        sec.bottom_margin = Cm(2.5)
        sec.left_margin = Cm(3.0)
        sec.right_margin = Cm(2.0)

    # ── TRANG BÌA (Phụ lục 1) ────────────────────────────────────────────────
    p_cov = doc.add_paragraph()
    p_cov.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt_run(p_cov.add_run('TRƯỜNG ĐẠI HỌC ĐIỆN LỰC\nKHOA CÔNG NGHỆ THÔNG TIN\n\n\n'), size=13, bold=True)
    fmt_run(p_cov.add_run('BÁO CÁO CHUYÊN ĐỀ\nHỌC PHẦN: HỌC MÁY NÂNG CAO (004295)\n\n'), size=16, bold=True, color='1F3864')
    fmt_run(p_cov.add_run('ĐỀ SỐ 1: PHÁT HIỆN GIAO DỊCH GIAN LẬN THẺ TÍN DỤNG\n\n\n'), size=14, bold=True, color='2E75B6')

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_meta.paragraph_format.left_indent = Cm(2.0)
    fmt_run(p_meta.add_run(
        'Giảng viên hướng dẫn: ………………………………………\n'
        'Lớp học phần: ………………… – Mã nhóm G = 11 – SEED = 2037\n'
        'Sinh viên thực hiện (họ và tên – mã sinh viên):\n'
        '  1. …………………………………………………… – ………………\n'
        '  2. …………………………………………………… – ………………\n'
        '  3. …………………………………………………… – ………………\n'
        '  4. …………………………………………………… – ………………\n\n\n'
    ), size=12)

    p_yr = doc.add_paragraph()
    p_yr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt_run(p_yr.add_run('Hà Nội, tháng 12 năm 2026'), size=12, bold=True)

    # ── LỜI CAM ĐOAN & BẢNG KÝ HIỆU ───────────────────────────────────────────
    add_h1(doc, 'LỜI CAM ĐOAN VÀ BẢNG KÝ HIỆU QUY ƯỚC')
    add_p(doc,
        'Nhóm 11 cam kết toàn bộ mã nguồn tự cài đặt bằng NumPy (Gradient Descent, Perceptron/Pocket, MLP, PCA, LDA), '
        'tính toán đối chiếu bằng tay và phân tích số liệu trong báo cáo này đều do nhóm thực hiện trung thực, có thể '
        'tái lập hoàn toàn qua lệnh python run_all.py --seed 2037. Mọi hỗ trợ từ công cụ AI đều được khai báo tại Phụ lục C.')
    add_table(
        doc,
        ['Ký hiệu', 'Ý nghĩa', 'Quy ước sử dụng trong báo cáo và mã nguồn'],
        [
            ['x̃ = (x, 1)', 'Véc-tơ đặc trưng mở rộng', 'Thêm 1 vào cuối (khớp đề bài, lưu ý khác quy ước (1, x) trên slide)'],
            ['w̃ = (w, b)', 'Véc-tơ trọng số mở rộng', 'b ở cuối; chính quy hóa L2 chỉ phạt w, không phạt b'],
            ['SEED = 2037', 'Hạt giống ngẫu nhiên', 'SEED = 2026 + G (với G = 11) cho mọi phép ngẫu nhiên'],
            ['AP', 'Average Precision', 'Chỉ số đánh giá chính (diện tích dưới đường Precision–Recall)'],
            ['wc_i', 'Trọng số lớp mẫu i', 'w_1 = N_0/N_1 cho gian lận (1), w_0 = 1 cho hợp lệ (0)'],
        ],
        col_widths=[3.0, 4.5, 9.0]
    )

    # ── CHƯƠNG 1: TỔNG QUAN BÀI TOÁN VÀ DỮ LIỆU ────────────────────────────────
    add_h1(doc, 'CHƯƠNG 1. TỔNG QUAN BÀI TOÁN VÀ DỮ LIỆU')

    add_h2(doc, '1.1. Bối cảnh nghiệp vụ, phát biểu bài toán và chỉ số đánh giá (B1.1)')
    add_p(doc,
        'Trong hệ thống thanh toán thẻ tín dụng, luồng xử lý diễn ra qua các bên liên quan: chủ thẻ quẹt thẻ tại đơn vị chấp nhận thẻ '
        '→ yêu cầu ủy quyền gửi về ngân hàng phát hành → mô hình học máy chấm điểm rủi ro p(y=1|x) gần như tức thời → hệ thống ra quyết định '
        '(chấp nhận, từ chối, hoặc đẩy vào hàng đợi xác minh) → bộ phận kiểm soát gian lận xử lý top-K giao dịch điểm cao nhất → phản hồi xác nhận '
        'từ chủ thẻ quay lại làm nhãn huấn luyện. Do nhân lực kiểm soát hữu hạn (chỉ đủ xác minh khoảng 0,1%–1% giao dịch), bài toán thực chất là '
        'bài toán xếp hạng rủi ro dưới điều kiện mất cân bằng cực mạnh.')
    add_p(doc,
        'Chi phí sai lầm không đối xứng mạnh: bỏ sót một giao dịch gian lận (False Negative – FN) làm ngân hàng mất khoản tiền xấp xỉ '
        'giá trị Amount của giao dịch đó (ví dụ trong tập kiểm tra có giao dịch gian lận bị bỏ sót trị giá 1.096,99 EUR); ngược lại, cảnh báo nhầm '
        'một giao dịch hợp lệ (False Positive – FP) chỉ tốn chi phí xác minh cố định c (c ∈ {2; 5; 10} EUR) và gây phiền nhẹ cho chủ thẻ. '
        'Vì tập dữ liệu gốc chỉ có 492/284.807 = 0,1727% gian lận, một mô hình tầm thường luôn đoán "hợp lệ" đã đạt accuracy '
        'xấp xỉ 99,83% (1 − 492/284.807) nhưng bỏ sót 100% gian lận. Do đó, nhóm không dùng accuracy mà chọn Average Precision (AP) làm chỉ số chính, '
        'kèm các chỉ số phụ ROC-AUC, Precision/Recall tại top 0,1%, 0,5%, 1% và tổng chi phí nghiệp vụ.')

    add_h2(doc, '1.2. Nguồn dữ liệu và từ điển biến (B1.2)')
    add_p(doc,
        'Bộ dữ liệu Credit Card Fraud Detection do Nhóm Học máy ULB (Đại học Tự do Bruxelles) và Worldline công bố [4], '
        'cấp phép theo Database Contents License (DbCL) v1.0. Nhóm tải dữ liệu qua OpenML ID 1597 (tương đương Kaggle) vào ngày '
        '28/11/2026 qua script data/download_data.py; kích thước tệp creditcard.csv là 143,84 MB, mã băm SHA-256: '
        '76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89. Tập gốc gồm 284.807 giao dịch trong 48 giờ, không có giá trị thiếu.')
    add_table(
        doc,
        ['Tên biến', 'Ý nghĩa', 'Đơn vị', 'Kiểu & Thang đo', 'Phạm vi / Ghi chú'],
        [
            ['Time', 'Thời gian từ giao dịch đầu tiên', 'Giây', 'Số thực, Tỉ lệ', '0 – 172.792 (≈ 48 giờ)'],
            ['V1 – V28', '28 thành phần chính PCA ẩn danh', '–', 'Số thực, Khoảng', 'Đã qua PCA từ Worldline'],
            ['Amount', 'Số tiền giao dịch', 'EUR', 'Số thực, Tỉ lệ', '0,00 – 25.691,16 (TB 88,47; TV 22,00)'],
            ['Class', 'Nhãn giao dịch', '–', 'Nhị phân, Định danh', '0 = Hợp lệ (99,83%); 1 = Gian lận (0,17%)'],
        ],
        col_widths=[2.2, 4.4, 1.5, 3.2, 5.1]
    )

    add_h2(doc, '1.3. Khám phá dữ liệu (EDA – B1.3)')
    df_to_table(doc, eda_df.round(3), 'Bảng 1.0: Thống kê mô tả các biến tiêu biểu sau lọc trùng (nguồn: src/data_prep.py).',
                col_widths=[1.8, 2.2, 2.2, 1.9, 1.9, 1.9, 1.9, 1.8])
    add_figure(doc, 'fig1_class_distribution.png', 'Hình 1.1: Phân phối nhãn mất cân bằng nghiêm trọng (0,1667% sau lọc trùng). Nguồn: src/data_prep.py.')
    add_figure(doc, 'fig2_amount_by_class.png', 'Hình 1.2: Phân phối Amount theo nhãn trên thang log. Nguồn: src/data_prep.py.')
    add_figure(doc, 'fig3_time_of_day.png', 'Hình 1.3: Mật độ giao dịch theo giờ (Time mod 86400). Nguồn: src/data_prep.py.')
    add_figure(doc, 'fig4_fisher_scores.png', 'Hình 1.4: Top-15 đặc trưng gốc theo Fisher score (fit chỉ trên train). Nguồn: src/data_prep.py.')
    add_figure(doc, 'fig5_correlation_heatmap.png', 'Hình 1.5: Ma trận tương quan V1–V14 trên tập train (|r| TB = 0,0357). Nguồn: src/data_prep.py.')
    add_p(doc,
        'Nhận xét định lượng: (1) Hình 1.1 cho thấy tỉ lệ gian lận sau lọc trùng chỉ đạt 0,1667% (AP ngẫu nhiên ≈ 0,0017). '
        '(2) Hình 1.2 cho thấy Amount lệch phải rất mạnh (trung bình 88,47; trung vị hợp lệ 22,00; trung vị gian lận 9,82; max 25.691,16), '
        'do đó cần biến đổi log(1+Amount) và chuẩn hóa z-score. (3) Hình 1.3 cho thấy 24,3% giao dịch gian lận tập trung trong khung '
        '0–6h (giả định mốc 0 giờ ứng với nửa đêm khi mật độ hợp lệ chạm đáy). (4) Hình 1.4 (tính chỉ trên tập train để chống rò rỉ) '
        'cho thấy V17 (93,34), V14 (62,16) và V12 (40,83) có khả năng phân biệt lớp mạnh nhất. (5) Ngoài ra, nhóm phát hiện 1.081 dòng '
        'trùng lặp hoàn toàn (19 gian lận, 1.062 hợp lệ) và loại bỏ toàn bộ trước khi chia tập để tránh trùng mẫu giữa train/val/test.')

    add_h2(doc, '1.4. Tiền xử lý và chia dữ liệu theo thời gian (B1.4)')
    add_p(doc,
        'Sau khi lọc 1.081 dòng trùng lặp (còn 283.726 dòng, 473 gian lận), dữ liệu được sắp xếp tăng dần theo Time và chia theo '
        'tỉ lệ 60% / 20% / 20% không xáo trộn. Mọi phép chuẩn hóa z-score, tính toán thống kê đặc trưng, PCA và LDA đều chỉ fit trên '
        'tập train (ví dụ log_amount trên train có mean=3,1436; std=1,6567). Kiểm tra assert xác nhận 0 dòng giao nhau giữa các tập.')
    df_to_table(doc, split_df, 'Bảng 1.1: Thống kê kích thước và tỉ lệ gian lận của từng tập (nguồn: src/data_prep.py).',
                col_widths=[2.8, 2.5, 2.5, 2.8, 2.9, 2.9])

    # ── CHƯƠNG 2: CƠ SỞ LÝ THUYẾT ──────────────────────────────────────────────
    add_h1(doc, 'CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ SUY DẪN TOÁN HỌC')

    add_h2(doc, '2.1. Tối ưu Gradient Descent (B2.1)')
    add_p(doc,
        'Gradient Descent (GD) tìm cực tiểu hàm mất mát khả vi J(w̃) bằng bước cập nhật lặp ngược hướng gradient [2, tr. 158–173; 3, ch. 9]: '
        'w̃^(t+1) = w̃^(t) − η∇J(w̃^(t)). Batch GD tính gradient trên toàn bộ N mẫu nên đường đi mượt và ổn định nhưng tốn chi phí mỗi bước; '
        'Stochastic GD (SGD) cập nhật trên từng mẫu đơn lẻ nên nhanh nhưng dao động mạnh; Mini-batch GD cân bằng hai thái cực với kích thước lô B.')
    add_formula(doc, 'v^(t+1) = γ·v^(t) + η·∇J(w̃^(t)),    w̃^(t+1) = w̃^(t) − v^(t+1)')
    add_p(doc,
        'Momentum tích lũy vận tốc v với hệ số suy giảm γ ∈ [0, 1) giúp giảm dao động theo phương độ cong lớn và tăng tốc qua vùng bằng phẳng. '
        'Thuật toán Adam kết hợp ước lượng mô-men bậc nhất (trung bình gradient) và bậc hai (phương sai gradient) để tự điều chỉnh tốc độ học '
        'cho từng tham số. Theo lý thuyết tối ưu lồi [3, ch. 9], số điều kiện κ = λ_max / λ_min của ma trận Hessian quyết định tốc độ hội tụ: '
        'khi thang đo giữa các biến chênh lệch lớn, κ rất cao khiến GD dao động hoặc phải dùng η cực nhỏ; chuẩn hóa z-score thu hẹp κ đáng kể.')

    add_h2(doc, '2.2. Thuật toán học Perceptron: PLA và Pocket (B2.1)')
    add_p(doc,
        'Perceptron phân lớp nhị phân với nhãn y ∈ {−1, +1} qua hàm g(x̃) = sign(w̃ᵀx̃) [2, tr. 175–183], trong đó mẫu có y_i·(w̃ᵀx̃_i) ≤ 0 bị coi là sai '
        '(kể cả khi nằm đúng trên siêu phẳng w̃ᵀx̃_i = 0). Hàm tiêu chuẩn Perceptron J_P(w̃) = ∑_{i ∈ M} (−y_i·w̃ᵀx̃_i) chỉ cộng tổng khoảng cách của '
        'tập mẫu sai M, hoàn toàn không phạt các điểm đã phân loại đúng dù nằm sát biên.')
    add_formula(doc, 'Cập nhật PLA:  w̃^(t+1) = w̃^(t) + y_i · x̃_i   (với y_i · (w̃^(t)ᵀ x̃_i) ≤ 0)')
    add_p(doc,
        'Khi dữ liệu tuyến tính khả tách, định lý hội tụ Perceptron bảo đảm PLA dừng sau hữu hạn bước; ngược lại khi dữ liệu có nhiễu hoặc chồng lấn, '
        'PLA dao động vô hạn và dễ bị lớp đa số chi phối. Thuật toán Pocket khắc phục bằng cách luôn giữ lại bộ trọng số w̃_best đạt số lỗi nhỏ nhất '
        'trên tập huấn luyện qua các lần cập nhật.')

    add_h2(doc, '2.3. Mạng neural nhiều lớp (MLP) và lan truyền ngược (B2.1)')
    add_p(doc,
        'MLP gồm nhiều tầng biến đổi tuyến tính Z^(l) = A^(l−1)W^(l) + b^(l) kết hợp hàm kích hoạt phi tuyến A^(l) = σ_l(Z^(l)) (ReLU, tanh, sigmoid) '
        'để biểu diễn biên quyết định phi tuyến phức tạp mà mô hình tuyến tính không tách được (như bài toán XOR) [1, tr. 115–146; 2, tr. 214–232]. '
        'Thuật toán lan truyền ngược (Backpropagation) tính gradient chính xác dựa trên 4 phương trình cơ bản theo sai số δ^(l) = ∂J/∂Z^(l):')
    add_formula(doc, 'BP1: δ^(L) = (wc ⊙ (A^(L) − y)) / N;    BP2: δ^(l−1) = (δ^(l) W^(l)ᵀ) ⊙ σ\'(Z^(l−1))')
    add_formula(doc, 'BP3: ∂J/∂W^(l) = A^(l−1)ᵀ δ^(l) + λW^(l);    BP4: ∂J/∂b^(l) = ∑ δ^(l)')
    add_p(doc,
        'Với mạng nhiều tầng, khởi tạo toàn bộ trọng số bằng 0 hoặc hằng số gây ra hiện tượng đối xứng (symmetry breaking failure): mọi nơ-ron trong cùng '
        'tầng nhận gradient hệt nhau và không thể học các đặc trưng khác nhau. Ngoài ra, hàm sigmoid có đạo hàm tối đa 0,25 nên dễ bị bão hòa và triệt tiêu '
        'gradient ở các tầng sâu; khởi tạo Xavier (σ² = 1/n_in) cho tanh/sigmoid và khởi tạo He (σ² = 2/n_in) cho ReLU giúp ổn định phương sai lan truyền.')

    add_h2(doc, '2.4. Xây dựng đặc trưng, giảm chiều PCA và LDA (B2.1)')
    add_p(doc,
        'Xây dựng đặc trưng nghiệp vụ giúp đưa tri thức miền vào mô hình [1, tr. 88–99, 521–567]. PCA không giám sát tìm các trục trực giao '
        'cực đại hóa phương sai (trị riêng của ma trận hiệp phương sai), trong khi Fisher LDA có giám sát tìm hướng chiếu w ∝ S_W⁻¹(m_1 − m_0) '
        'cực đại hóa tỉ số phân tán giữa các lớp trên phân tán nội lớp. Khi số chiều tăng quá mức so với số mẫu lớp thiểu số, mô hình dễ gặp hiện '
        'tượng Hughes làm hiệu năng kiểm định suy giảm.')

    add_h2(doc, '2.5. Chỉ số đánh giá và hiệu chỉnh xác suất (B2.1)')
    add_p(doc,
        'Trên dữ liệu mất cân bằng, đường Precision–Recall và AP phản ánh đúng chất lượng phát hiện lớp dương hơn ROC-AUC. Khi áp dụng lấy mẫu dưới '
        '(undersampling) lớp hợp lệ với tỉ lệ giữ lại β, xác suất dự báo p_s bị lệch lên so với xác suất hậu nghiệm thực và được hiệu chỉnh theo '
        'công thức của Dal Pozzolo và cộng sự [4]: p = β·p_s / (β·p_s − p_s + 1).')

    add_h2(doc, '2.6. Suy dẫn gradient của BCE có trọng số lớp + L2 (B2.2)')
    add_p(doc,
        'Với véc-tơ mở rộng x̃_i = (x_i, 1), w̃ = (w, b) và dự báo ŷ_i = σ(z_i) = 1/(1 + e⁻ᶻⁱ) trong đó z_i = w̃ᵀx̃_i, hàm mất mát BCE có trọng số '
        'lớp wc_i và chính quy hóa L2 (không phạt bias b) là:')
    add_formula(doc, 'J(w̃) = −(1/N) ∑ᵢ₌₁ᴺ wc_i · [ y_i ln ŷ_i + (1 − y_i) ln(1 − ŷ_i) ] + (λ/2) ‖w‖²')
    add_p(doc,
        'Ta có đạo hàm σ\'(z_i) = ŷ_i(1 − ŷ_i). Lấy đạo hàm riêng từng phần tử hạng tử mất mát i theo z_i:')
    add_formula(doc, '∂ℓ_i / ∂z_i = −wc_i · [ y_i / ŷ_i − (1 − y_i) / (1 − ŷ_i) ] · ŷ_i(1 − ŷ_i) = wc_i · (ŷ_i − y_i)')
    add_p(doc,
        'Áp dụng quy tắc dây chuyền với ∂z_i / ∂w̃ = x̃_i và đạo hàm thành phần L2 (chỉ tác động lên w, bằng 0 tại vị trí b), ta thu được '
        'công thức gradient khớp hoàn toàn với hàm bce_weighted_grad() trong src/optim_linear.py:')
    add_formula(doc, '∇_{w̃} J(w̃) = (1/N) ∑ᵢ₌₁ᴺ wc_i (ŷ_i − y_i) x̃_i + λ · (w, 0)ᵀ')

    # ── CHƯƠNG 3: ĐẶC TRƯNG VÀ GIẢM CHIỀU (B6) ────────────────────────────────
    add_h1(doc, 'CHƯƠNG 3. XÂY DỰNG ĐẶC TRƯNG VÀ GIẢM CHIỀU')

    add_h2(doc, '3.1. Phân tích đặc trưng gốc và kiểm chứng V1–V28 (B6.1)')
    add_p(doc,
        'Các biến V1–V28 có thang đo khoảng, còn Amount và Time có thang đo tỉ lệ với đơn vị hoàn toàn khác biệt. Kiểm chứng trên tập train '
        'cho thấy trị tuyệt đối trung bình của V1–V28 đều nhỏ (< 0,50), tương quan ngoài đường chéo trung bình |r| = 0,0293 ≈ 0 và phương sai '
        'giảm dần từ V1 đến V28 (Hình 3.1), xác nhận V1–V28 đúng là các thành phần chính PCA do Worldline tạo ra. '
        'Về ý nghĩa phân biệt, 3 đặc trưng gốc mạnh nhất là V17 (Fisher=93,34), V14 (62,16) và V12 (40,83) — đều có giá trị âm sâu ở giao dịch '
        'gian lận; ngược lại, 3 đặc trưng yếu nhất là V25, V24 và Amount gốc (Fisher < 0,1) do phân phối chồng lấn hoặc bị ngoại lai kéo lệch.')
    add_figure(doc, 'fig_b61_v_variance.png', 'Hình 3.1: Phương sai giảm dần của V1–V28 trên tập train (B6.1). Nguồn: src/features.py.')

    add_h2(doc, '3.2. Xây dựng 6 đặc trưng mới (B6.2)')
    add_p(doc,
        'Nhóm xây dựng 6 đặc trưng nghiệp vụ mới (tất cả thống kê đều fit chỉ trên tập train, mật độ thời gian chỉ đếm quá khứ). Đáng chú ý, '
        'khoảng cách Mahalanobis đến tâm lớp hợp lệ (mahalanobis_legit) đạt Fisher score = 171,1020, vượt qua mọi biến V1–V28 đơn lẻ.')
    df_to_table(doc, b62_df, 'Bảng 3.1: Danh sách 6 đặc trưng mới và Fisher score trên tập train (nguồn: src/features.py).',
                col_widths=[3.2, 5.2, 6.0, 2.2])

    add_h2(doc, '3.3. PCA và LDA tự cài đặt bằng NumPy (B6.3–B6.4)')
    add_p(doc,
        'MyPCA tự cài bằng phân rã trị riêng trên 34 đặc trưng đã chuẩn hóa khớp trị riêng của sklearn.decomposition.PCA đến 1,43×10⁻¹⁴ ≤ 10⁻⁶. '
        'Chọn k = 26 giữ lại 90% phương sai (k = 29 giữ 95%). Biểu đồ phương sai giải thích (Hình 3.2) và chiếu Fisher LDA 1D (Hình 3.3, đạt '
        'AP_val = 0,7623) minh họa rõ khả năng tách lớp. Phương pháp chọn đặc trưng lọc (Fisher top-15) và nhúng (Logistic L1 giữ 34 biến) '
        'được thực hiện hoàn toàn trên tập train.')
    add_figure(doc, 'fig_b63_pca_variance.png', 'Hình 3.2: Phương sai giải thích và tích lũy của PCA tự cài (B6.3). Nguồn: src/features.py.')
    df_to_table(doc, b63_df, 'Bảng 3.2: Phương sai tích lũy và sai số tái tạo trên val theo k (nguồn: src/features.py).',
                col_widths=[1.8, 4.2, 4.2, 6.2])
    df_to_table(doc, b63_load.head(6), 'Bảng 3.3: Top-6 hệ số tải (loadings) lớn nhất của PC1 và PC2 (nguồn: src/features.py).',
                col_widths=[4.0, 4.0, 4.0, 4.4])
    df_to_table(doc, b64_df, 'Bảng 3.3b: Danh sách đặc trưng được giữ lại theo 2 họ Lọc (Fisher) và Nhúng (L1) (nguồn: src/features.py).',
                col_widths=[3.6, 2.4, 10.4])
    add_figure(doc, 'fig_b64_lda_projection.png', 'Hình 3.3: Phân phối chiếu Fisher LDA 1 chiều trên val (B6.4). Nguồn: src/features.py.')
    add_code_snippet(doc, 'Đoạn mã 3.2: Trích cài đặt Fisher LDA hai lớp tự viết (src/features.py):',
"""class MyLDA:
    def fit(self, X, y):
        X0, X1 = X[y == 0], X[y == 1]
        self.m0_, self.m1_ = X0.mean(axis=0), X1.mean(axis=0)
        SW = (X0 - self.m0_).T @ (X0 - self.m0_) + (X1 - self.m1_).T @ (X1 - self.m1_)
        SW += self.reg * np.eye(X.shape[1])
        w = np.linalg.solve(SW, self.m1_ - self.m0_)
        self.w_ = w / (np.linalg.norm(w) + 1e-12)""")

    add_h2(doc, '3.4. So sánh 4 nhóm đặc trưng và hiện tượng Hughes (B6.5)')
    df_to_table(doc, b65_df, 'Bảng 3.4: So sánh 4 nhóm đặc trưng trên cùng tập val (TB ± SD Bootstrap) (nguồn: src/features.py).',
                col_widths=[5.2, 2.2, 4.5, 4.5])
    add_p(doc,
        'Nhận xét: Khi rút gọn xuống 15 đặc trưng (Fisher-15), AP của Logistic giảm mạnh từ 0,7727 ± 0,0542 xuống 0,6578 ± 0,0583 '
        'do loại bỏ các thành phần trực giao còn lại vẫn chứa tín hiệu gian lận tinh vi (tương tự tác động mất thông tin trong hiện tượng Hughes). '
        'PCA (k=26) giữ được 0,7624 ± 0,0600 vì V1–V28 vốn đã trực giao sẵn.')
    add_code_snippet(doc, 'Đoạn mã 3.1: Trích cài đặt PCA tự viết bằng NumPy (src/features.py):',
"""class MyPCA:
    def fit(self, X):
        self.mean_ = X.mean(axis=0)
        Xc = X - self.mean_
        cov = (Xc.T @ Xc) / (len(X) - 1)
        eigvals, eigvecs = np.linalg.eigh(cov)
        idx = np.argsort(eigvals)[::-1]
        self.components_ = eigvecs[:, idx[:self.n_components]].T""")

    # ── CHƯƠNG 4: MÔ HÌNH TUYẾN TÍNH (B3 & B4) ────────────────────────────────
    add_h1(doc, 'CHƯƠNG 4. MÔ HÌNH TUYẾN TÍNH: TỐI ƯU GD VÀ PERCEPTRON')

    add_h2(doc, '4.1. Gradient Check, biến thể GD và đối chứng sklearn (B3.1, B3.2, B3.4)')
    add_p(doc,
        'Kiểm tra đạo hàm bằng sai phân trung tâm trên float64 đạt sai số tương đối 1,31×10⁻¹⁰ ≤ 10⁻⁶. Cùng khởi tạo và η=0,05 qua 120 bước '
        'cập nhật (Hình 4.1), Adam tự cài đạt loss thấp nhất (0,3073) và AP_val cao nhất (0,7253), vượt Momentum (0,6261) và Mini-batch GD (0,5731). '
        'Khi chạy Batch Momentum đủ 400 bước với η=0,02 (B3.4), mô hình Logistic tự cài đạt AP_val = 0,7737, chỉ chênh 0,0051 so với đối chứng '
        'sklearn (0,7686) cùng hệ số C = 1/(λN) (chênh lệch nhỏ do sklearn dùng L-BFGS bậc hai hội tụ sâu hơn ở vùng phẳng).')
    add_figure(doc, 'fig_b32_gd_momentum_adam.png', 'Hình 4.1: So sánh Mini-batch GD, Momentum và Adam tự cài (B3.2). Nguồn: src/b3_b4_experiments.py.')
    df_to_table(doc, b32_df, 'Bảng 4.1: Kết quả so sánh GD, Momentum và Adam cùng khởi tạo (nguồn: src/b3_b4_experiments.py).',
                col_widths=[4.6, 4.2, 3.8, 3.8])
    df_to_table(doc, b34_df, 'Bảng 4.2: Đối chứng Logistic tự cài với sklearn cùng hệ số L2 (nguồn: src/b3_b4_experiments.py).',
                col_widths=[5.6, 3.6, 3.6, 3.6])

    add_h2(doc, '4.2. Ảnh hưởng tốc độ học η và chuẩn hóa z-score (B3.3)')
    add_figure(doc, 'fig_b33_lr_zscore.png', 'Hình 4.2: Đường mất mát theo tốc độ học η ∈ {10⁻³, 10⁻², 10⁻¹, 1} (B3.3). Nguồn: src/b3_b4_experiments.py.')
    df_to_table(doc, b33_df, 'Bảng 4.3: Ảnh hưởng của η và số điều kiện κ trước/sau z-score (nguồn: src/b3_b4_experiments.py).',
                col_widths=[1.6, 2.2, 2.2, 2.0, 3.4, 2.5, 2.5])
    add_p(doc,
        'Nhận xét: Trước chuẩn hóa z-score, chênh lệch thang đo giữa Amount (đến 25.691) và V1–V28 làm số điều kiện κ_raw = 1,27×10⁶, '
        'gây mất ổn định số học (ngay cả ở η=10⁻⁴ hàm mất mát vẫn cao tới 1,2850 và AP_val chỉ đạt 0,4139). Chuẩn hóa z-score đưa κ xuống còn 582,10 '
        '(giảm hơn 2.100 lần). Khi đã chuẩn hóa, η = 10⁻³ hội tụ chậm (loss 0,8474 sau 100 bước), η = 10⁻² đạt cân bằng tối ưu (AP_val = 0,7713), '
        'còn η = 1,0 vượt quá giới hạn bước 2/L khiến hàm mất mát dao động mạnh.')
    add_code_snippet(doc, 'Đoạn mã 4.0: Tính gradient BCE có trọng số lớp + L2 không phạt bias (src/optim_linear.py):',
"""def bce_weighted_grad(w, X_tilde, y, lam, class_weight):
    yhat = np.clip(sigmoid(X_tilde @ w), 1e-15, 1 - 1e-15)
    sample_w = np.where(y == 1, class_weight[1], class_weight[0])
    grad = (X_tilde.T @ (sample_w * (yhat - y))) / len(y)
    reg = lam * w.copy(); reg[-1] = 0.0  # không phạt bias
    return grad + reg""")

    add_h2(doc, '4.3. Perceptron (PLA, Pocket), khả tách LP và vùng quyết định 2D (B4.1–B4.4)')
    add_p(doc,
        'Kiểm tra khả tách tuyến tính bằng bài toán LP khả thi (scipy.optimize.linprog) trả về infeasible (separable = False). '
        'Do dữ liệu không khả tách và bị lớp đa số (99,8%) chi phối, PLA không hội tụ (215,2 ± 10,8 lỗi khi xáo trộn, 176 lỗi khi duyệt tuần tự), '
        'trong khi không chuẩn hóa (raw) làm lỗi tăng vọt lên 391 do biên độ Amount lớn chi phối bước cập nhật. Pocket lưu nghiệm ít lỗi nhất '
        '(208,8 ± 35,1 lỗi). Kiểm chứng bất biến theo η khi w̃₀ = 0 cho sai khác chuẩn hóa = 1,99×10⁻¹¹ ≈ 0.')
    add_figure(doc, 'fig_b43_pla_pocket_errors.png', 'Hình 4.3: Số lỗi theo epoch của PLA và Pocket (SEED=2037) (B4.3). Nguồn: src/b3_b4_experiments.py.')
    df_to_table(doc, b43_df, 'Bảng 4.4: So sánh PLA/Pocket theo chuẩn hóa, thứ tự duyệt qua 5 seed và bất biến η (nguồn: src/b3_b4_experiments.py).',
                col_widths=[5.4, 4.2, 6.8])
    add_code_snippet(doc, 'Đoạn mã 4.1: Lan truyền ngược BP1–BP4 tự cài bằng NumPy (src/mlp.py):',
"""dZ = (sw * (cache[f'A{L}'] - y)) / n
for l in range(L, 0, -1):
    grads[f'W{l}'] = (cache[f'A{l-1}'].T @ dZ) + self.lam * p[f'W{l}']
    grads[f'b{l}'] = np.sum(dZ, axis=0, keepdims=True)
    if l > 1:
        dZ = (dZ @ p[f'W{l}'].T) * _act_backward(cache[f'Z{l-1}'], cache[f'A{l-1}'], self.activation)""")
    add_figure(doc, 'fig_b44_decision_boundary_2d.png', 'Hình 4.4: Vùng quyết định 2D trên (V17, V14) cho Pocket, Logistic và MLP (B4.4). Nguồn: src/b3_b4_experiments.py.')
    add_p(doc,
        'Giải thích Hình 4.4: Pocket và Logistic chỉ tạo được siêu phẳng tuyến tính (khác nhau ở chỗ J_P không phạt các điểm đúng sát biên), '
        'nên không bao bọc được các cụm gian lận phân bố phi tuyến (tương tự bài toán XOR), trong khi MLP 2-16-8-1 uốn cong vùng quyết định bám sát dữ liệu.')
    add_code_snippet(doc, 'Đoạn mã 4.2: Vòng lặp cập nhật PLA chuẩn quy ước w̃₀=0, y·g ≤ 0 (src/perceptron.py):',
"""self.w_ = np.zeros(d, dtype=np.float64)
for epoch in range(self.max_iter):
    order = rng.permutation(n) if self.shuffle else np.arange(n)
    n_err = 0
    for i in order:
        if y_pm1[i] * (self.w_ @ X_tilde[i]) <= 0:
            self.w_ += y_pm1[i] * X_tilde[i]
            n_err += 1""")

    # ── CHƯƠNG 5: MẠNG NEURAL NHIỀU LỚP (B5) ──────────────────────────────────
    add_h1(doc, 'CHƯƠNG 5. MẠNG NEURAL NHIỀU LỚP VÀ LAN TRUYỀN NGƯỢC')

    add_h2(doc, '5.1. Kiểm tra gradient toàn bộ tham số (B5.1–B5.2)')
    add_p(doc,
        'MLP tự cài bằng NumPy dùng lan truyền thuận theo lô, BP1–BP4 theo δ^(l) và mini-batch phân tầng để mỗi lô luôn có đủ hai lớp. '
        'Kiểm tra sai phân trung tâm trên toàn bộ 10 ma trận tham số của 2 kiến trúc (6-4-1 và 6-5-3-1) đều đạt sai số ≤ 3,74×10⁻¹⁰ << 10⁻⁶.')
    df_to_table(doc, b52_df, 'Bảng 5.1: Sai số gradient check trên từng ma trận trọng số (float64) (nguồn: src/mlp.py).',
                col_widths=[2.6, 2.4, 3.2, 4.4, 3.8])

    add_h2(doc, '5.2. Thực nghiệm kiến trúc, khởi tạo, tối ưu và đối chứng sklearn (B5.3–B5.5)')
    df_to_table(doc, b53_df, 'Bảng 5.2: Ảnh hưởng kiến trúc, kích hoạt và khởi tạo trên val (nguồn: src/mlp.py).',
                col_widths=[4.8, 3.0, 2.2, 2.2, 2.2, 2.0])
    add_p(doc,
        'Nhận xét B5.3: Khởi tạo toàn 0 (zeros) làm AP_val sụp đổ về 0,0010 do mọi nơ-ron nhận gradient hệt nhau (đối xứng hoàn toàn). '
        'Khởi tạo He/Xavier phá vỡ đối xứng: kiến trúc 2–3 tầng ẩn (34-64-32-1, 34-128-64-32-1) cải thiện AP_val lên 0,760–0,773 so với 1 tầng ẩn (0,745).')
    add_figure(doc, 'fig_b54_mlp_learning_curve.png', 'Hình 5.1: Đường cong học kiểm định của MLP theo bộ tối ưu (B5.4). Nguồn: src/mlp.py.')
    df_to_table(doc, b54_df, 'Bảng 5.3: So sánh bộ tối ưu tự cài và đối chứng sklearn MLPClassifier trên val (nguồn: src/mlp.py).',
                col_widths=[5.4, 2.0, 2.8, 3.2, 3.0])
    add_p(doc,
        'Nhận xét B5.4–B5.5: Trên Hình 5.1, đường Adam Train Loss giảm đều từ ~0,25 xuống 0,0321 và đường Val Loss chạm đáy sớm tại epoch 12 '
        'trước khi dừng sớm (Early Stopping, patience=6), không xảy ra quá khớp nghiêm trọng nhờ L2 (λ=10⁻⁴) và dừng sớm trên val. '
        'Adam tự cài hội tụ nhanh gấp đôi SGD (12 epoch so với 25 epoch, AP_val = 0,7599 vs 0,7423). Chênh lệch nhỏ giữa MLP tự cài (0,7599) '
        'và sklearn MLPClassifier (0,7528) là do bản tự cài sử dụng trọng số lớp cân bằng và mini-batch phân tầng giúp mỗi lô luôn có mẫu gian lận.')
    add_h2(doc, '5.3. Chẩn đoán quá khớp, thiếu khớp và vai trò mini-batch phân tầng')
    add_p(doc,
        'Với dữ liệu mất cân bằng 0,20% gian lận trên train, một mini-batch thông thường kích thước nhỏ có xác suất không chứa bất kỳ mẫu gian lận '
        'nào, làm gradient bị lệch hoàn toàn về lớp 0. Do đó, hàm _stratified_batches() trong src/mlp.py chia đều các mẫu dương vào từng lô để bảo đảm '
        'mỗi bước cập nhật đều có tín hiệu của cả hai lớp. Về chẩn đoán quá khớp: mô hình 1 tầng ẩn [32] có dấu hiệu thiếu khớp nhẹ (AP_val = 0,7449), '
        'mô hình 2 tầng ẩn [64, 32] cân bằng tốt nhất giữa độ phức tạp và tổng quát hóa, còn mô hình 3 tầng ẩn [128, 64, 32] chỉ tăng nhẹ lên 0,7611 '
        'nhưng dừng sớm sớm hơn (epoch 9) do dễ khớp nhiễu.')

    # ── CHƯƠNG 6: ĐÁNH GIÁ TỔNG HỢP VÀ YÊU CẦU RIÊNG R1–R4 (B8, B9) ───────────
    add_h1(doc, 'CHƯƠNG 6. ĐÁNH GIÁ TỔNG HỢP VÀ YÊU CẦU RIÊNG R1–R4')

    add_h2(doc, '6.1. Bảng tổng hợp trên tập kiểm tra (1 lần duy nhất) và R1 (B9.1, R1)')
    add_p(doc,
        'Tất cả mô hình sau khi chốt siêu tham số trên val được đánh giá ĐÚNG MỘT LẦN trên tập test (56.746 mẫu, 74 gian lận), '
        'kèm khoảng tin cậy 95% Bootstrap (1.000 lần lặp) và kiểm định ghép cặp (Bonus).')
    df_to_table(doc, b91_df, 'Bảng 6.1: Tổng hợp hiệu năng mọi mô hình và cơ sở trên tập TEST (nguồn: src/evaluate.py).',
                col_widths=[3.6, 1.4, 2.8, 1.4, 1.2, 1.2, 1.2, 1.2, 1.2, 1.2])
    add_figure(doc, 'fig_r1_pr_roc.png', 'Hình 6.1: Đường cong Precision–Recall và ROC của các mô hình trên tập TEST (R1). Nguồn: src/evaluate.py.')
    df_to_table(doc, pair_df, 'Bảng 6.2: Kiểm định ghép cặp Bootstrap và McNemar giữa MLP tự cài và Logistic tự cài (nguồn: src/evaluate.py).',
                col_widths=[2.2, 2.0, 2.0, 2.0, 2.0, 2.0, 2.2, 2.0])
    add_p(doc,
        'Nhận xét R1 & B9.1: MLP tự cài [64, 32] đạt AP_test = 0,8030 (95% CI: [0,7164; 0,8773]), P@0,1% = 89,29%, Recall@1% = 86,49%. '
        'Kiểm định Bootstrap ghép cặp cho ΔAP = +0,1080 [0,0388; 0,2013] (p = 0,000) và McNemar χ² = 2784,03 (p < 0,0001), khẳng định MLP '
        'vượt trội Logistic có ý nghĩa thống kê. Đáng chú ý, PCA Anomaly SPE đạt ROC-AUC = 0,9762 rất cao nhưng AP chỉ 0,1872 vì lớp hợp lệ '
        'quá đông (56.672 mẫu) giữ FPR rất thấp dù lượng FP tuyệt đối lớn làm sụt giảm Precision.')

    add_h2(doc, '6.2. Ngưỡng theo chi phí phụ thuộc số tiền (R2)')
    add_figure(doc, 'fig_r2_cost_curve.png', 'Hình 6.2: Đường chi phí theo ngưỡng τ trên tập val với c ∈ {2; 5; 10} (R2). Nguồn: src/evaluate.py.')
    df_to_table(doc, r2_df, 'Bảng 6.3: Chi phí trên tập TEST khi chọn τ* trên val so với τ=0,5 và τ_F1 (nguồn: src/evaluate.py).',
                col_widths=[1.8, 4.2, 2.8, 3.8, 3.8])
    add_p(doc,
        'Nhận xét R2: Khi chi phí xác minh c tăng từ 2 lên 5 hoặc 10 EUR, ngưỡng tối ưu τ* trên val dịch chuyển mạnh từ 0,26 lên 0,96 để '
        'giảm số lượng cảnh báo nhầm (từ 269 xuống 51 giao dịch trên test). Ngưỡng τ_F1 = 0,96 trùng khớp với τ* ở c ∈ {5; 10} nhưng không '
        'tối ưu khi c = 2 vì F1 không tính đến trọng số thiệt hại theo Amount của từng giao dịch.')

    add_h2(doc, '6.3. Xử lý mất cân bằng và hiệu chỉnh xác suất [4] (R3)')
    add_figure(doc, 'fig_r3_reliability.png', 'Hình 6.3: Biểu đồ độ tin cậy (Reliability Diagram) trước và sau hiệu chỉnh [4] (R3). Nguồn: src/evaluate.py.')
    df_to_table(doc, r3_df, 'Bảng 6.4: So sánh 3 cách xử lý mất cân bằng và hiệu chỉnh xác suất trên val (nguồn: src/evaluate.py).',
                col_widths=[7.4, 4.5, 4.5])
    add_p(doc,
        'Nhận xét R3: BCE trọng số lớp cho xếp hạng AP tốt nhất (0,7650) nhưng đẩy xác suất dự báo lệch cao (Brier = 0,036633). '
        'Ngược lại, undersampling (β=0,05) sau khi hiệu chỉnh theo [4] giữ nguyên AP = 0,7280 nhưng giảm Brier score xuống còn 0,000567 '
        '(cải thiện gấp 3,5 lần so với chưa hiệu chỉnh 0,001962), cho xác suất tin cậy nhất.')

    add_h2(doc, '6.4. Phát hiện bất thường PCA và nhu cầu về nhãn (R4)')
    add_figure(doc, 'fig_r4_label_fraction.png', 'Hình 6.4: Đường AP của MLP theo tỉ lệ nhãn gian lận huấn luyện (5 seed) (R4). Nguồn: src/evaluate.py.')
    df_to_table(doc, r4_df, 'Bảng 6.5: AP trên test của MLP theo tỉ lệ nhãn gian lận (TB ± SD qua 5 seed) (nguồn: src/evaluate.py).',
                col_widths=[5.6, 5.4, 5.4])
    add_p(doc,
        'Nhận xét R4: PCA học chỉ trên giao dịch hợp lệ (k=20) đạt SPE AP = 0,1872 (Recall@1% = 81,08%) và T² AP = 0,0094 — kém xa mô hình '
        'có giám sát (MLP 0,8030) vì nhiều giao dịch hợp lệ bất thường về Amount cũng gây SPE lớn. Khi chỉ dùng 10% nhãn gian lận (~34 mẫu), '
        'MLP đã đạt AP = 0,7694 ± 0,0211 và tăng đều lên 0,8033 ± 0,0107 ở 100% nhãn.')

    add_h2(doc, '6.5. Phân tích 10 mẫu lỗi tiêu biểu và giám sát trôi dữ liệu PSI (B9.2)')
    df_to_table(doc, err_df, 'Bảng 6.6: 10 mẫu dự đoán sai tiêu biểu của MLP trên tập TEST (5 FP + 5 FN) (nguồn: src/evaluate.py).',
                col_widths=[1.8, 1.8, 2.2, 2.2, 2.2, 1.4, 1.8, 3.0])
    df_to_table(doc, psi_df, 'Bảng 6.7: Chỉ số Population Stability Index (PSI) giữa train, val và test (nguồn: src/evaluate.py).',
                col_widths=[5.4, 5.5, 5.5])
    add_p(doc,
        'Nhận xét lỗi & PSI: Nhóm phân tích 10 mẫu dự đoán sai tiêu biểu của MLP trên tập TEST (Bảng 6.6) và chia thành hai nhóm nguyên nhân:\n'
        '– Nhóm 1 (False Positive – 5 ca báo nhầm có p_mlp > 0,95): Dù là giao dịch hợp lệ, các mẫu này đều có V17 âm sâu (−5,18 đến −5,78) '
        'hoặc V14 âm sâu (−7,04 đến −7,35) kết hợp V12 âm, nằm trùng vùng mật độ của giao dịch gian lận. Một số ca có Amount rất nhỏ (0,00–1,99 EUR) '
        'thường là giao dịch kiểm tra thẻ hợp lệ nhưng bị mô hình đánh dấu nhầm.\n'
        '– Nhóm 2 (False Negative – 5 ca bỏ sót có p_mlp < 0,03): Đây là các giao dịch gian lận ngụy trang tinh vi với V17 dương (0,71 đến 2,84) '
        'và V12 dương (0,50 đến 0,98), ngược chiều với đa số mẫu gian lận trong train. Đặc biệt ca tại Time=154.309s có Amount=1.096,99 EUR gây '
        'thiệt hại lớn nhất trong nhóm bỏ sót.\n'
        'Về giám sát trôi dữ liệu (Bảng 6.7), chỉ số PSI của V17 (0,0547) và Amount (0,0081) rất ổn định (< 0,1), V14 (0,1129) và V12 (0,2988) '
        'dịch chuyển nhẹ, riêng mahalanobis_legit có PSI = 0,6314 cho thấy cấu trúc hiệp phương sai giữa các khung giờ có biến động.')

    # ── CHƯƠNG 7: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN ─────────────────────────────────
    add_h1(doc, 'CHƯƠNG 7. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN')

    add_h2(doc, '7.1. Trả lời 4 câu hỏi nghiên cứu của Đề 1 (B9.2)')
    add_p(doc,
        '(1) Tập huấn luyện không khả tách tuyến tính (LP trả về infeasible). Điều này làm PLA không thể hội tụ (215,2 ± 10,8 lỗi), '
        'còn Pocket giữ được nghiệm ít lỗi nhất (208,8 ± 35,1 lỗi) nhưng vẫn bị giới hạn bởi biên tuyến tính.\n'
        '(2) MLP vượt trội Logistic về AP trên tập test một cách có ý nghĩa thống kê: 0,8030 so với 0,6851 (ΔAP = +0,1080, 95% CI Bootstrap '
        '[0,0388; 0,2013], p = 0,000; McNemar p < 0,0001).\n'
        '(3) Ngưỡng tối ưu theo chi phí τ* dịch chuyển theo chi phí xác minh c (từ 0,26 khi c=2 lên 0,96 khi c=5; 10), trong khi τ_F1=0,96 '
        'cố định chỉ cân bằng Precision–Recall mà bỏ qua giá trị Amount thiệt hại.\n'
        '(4) Khi V1–V28 đã là thành phần chính, PCA thêm một lần (k=26) không cải thiện AP (0,7624 vs 0,7727), trong khi Fisher LDA 1 chiều '
        'đạt AP_val = 0,7623 nhờ tận dụng nhãn giám sát.')

    add_h2(doc, '7.2. Hạn chế và khuyến nghị triển khai')
    add_p(doc,
        'Hạn chế: (i) V1–V28 đã qua PCA toàn cục từ Worldline nên tiềm ẩn rò rỉ gián tiếp từ test; (ii) Dữ liệu thiếu mã chủ thẻ và mã đơn vị '
        'chấp nhận thẻ nên không tạo được đặc trưng hành vi khách hàng (RFM); (iii) Dữ liệu chỉ kéo dài 2 ngày nên chưa đánh giá được trôi dài hạn.\n'
        'Khuyến nghị triển khai: Dùng MLP tự cài để xếp hạng top 0,1%–1% giao dịch (đạt Precision@0,1% = 89,29%) kết hợp hiệu chỉnh xác suất [4] '
        'khi dùng ngưỡng chi phí τ*, đồng thời theo dõi PSI định kỳ để tái huấn luyện khi PSI > 0,25.')

    # ── TÀI LIỆU THAM KHẢO ────────────────────────────────────────────────────
    add_h1(doc, 'TÀI LIỆU THAM KHẢO')
    add_p(doc,
        '[1] Đinh Mạnh Tường (2015). Học máy: các kỹ thuật cơ bản và hiện đại. NXB Đại học Quốc gia Hà Nội.\n'
        '[2] Fukunaga, K. (1990). Introduction to Statistical Pattern Recognition (2nd ed.). Academic Press.\n'
        '[3] Boyd, S., & Vandenberghe, L. (2004). Convex Optimization. Cambridge University Press.\n'
        '[4] Dal Pozzolo, A., Caelen, O., Johnson, R. A., & Bontempi, G. (2015). Calibrating probability with undersampling '
        'for unbalanced classification. IEEE Symposium on Computational Intelligence and Data Mining (CIDM).')

    # ── PHỤ LỤC A: TÍNH TAY ĐỐI CHIẾU (B7) ────────────────────────────────────
    add_h1(doc, 'PHỤ LỤC A. TÍNH TAY ĐỐI CHIẾU VỚI MÃ NGUỒN (B7)')
    add_p(doc,
        'Kết quả tính toán từng bước cho 6 mẫu chọn theo SEED = 2037 (2 đặc trưng Fisher cao nhất V17, V14 đã chuẩn hóa z-score theo train), '
        'đối chiếu trực tiếp với src/hand_calc.py (sai khác = 0,0000 ≤ 10⁻⁴):')
    for line in b7_text.splitlines():
        add_p(doc, line, size=9.0, space_after=1.5, align=WD_ALIGN_PARAGRAPH.LEFT)

    # ── PHỤ LỤC B, C, D ───────────────────────────────────────────────────────
    add_h1(doc, 'PHỤ LỤC B, C, D. PHÂN CÔNG, KHAI BÁO AI VÀ TRUY VẾT KẾT QUẢ')
    add_h2(doc, 'Phụ lục B. Bảng phân công và tỉ lệ đóng góp')
    add_table(
        doc,
        ['STT', 'Họ và tên', 'Mã SV', 'Nhiệm vụ chính (mục báo cáo, tệp mã)', 'Đóng góp', 'Ký tên'],
        [
            ['1', '[Họ tên 1]', '[MSSV 1]', 'Chương 1, 3 (data_prep.py, features.py)', '25%', ''],
            ['2', '[Họ tên 2]', '[MSSV 2]', 'Chương 2, 4 (optim_linear.py, b3_b4_experiments.py)', '25%', ''],
            ['3', '[Họ tên 3]', '[MSSV 3]', 'Chương 4, 5 (perceptron.py, mlp.py)', '25%', ''],
            ['4', '[Họ tên 4]', '[MSSV 4]', 'Chương 6, 7 & Phụ lục (evaluate.py, hand_calc.py)', '25%', ''],
            ['', 'Tổng', '', '', '100%', ''],
        ],
        col_widths=[1.0, 3.0, 2.2, 7.0, 1.6, 1.6]
    )

    add_h2(doc, 'Phụ lục C. Khai báo sử dụng công cụ AI')
    add_table(
        doc,
        ['STT', 'Công cụ', 'Mục đích sử dụng', 'Phần liên quan', 'Nội dung yêu cầu chính', 'Người dùng'],
        [
            ['1', 'Antigravity (Claude / Gemini)', 'Gợi ý cấu trúc thư mục, rà soát cú pháp, hỗ trợ tạo khung biểu đồ và định dạng Word', 'Tổ chức repo, gen_final_report.py, rà soát lỗi NumPy 2.x', 'Kiểm tra đối chiếu đầy đủ tiêu chí B1–B10 & R1–R4', 'Cả nhóm'],
        ],
        col_widths=[0.9, 2.8, 4.0, 3.5, 3.6, 1.6]
    )
    add_p(doc, 'Nhóm cam kết nội dung khai báo trên là trung thực; mọi thành viên hiểu và giải thích được toàn bộ báo cáo và mã nguồn nộp kèm.',
          italic=True, size=9.5)

    add_h2(doc, 'Phụ lục D. Bảng truy vết số liệu, hình và bảng')
    add_table(
        doc,
        ['Hình / Bảng trong báo cáo', 'Tệp / Hàm sinh kết quả', 'Tệp dữ liệu / Hình ảnh lưu trữ'],
        [
            ['Hình 1.1–1.4, Bảng 1.1', 'src/data_prep.py → run_eda(), split_by_time()', 'results/figures/fig1..4.png; split_summary.csv'],
            ['Hình 3.1–3.3, Bảng 3.1–3.4', 'src/features.py → verify_v..., run_pca..., run_feature...', 'results/figures/fig_b61..64.png; b62..b65_*.csv'],
            ['Hình 4.1–4.4, Bảng 4.1–4.4', 'src/b3_b4_experiments.py → run_b3_b4()', 'results/figures/fig_b32..b44.png; b32..b43_*.csv'],
            ['Hình 5.1, Bảng 5.1–5.3', 'src/mlp.py → run_mlp_experiments()', 'results/figures/fig_b54_*.png; b52..b55_*.csv'],
            ['Hình 6.1–6.4, Bảng 6.1–6.7', 'src/evaluate.py → run_all_evaluation()', 'results/figures/fig_r1..r4.png; b91..b92, r2..r4_*.csv'],
            ['Phụ lục A (B7.1–B7.3)', 'src/hand_calc.py → run_hand_calc()', 'results/tables/b7_hand_calc.txt'],
        ],
        col_widths=[4.4, 6.0, 6.0]
    )

    doc.save(OUT_DOCX)
    print(f"✓ Đã xuất báo cáo cuối kỳ hoàn chỉnh: {OUT_DOCX}")


if __name__ == '__main__':
    main()
