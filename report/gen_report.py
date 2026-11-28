"""
gen_report.py – Sinh Báo cáo tiến độ 30/11/2026 bản Word (.docx)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng
Nhóm 11 | G = 11 | SEED = 2037

Sử dụng 100% số liệu thật và hình ảnh thật từ:
  - results/tables/split_summary.csv
  - results/tables/phase1_experiments.csv
  - results/figures/fig1..fig6.png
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
OUT_DOCX = os.path.join(REPORT_DIR, 'BaoCaoTienDo_Nhom11_30112026.docx')


def set_cell_bg(cell, hex_color: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), hex_color)
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:val'), 'clear')
    tcPr.append(shd)


def set_cell_margins(cell, top=40, bottom=40, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def remove_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for b in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        el = OxmlElement(f'w:{b}')
        el.set(qn('w:val'), 'none')
        borders.append(el)
    tblPr.append(borders)


def fmt_run(run, size=10.5, bold=False, italic=False, color=None):
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return run


def add_heading_1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    fmt_run(p.add_run(text), size=11.5, bold=True, color='1F3864')
    return p


def add_p(doc, text, bold=False, italic=False, size=10.0, space_after=2.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.12
    fmt_run(p.add_run(text), size=size, bold=bold, italic=italic)
    return p


def add_styled_table(doc, headers, rows, col_widths=None, header_bg='1F3864'):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for j, h in enumerate(headers):
        c = tbl.rows[0].cells[j]
        c.text = ''
        set_cell_bg(c, header_bg)
        set_cell_margins(c, top=40, bottom=40, left=70, right=70)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        fmt_run(p.add_run(h), size=9.0, bold=True, color='FFFFFF')
        if col_widths:
            c.width = Cm(col_widths[j])

    for i, rdata in enumerate(rows):
        bg = 'F2F6FA' if i % 2 == 1 else 'FFFFFF'
        for j, val in enumerate(rdata):
            c = tbl.rows[i + 1].cells[j]
            c.text = ''
            set_cell_bg(c, bg)
            set_cell_margins(c, top=35, bottom=35, left=70, right=70)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            fmt_run(p.add_run(str(val)), size=8.8)
            if col_widths:
                c.width = Cm(col_widths[j])
    return tbl


def add_figure_pair(doc, fig_left, cap_left, fig_right, cap_right, width_cm=8.1):
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(tbl)

    for idx, (fpath, cap) in enumerate([(fig_left, cap_left), (fig_right, cap_right)]):
        c_img = tbl.rows[0].cells[idx]
        c_cap = tbl.rows[1].cells[idx]
        set_cell_margins(c_img, top=20, bottom=20, left=30, right=30)
        set_cell_margins(c_cap, top=10, bottom=40, left=30, right=30)
        p_img = c_img.paragraphs[0]
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_after = Pt(0)
        if os.path.isfile(fpath):
            p_img.add_run().add_picture(fpath, width=Cm(width_cm))
        p_cap = c_cap.paragraphs[0]
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(0)
        fmt_run(p_cap.add_run(cap), size=8.3, italic=True, color='333333')


def main():
    split_df = pd.read_csv(os.path.join(TAB_DIR, 'split_summary.csv'))
    exp_df = pd.read_csv(os.path.join(TAB_DIR, 'phase1_experiments.csv'))

    doc = Document()

    for sec in doc.sections:
        sec.top_margin = Cm(1.5)
        sec.bottom_margin = Cm(1.5)
        sec.left_margin = Cm(1.8)
        sec.right_margin = Cm(1.6)

    # ── TIÊU ĐỀ ───────────────────────────────────────────────────────────────
    p0 = doc.add_paragraph()
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_after = Pt(2)
    fmt_run(p0.add_run('TRƯỜNG ĐẠI HỌC ĐIỆN LỰC – KHOA CÔNG NGHỆ THÔNG TIN\n'), size=10.5, bold=True)
    fmt_run(p0.add_run('BÁO CÁO TIẾN ĐỘ BÁO CÁO CHUYÊN ĐỀ (MỐC 30/11/2026)\n'), size=13.0, bold=True, color='1F3864')
    fmt_run(p0.add_run('Học phần: Học máy nâng cao (004295) | Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng\n'), size=10.0, bold=True)
    fmt_run(p0.add_run('Mã nhóm G = 11 | SEED = 2037 | Thành viên: [Điền Họ tên – MSSV]'), size=9.5, italic=True)

    # ── 1. BỐI CẢNH, DỮ LIỆU & KẾT QUẢ EDA ───────────────────────────────────
    add_heading_1(doc, '1. Bài toán, dữ liệu và kết quả khám phá dữ liệu (EDA)')

    add_p(doc,
        'Bài toán yêu cầu chấm điểm rủi ro gian lận cho từng giao dịch thẻ tín dụng để hỗ trợ bộ phận kiểm soát '
        'chọn ngưỡng cảnh báo tối ưu chi phí (bỏ sót FN mất giá trị giao dịch; cảnh báo nhầm FP tốn chi phí xác minh). '
        'Do dữ liệu mất cân bằng cực mạnh (chỉ 0,1727% gian lận), mô hình luôn đoán "hợp lệ" đã đạt accuracy 99,83% '
        'nhưng vô dụng nghiệp vụ. Vì vậy, nhóm chọn Average Precision (AP) làm chỉ số chính thay vì accuracy.')

    add_p(doc,
        'Nguồn dữ liệu: Credit Card Fraud Detection (ULB & Worldline, bài báo [4]), tải qua OpenML ID 1597 / Kaggle '
        '(giấy phép DbCL v1.0) ngày 28/11/2026; kích thước 143,84 MB; SHA-256: 76274b69...551a89 (log tại '
        'data/download_data.py). Tập gốc gồm 284.807 giao dịch (492 gian lận), 0 giá trị thiếu, gồm Time (0–172.792 s, '
        'tức 48 giờ), V1–V28 (thành phần chính PCA đã ẩn danh), Amount (0–25.691,16; trung vị 22,00; TB 88,35) và Class.')

    add_figure_pair(
        doc,
        os.path.join(FIG_DIR, 'fig1_class_distribution.png'),
        'Hình 1: Phân phối nhãn mất cân bằng (0,1667% sau lọc trùng). Nguồn: src/data_prep.py.',
        os.path.join(FIG_DIR, 'fig2_amount_by_class.png'),
        'Hình 2: Phân phối Amount theo nhãn (thang log). Nguồn: src/data_prep.py.'
    )

    add_figure_pair(
        doc,
        os.path.join(FIG_DIR, 'fig3_time_of_day.png'),
        'Hình 3: Mật độ giao dịch theo giờ (Time mod 86400). Nguồn: src/data_prep.py.',
        os.path.join(FIG_DIR, 'fig4_fisher_scores.png'),
        'Hình 4: Top-15 đặc trưng theo Fisher score (fit trên train). Nguồn: src/data_prep.py.'
    )

    add_p(doc,
        'Nhận xét định lượng EDA: (1) Hình 1 xác nhận tỷ lệ gian lận rất thấp (0,1667% sau lọc trùng, baseline AP ≈ 0,0017). '
        '(2) Hình 2 cho thấy Amount lệch phải mạnh, trung vị gian lận (9,82) thấp hơn hợp lệ (22,00), đòi hỏi biến đổi log(1+Amount) '
        'và chuẩn hóa z-score. (3) Hình 3 cho thấy 24,3% giao dịch gian lận rơi vào khung 0–6h (giả định mốc 0 giờ), gợi ý đặc trưng '
        'giờ trong ngày có ích ở Giai đoạn 2. (4) Hình 4 (tính chỉ trên train) chỉ ra V17 (93,34), V14 (62,16) và V12 (40,83) có '
        'Fisher score cao nhất. (5) Ma trận tương quan V1–V14 (Hình 5) có |r| trung bình ngoài đường chéo = 0,0357, xác nhận '
        'V1–V28 gần như trực giao. Vấn đề dữ liệu phát hiện: 1.081 dòng trùng lặp (19 gian lận, 1.062 hợp lệ) đã được loại '
        'trước khi chia; V1–V28 đã qua PCA toàn cục từ Worldline (sẽ nêu trong hạn chế).')

    # ── 2. CÁCH CHIA DỮ LIỆU & CHỐNG RÒ RỈ ───────────────────────────────────
    add_heading_1(doc, '2. Tiền xử lý và chia dữ liệu theo thời gian (B1.4)')

    add_p(doc,
        'Sau khi loại 1.081 bản ghi trùng lặp (còn 283.726 dòng, 473 gian lận), dữ liệu được sắp xếp tăng dần theo Time '
        'và chia 60% / 20% / 20% không xáo trộn để tôn trọng thứ tự thời gian nhân quả. Phép chuẩn hóa z-score cho log(1+Amount) '
        'và các đặc trưng chỉ được fit trên tập train (mean=3,1436; std=1,6567) rồi biến đổi val và test. Kiểm tra assert '
        'xác nhận 0 dòng giao nhau và Time tăng đơn điệu giữa 3 tập. Tập test được niêm phong, chỉ dùng 1 lần ở cuối kỳ.')

    split_rows = []
    for _, r in split_df.iterrows():
        split_rows.append([
            r['Tập'], f"{int(r['n']):,}".replace(',', '.'),
            f"{int(r['n_fraud']):,}".replace(',', '.'),
            f"{str(r['tỉ_lệ_%']).replace('.', ',')}%",
            f"[{int(r['Time_min']):,} – {int(r['Time_max']):,}]".replace(',', '.'),
        ])
    split_rows.append(['Tổng sau lọc trùng', '283.726', '473', '0,1667%', '[0 – 172.792]'])

    add_p(doc, 'Bảng 1: Thống kê chia tập theo thời gian (nguồn: src/data_prep.py → results/tables/split_summary.csv).',
          bold=True, size=9.0, space_after=1.5)
    add_styled_table(
        doc,
        ['Tập dữ liệu', 'Số mẫu (n)', 'Số gian lận', 'Tỷ lệ gian lận', 'Khoảng Time (giây)'],
        split_rows,
        col_widths=[3.6, 3.0, 2.8, 3.2, 4.8]
    )

    # ── 3. KẾT QUẢ GD VÀ PERCEPTRON BAN ĐẦU ───────────────────────────────────
    add_heading_1(doc, '3. Kết quả Gradient Descent và Perceptron ban đầu (trên tập val)')

    add_p(doc,
        'Nhóm đã tự cài đặt hoàn chỉnh bằng NumPy (quy ước x̃=(x,1), w̃=(w,b), SEED=2037): Batch GD, SGD, Mini-batch GD, '
        'Momentum GD (hàm mất mát BCE có trọng số lớp + L2 không phạt bias), cùng PLA, Pocket (w̃₀=0, nhãn ±1, y·g ≤ 0 là sai) '
        'và kiểm tra khả tách tuyến tính bằng LP (scipy.optimize.linprog). Gradient check bằng sai phân trung tâm (float64) '
        'đạt sai số tương đối 1,31×10⁻¹⁰ ≤ 10⁻⁶.')

    exp_rows = []
    for _, r in exp_df.iterrows():
        exp_rows.append([
            r['Mo_hinh'],
            f"{r['AP_val']:.4f}".replace('.', ','),
            f"{r['ROC_AUC_val']:.4f}".replace('.', ','),
            r['Ghi_chu']
        ])

    add_p(doc, 'Bảng 2: Kết quả thực nghiệm ban đầu trên tập kiểm định val (nguồn: src/phase1_experiments.py).',
          bold=True, size=9.0, space_after=1.5)
    add_styled_table(
        doc,
        ['Mô hình / Thuật toán', 'AP (val)', 'ROC-AUC (val)', 'Ghi chú kiểm chứng'],
        exp_rows,
        col_widths=[4.6, 2.2, 2.6, 8.0]
    )

    add_figure_pair(
        doc,
        os.path.join(FIG_DIR, 'fig5_correlation_heatmap.png'),
        'Hình 5: Ma trận tương quan V1–V14 trên train. Nguồn: src/data_prep.py.',
        os.path.join(FIG_DIR, 'fig6_phase1_gd_loss.png'),
        'Hình 6: Hàm mất mát Mini-batch GD vs Momentum GD. Nguồn: src/phase1_experiments.py.'
    )

    add_p(doc,
        'Nhận xét kết quả ban đầu: (1) Trên tập val mất cân bằng (0,1004% gian lận), ROC-AUC đạt rất cao (0,969–0,973) trong '
        'khi AP đạt 0,661–0,764 vì mẫu âm quá đông làm FPR nhỏ nhưng chỉ vài chục FP đã kéo giảm Precision. (2) Momentum GD '
        '(γ=0,9) giảm loss nhanh và ổn định hơn Mini-batch GD (Hình 6), đạt AP=0,7635, bám sát đối chứng sklearn (0,7509). '
        '(3) Kiểm tra LP cho kết quả không khả tách tuyến tính (separable=False), giải thích vì sao PLA không hội tụ (31 lỗi/val) '
        'và Pocket giảm được lỗi xuống 23/val nhưng vẫn kém Logistic do không tối ưu trực tiếp xác suất.')

    # ── 4. KẾ HOẠCH PHẦN CÒN LẠI & PHÂN CÔNG ─────────────────────────────────
    add_heading_1(doc, '4. Kế hoạch hoàn thiện (đến 25/12 & 30/12/2026) và phân công')

    plan_rows = [
        ['01–12/12', 'Khối B3–B4 & B6: Thử nghiệm η thang log, số điều kiện; ≥5 seed PLA/Pocket, bất biến η; ≥5 đặc trưng mới, PCA/LDA tự cài.', 'Thành viên 1, 2'],
        ['13–19/12', 'Khối B5 & B7: Tự cài MLP NumPy (BP1–BP4, ≥2 kích hoạt), gradient check ≤1e-6, đối chứng sklearn; tính tay đối chiếu ≤1e-4.', 'Thành viên 3, 4'],
        ['20–25/12', 'Khối B8–B10 & Thưởng: Chạy R1–R4, Bootstrap CI trên test (1 lần), Adam/Nesterov, McNemar/DeLong; hoàn thiện báo cáo 25–35 tr.', 'Cả nhóm'],
        ['26–30/12', 'Hoàn thiện slide ≤15 trang, kiểm tra chéo mã nguồn qua run_all.py --seed 2037 và ôn tập vấn đáp.', 'Cả nhóm'],
    ]
    add_p(doc, 'Bảng 3: Kế hoạch Giai đoạn 2 đến 30/12/2026.',
          bold=True, size=9.0, space_after=1.5)
    add_styled_table(
        doc,
        ['Thời gian', 'Đầu việc chính theo đề bài BCCD 004295', 'Phụ trách'],
        plan_rows,
        col_widths=[2.3, 12.1, 3.0]
    )

    # ── PHỤ LỤC (B, C, D) ─────────────────────────────────────────────────────
    add_heading_1(doc, 'Phụ lục B. Bảng phân công và tỉ lệ đóng góp (Giai đoạn 1)')
    assign_rows = [
        ['1', '[Họ tên 1]', '[MSSV 1]', 'B1: Tải dữ liệu, EDA, chia tập (src/data_prep.py, Mục 1–2)', '25%', ''],
        ['2', '[Họ tên 2]', '[MSSV 2]', 'B3: Tự cài GD/SGD/Mini-batch/Momentum (src/optim_linear.py)', '25%', ''],
        ['3', '[Họ tên 3]', '[MSSV 3]', 'B4: Tự cài PLA, Pocket, LP (src/perceptron.py)', '25%', ''],
        ['4', '[Họ tên 4]', '[MSSV 4]', 'Thực nghiệm ban đầu, tổng hợp báo cáo (src/phase1_experiments.py)', '25%', ''],
        ['', 'Tổng', '', '', '100%', ''],
    ]
    add_styled_table(
        doc,
        ['STT', 'Họ và tên', 'Mã SV', 'Nhiệm vụ chính (mục báo cáo, tệp mã)', 'Đóng góp', 'Ký tên'],
        assign_rows,
        col_widths=[1.0, 3.0, 2.2, 7.6, 1.8, 1.8]
    )

    add_heading_1(doc, 'Phụ lục C. Khai báo sử dụng công cụ AI')
    ai_rows = [
        ['1', 'Antigravity (Claude / Gemini)', 'Gợi ý cấu trúc thư mục, rà soát cú pháp, hỗ trợ tạo khung biểu đồ & định dạng Word', 'Tổ chức repo, report/gen_report.py, rà soát lỗi np.trapezoid', 'Tổ chức mã theo Phụ lục 2, kiểm tra đối chiếu yêu cầu đề bài', 'Cả nhóm'],
    ]
    add_styled_table(
        doc,
        ['STT', 'Công cụ', 'Mục đích sử dụng', 'Phần báo cáo / tệp mã liên quan', 'Nội dung yêu cầu chính', 'Người dùng'],
        ai_rows,
        col_widths=[0.9, 2.8, 4.2, 3.8, 3.9, 1.8]
    )
    add_p(doc, 'Nhóm cam kết nội dung khai báo trên là trung thực; mọi thành viên hiểu và giải thích được toàn bộ báo cáo và mã nguồn nộp kèm.',
          italic=True, size=8.8, space_after=3.0)

    add_heading_1(doc, 'Phụ lục D. Bảng truy vết số liệu, hình và bảng')
    trace_rows = [
        ['Hình 1–4, Hình 5', 'src/data_prep.py → run_eda()', 'results/figures/fig1..fig5.png'],
        ['Bảng 1 (chia tập)', 'src/data_prep.py → split_by_time()', 'results/tables/split_summary.csv'],
        ['Bảng 2 & Hình 6', 'src/phase1_experiments.py → main()', 'results/tables/phase1_experiments.csv; fig6_phase1_gd_loss.png'],
        ['SHA-256 & kích thước', 'data/download_data.py → main()', '76274b69...551a89 (143,84 MB)'],
    ]
    add_styled_table(
        doc,
        ['Mục trong báo cáo', 'Tệp / Hàm sinh kết quả', 'Tệp kết quả / Giá trị đối chiếu'],
        trace_rows,
        col_widths=[4.2, 6.6, 6.6]
    )

    doc.save(OUT_DOCX)
    print(f"✓ Đã xuất báo cáo Word: {OUT_DOCX}")


if __name__ == '__main__':
    main()
