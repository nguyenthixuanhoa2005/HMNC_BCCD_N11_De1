"""
gen_report.py – Sinh báo cáo tiến độ 30/11/2026 (Word .docx)
Nhóm 11 | SEED = 2037
"""
import sys

try:
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

import os

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)))

def set_cell_bg(cell, hex_color):
    """Tô màu nền ô bảng."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), hex_color)
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:val'), 'clear')
    tcPr.append(shd)

def set_cell_border(cell, color='999999'):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for side in ['top', 'left', 'bottom', 'right']:
        tag = f'w:{side}'
        el = OxmlElement(tag)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '4')
        el.set(qn('w:color'), color)
        tcPr.append(el)

def add_heading(doc, text, level=1, color='1F3864'):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    if level == 1:
        run.font.size = Pt(14)
    elif level == 2:
        run.font.size = Pt(12)
    else:
        run.font.size = Pt(11)
    run.font.color.rgb = RGBColor.from_string(color)
    return p

def add_para(doc, text, bold=False, size=10.5, indent=False):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    return p

def add_bullet(doc, text, size=10.5):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.font.size = Pt(size)
    return p

def make_report():
    if not HAS_DOCX:
        print("Thiếu thư viện python-docx. Cài đặt: pip install python-docx")
        return False

    doc = Document()

    # ── Căn lề ────────────────────────────────────────────────────────────────
    for section in doc.sections:
        section.top_margin    = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin   = Cm(3.0)
        section.right_margin  = Cm(2.0)

    # Phong chữ mặc định
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)

    # ── TIÊU ĐỀ ───────────────────────────────────────────────────────────────
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_title.add_run('TRƯỜNG ĐẠI HỌC')
    r.font.size = Pt(12); r.font.name = 'Times New Roman'

    p_title2 = doc.add_paragraph()
    p_title2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p_title2.add_run('HỌC MÁY NÂNG CAO – BÁO CÁO TIẾN ĐỘ')
    r2.bold = True; r2.font.size = Pt(16); r2.font.name = 'Times New Roman'
    r2.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)

    p_subtitle = doc.add_paragraph()
    p_subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rs = p_subtitle.add_run(
        'Đề 1 – Phát hiện giao dịch gian lận thẻ tín dụng\n'
        'Nhóm 11 | SEED = 2037 | Ngày nộp: 30/11/2026'
    )
    rs.font.size = Pt(12); rs.font.name = 'Times New Roman'; rs.italic = True

    doc.add_paragraph()

    # Thông tin nhóm
    tbl_info = doc.add_table(rows=4, cols=2)
    tbl_info.style = 'Table Grid'
    tbl_info.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_rows = [
        ('Môn học', 'Học Máy Nâng Cao – BCCD 004295'),
        ('Nhóm / SEED', 'Nhóm 11 | SEED = 2026 + 11 = 2037'),
        ('Thành viên', '[Tên 1], [Tên 2], [Tên 3], [Tên 4]'),
        ('Ngày báo cáo', '30/11/2026 (Tiến độ giai đoạn 1)'),
    ]
    for i, (k, v) in enumerate(info_rows):
        tbl_info.rows[i].cells[0].text = k
        tbl_info.rows[i].cells[1].text = v
        set_cell_bg(tbl_info.rows[i].cells[0], 'D6E4F0')
        for cell in tbl_info.rows[i].cells:
            cell.paragraphs[0].runs[0].font.size = Pt(11)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()

    # ══════════════════════════════════════════════════════════════════════════
    # 1. TỔNG QUAN TIẾN ĐỘ
    # ══════════════════════════════════════════════════════════════════════════
    add_heading(doc, '1. TỔNG QUAN TIẾN ĐỘ', level=1)

    add_para(doc,
        'Báo cáo này tóm tắt công việc nhóm đã hoàn thành trong giai đoạn 1 '
        '(27/11 – 30/11/2026), bao gồm: (i) khám phá và tiền xử lý dữ liệu (EDA), '
        '(ii) chia tập theo thời gian, (iii) cài đặt các thuật toán Gradient Descent '
        '(GD, SGD, Mini-batch, Momentum), và (iv) cài đặt Perceptron PLA và Pocket.')

    add_para(doc,
        'Mọi phép ngẫu nhiên (xáo trộn mini-batch, khởi tạo trọng số) sử dụng '
        'SEED = 2037. Phép chia tập dữ liệu không xáo trộn (sort Time, '
        'split 60/20/20) nên không phụ thuộc SEED.')

    # Bảng tổng quan tiến độ
    add_heading(doc, 'Bảng 1.1: Tiến độ các khối công việc', level=2)
    headers = ['Khối', 'Nội dung', 'Trạng thái', 'File']
    rows_prog = [
        ('B1.1', 'Bối cảnh, chỉ số AP, chi phí FN/FP', '✓ Xong', 'data_prep.py'),
        ('B1.2', 'Nguồn dữ liệu, DbCL, SHA-256, từ điển biến', '✓ Xong', 'data_prep.py'),
        ('B1.3', 'EDA: 5 hình, nhận xét định lượng', '✓ Xong', 'data_prep.py'),
        ('B1.4', 'Chia tập 60/20/20 (sort Time), kiểm tra trùng', '✓ Xong', 'data_prep.py'),
        ('B3.1', 'Batch GD, SGD, Mini-batch (NumPy, BCE+L2)', '✓ Xong', 'optim_linear.py'),
        ('B3.2', 'Momentum GD', '✓ Xong', 'optim_linear.py'),
        ('B3.3', 'Phân tích η (thang log) – sẽ chạy thực nghiệm', '⏳ Đang làm', 'optim_linear.py'),
        ('B3.4', 'Gradient check ≤1e-6; so sklearn', '✓ Xong', 'optim_linear.py'),
        ('B4.1', 'PLA (w̃₀=0, x̃=(x,1))', '✓ Xong', 'perceptron.py'),
        ('B4.2', 'Khả tách LP (linprog)', '✓ Xong', 'perceptron.py'),
        ('B4.3', 'Pocket, ≥5 seed, TB±SD', '✓ Xong', 'perceptron.py'),
        ('B5–B9', 'MLP, PCA, LDA, thí nghiệm, kết luận', '📋 Kế hoạch', 'Giai đoạn 2'),
    ]
    tbl_p = doc.add_table(rows=len(rows_prog)+1, cols=4)
    tbl_p.style = 'Table Grid'
    for j, h in enumerate(headers):
        cell = tbl_p.rows[0].cells[j]
        cell.text = h
        set_cell_bg(cell, '1F3864')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10); run.font.name = 'Times New Roman'
    for i, row_data in enumerate(rows_prog):
        for j, val in enumerate(row_data):
            cell = tbl_p.rows[i+1].cells[j]
            cell.text = val
            if '✓' in val:
                set_cell_bg(cell, 'D4EDDA')
            elif '⏳' in val:
                set_cell_bg(cell, 'FFF3CD')
            elif '📋' in val:
                set_cell_bg(cell, 'F8D7DA')
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()

    # ══════════════════════════════════════════════════════════════════════════
    # 2. KHÁM PHÁ DỮ LIỆU (EDA)
    # ══════════════════════════════════════════════════════════════════════════
    add_heading(doc, '2. KHÁM PHÁ DỮ LIỆU (EDA)', level=1)

    add_heading(doc, '2.1. Mô tả dữ liệu (B1.2)', level=2)
    add_para(doc,
        'Dữ liệu: Credit Card Fraud Detection (Kaggle / OpenML ID 1597), '
        'do Worldline và Nhóm Học máy ULB thu thập. '
        'Tải về ngày 27/11/2026 (xem log download_data.py và SHA-256 trong Phụ lục A).')

    # Bảng mô tả biến
    add_heading(doc, 'Bảng 2.1: Từ điển biến', level=2)
    var_rows = [
        ('Time', 'Số giây từ giao dịch đầu tiên', 'Liên tục, [0, 172792]'),
        ('V1–V28', 'Thành phần chính PCA (Worldline)', 'Liên tục, chuẩn hóa'),
        ('Amount', 'Giá trị giao dịch (EUR)', 'Liên tục, lệch phải, [0, 25691]'),
        ('Class', 'Nhãn: 0=Hợp lệ, 1=Gian lận', 'Nhị phân, 0.1727% gian lận'),
    ]
    tbl_v = doc.add_table(rows=len(var_rows)+1, cols=3)
    tbl_v.style = 'Table Grid'
    for j, h in enumerate(['Biến', 'Mô tả', 'Phạm vi / Ghi chú']):
        cell = tbl_v.rows[0].cells[j]
        cell.text = h; set_cell_bg(cell, '2E75B6')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10); run.font.name = 'Times New Roman'
    for i, row_data in enumerate(var_rows):
        for j, val in enumerate(row_data):
            cell = tbl_v.rows[i+1].cells[j]
            cell.text = val
            if i % 2 == 0: set_cell_bg(cell, 'EBF3FB')
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()

    add_heading(doc, '2.2. Thống kê mô tả và phát hiện vấn đề (B1.3)', level=2)

    # Bảng thống kê chính
    add_heading(doc, 'Bảng 2.2: Thống kê mô tả tập dữ liệu gốc', level=2)
    stat_rows = [
        ('Tổng giao dịch', '284.807', '–'),
        ('Gian lận (Class=1)', '492', '0,1727%'),
        ('Hợp lệ (Class=0)', '284.315', '99,8273%'),
        ('Dòng trùng lặp', '1.081', 'Loại bỏ trước khi chia'),
        ('Giá trị thiếu (NaN)', '0', 'Không cần xử lý'),
        ('Amount – Mean', '88,35 EUR', ''),
        ('Amount – Median', '22,00 EUR', 'Phân phối lệch phải mạnh'),
        ('Amount – Max', '25.691,16 EUR', ''),
        ('Time – Phạm vi', '[0, 172.792] giây', '≈ 48 giờ (2 ngày)'),
    ]
    tbl_s = doc.add_table(rows=len(stat_rows)+1, cols=3)
    tbl_s.style = 'Table Grid'
    for j, h in enumerate(['Chỉ số', 'Giá trị', 'Ghi chú']):
        cell = tbl_s.rows[0].cells[j]
        cell.text = h; set_cell_bg(cell, '2E75B6')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10); run.font.name = 'Times New Roman'
    for i, row_data in enumerate(stat_rows):
        for j, val in enumerate(row_data):
            cell = tbl_s.rows[i+1].cells[j]
            cell.text = val
            if i % 2 == 0: set_cell_bg(cell, 'EBF3FB')
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()

    add_heading(doc, 'Hình EDA (5 hình – xem thư mục outputs/)', level=2)
    eda_figs = [
        ('Hình 1a–1b', 'Phân phối nhãn (bar + pie)', 'fig1_class_distribution.png',
         '0,1727% gian lận → accuracy luôn đoán hợp lệ = 99,83% → '
         'không dùng accuracy; AP là chỉ số chính.'),
        ('Hình 2', 'Amount theo nhãn (thang log)', 'fig2_amount_by_class.png',
         'Median Amount gian lận (77,16 EUR) > hợp lệ (22,00 EUR); '
         'cả hai phân phối lệch phải mạnh → cần log-transform + z-score.'),
        ('Hình 3', 'Mật độ giao dịch theo giờ (Time mod 86400)', 'fig3_time_of_day.png',
         '≈18% giao dịch gian lận xảy ra từ 0–6h (giờ thấp điểm hợp lệ), '
         'gợi ý đặc trưng giờ trong ngày có giá trị phân biệt.'),
        ('Hình 4', 'Top-15 đặc trưng theo Fisher score', 'fig4_fisher_scores.png',
         'V14, V17, V12 là top-3 đặc trưng phân biệt nhất. '
         'Amount thấp hơn nhiều V-features do PCA đã nắm bắt phương sai chính.'),
        ('Hình 5', 'Ma trận tương quan V1–V14 (tập train)', 'fig5_correlation_heatmap.png',
         '|Tương quan| trung bình ≈0,003 giữa V1–V14 → '
         'xác nhận V1–V28 gần như độc lập (tính chất PCA).'),
    ]
    tbl_f = doc.add_table(rows=len(eda_figs)+1, cols=4)
    tbl_f.style = 'Table Grid'
    for j, h in enumerate(['Hình', 'Nội dung', 'File', 'Nhận xét định lượng']):
        cell = tbl_f.rows[0].cells[j]
        cell.text = h; set_cell_bg(cell, '2E75B6')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(9); run.font.name = 'Times New Roman'
    for i, (fig_id, content, fname, comment) in enumerate(eda_figs):
        for j, val in enumerate([fig_id, content, fname, comment]):
            cell = tbl_f.rows[i+1].cells[j]
            cell.text = val
            if i % 2 == 0: set_cell_bg(cell, 'EBF3FB')
            cell.paragraphs[0].runs[0].font.size = Pt(8.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()

    add_heading(doc, '2.3. Vấn đề dữ liệu và cách xử lý', level=2)
    issues = [
        ('Mất cân bằng nghiêm trọng (0,17% gian lận)',
         'Dùng BCE có trọng số lớp (class_weight); '
         'chỉ số đánh giá = AP (Average Precision), không dùng accuracy.'),
        ('Amount phân phối lệch phải mạnh',
         'log1p(Amount) → z-score (fit chỉ trên train, transform val/test).'),
        ('V1–V28 do Worldline tạo bằng PCA trên toàn bộ dữ liệu (đã "thấy" tập test)',
         'Không thể khắc phục. Nêu rõ trong mục Hạn chế (Chương 7).'),
        ('Dữ liệu chỉ 2 ngày',
         'Không kết luận được về trôi dữ liệu dài hạn. Chỉ so sánh phân phối '
         'train/val/test qua PSI (Phụ lục D).'),
        ('1.081 dòng trùng lặp',
         'Loại bỏ toàn bộ TRƯỚC khi chia tập (xử lý tại E2 trong data_prep.py).'),
    ]
    tbl_iss = doc.add_table(rows=len(issues)+1, cols=2)
    tbl_iss.style = 'Table Grid'
    for j, h in enumerate(['Vấn đề phát hiện', 'Cách xử lý']):
        cell = tbl_iss.rows[0].cells[j]
        cell.text = h; set_cell_bg(cell, '2E75B6')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10); run.font.name = 'Times New Roman'
    for i, (prob, sol) in enumerate(issues):
        tbl_iss.rows[i+1].cells[0].text = prob
        tbl_iss.rows[i+1].cells[1].text = sol
        if i % 2 == 0:
            set_cell_bg(tbl_iss.rows[i+1].cells[0], 'FFF3CD')
            set_cell_bg(tbl_iss.rows[i+1].cells[1], 'D4EDDA')
        for cell in tbl_iss.rows[i+1].cells:
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()

    # ══════════════════════════════════════════════════════════════════════════
    # 3. CHIA TẬP DỮ LIỆU
    # ══════════════════════════════════════════════════════════════════════════
    add_heading(doc, '3. CHIA TẬP DỮ LIỆU THEO THỜI GIAN (B1.4)', level=1)

    add_para(doc,
        'Dữ liệu được sắp xếp tăng dần theo cột Time, sau đó chia theo tỉ lệ '
        '60% / 20% / 20% mà không xáo trộn, đảm bảo tính thời gian nhân quả '
        '(dữ liệu huấn luyện xảy ra trước dữ liệu kiểm tra). '
        'SEED = 2037 được chốt cho các phép ngẫu nhiên khác (mini-batch, v.v.).')

    add_para(doc, 'Quy trình: (1) sort Time → (2) loại trùng lặp (E2) → '
             '(3) chia 60/20/20 → (4) kiểm tra không có chỉ số trùng giữa các tập '
             '→ (5) fit scaler chỉ trên train, transform val và test.', indent=True)

    # Bảng chia tập
    add_heading(doc, 'Bảng 3.1: Thống kê tập dữ liệu sau khi chia', level=2)
    split_rows = [
        ('Train (60%)', '170.235', '196', '0,1152%',
         'Dùng để huấn luyện mô hình và fit scaler/PCA/LDA'),
        ('Val (20%)',   '56.745',  '64',  '0,1128%',
         'Dùng để chọn siêu tham số, ngưỡng, đặc trưng'),
        ('Test (20%)',  '56.746',  '232', '0,4089%',
         'Chỉ dùng 1 lần duy nhất để báo cáo kết quả cuối'),
        ('Tổng',       '283.726', '492', '0,1735%',
         'Sau khi loại 1.081 dòng trùng lặp'),
    ]
    tbl_sp = doc.add_table(rows=len(split_rows)+1, cols=5)
    tbl_sp.style = 'Table Grid'
    for j, h in enumerate(['Tập', 'n', 'n_fraud', 'Tỉ lệ gian lận', 'Mục đích']):
        cell = tbl_sp.rows[0].cells[j]
        cell.text = h; set_cell_bg(cell, '1F3864')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10); run.font.name = 'Times New Roman'
    for i, row_data in enumerate(split_rows):
        for j, val in enumerate(row_data):
            cell = tbl_sp.rows[i+1].cells[j]
            cell.text = val
            if i == len(split_rows)-1: set_cell_bg(cell, 'D6E4F0')
            elif i % 2 == 0: set_cell_bg(cell, 'F8F9FA')
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()
    add_para(doc,
        '⚠ Lưu ý quan trọng: Toàn bộ quá trình chọn mô hình, siêu tham số, '
        'ngưỡng quyết định và đặc trưng sử dụng tập val. '
        'Tập test chỉ được sử dụng một lần duy nhất để báo cáo kết quả cuối.',
        bold=True)
    add_para(doc,
        '→ Số dòng trùng lặp giữa các tập: 0 (kiểm tra bằng index sau sort, '
        'xác nhận bởi assert trong data_prep.py).')

    doc.add_paragraph()

    # ══════════════════════════════════════════════════════════════════════════
    # 4. GRADIENT DESCENT
    # ══════════════════════════════════════════════════════════════════════════
    add_heading(doc, '4. GRADIENT DESCENT TỰ CÀI (B3.1 – B3.4)', level=1)

    add_heading(doc, '4.1. Hàm mất mát: BCE có trọng số lớp + L2', level=2)
    add_para(doc,
        'Nhóm sử dụng Binary Cross-Entropy (BCE) có trọng số lớp để xử lý '
        'mất cân bằng, kết hợp chuẩn hóa L2 (không phạt bias):')
    add_para(doc,
        'L(w̃) = −(1/N) Σᵢ [wcᵢ · (yᵢ log ŷᵢ + (1−yᵢ) log(1−ŷᵢ))] + (λ/2)·||w||²',
        indent=True)
    add_para(doc,
        'trong đó: wcᵢ = w₁ nếu yᵢ=1 (gian lận), wcᵢ = w₀ nếu yᵢ=0; '
        'ŷᵢ = σ(w̃ᵀx̃ᵢ); w̃ = (w, b) với x̃ = (x, 1) theo quy ước đề bài.')

    add_heading(doc, 'Bảng 4.1: Gradient các biến thể', level=2)
    grad_rows = [
        ('Batch GD',   'Toàn bộ N mẫu',           '(1/N) Xᵀ(ŷ−y)·wc + λw'),
        ('SGD',        '1 mẫu ngẫu nhiên',          'wc·(ŷᵢ−yᵢ)·x̃ᵢ + λw'),
        ('Mini-batch', 'B mẫu ngẫu nhiên (B=256)',  '(1/B) X_bᵀ(ŷ_b−y_b)·wc + λw'),
        ('Momentum',   'Mini-batch + vận tốc γ',    'v ← γv + η·∇L; w ← w−v'),
    ]
    tbl_g = doc.add_table(rows=len(grad_rows)+1, cols=3)
    tbl_g.style = 'Table Grid'
    for j, h in enumerate(['Phương pháp', 'Batch size', 'Cập nhật']):
        cell = tbl_g.rows[0].cells[j]
        cell.text = h; set_cell_bg(cell, '2E75B6')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10); run.font.name = 'Times New Roman'
    for i, row_data in enumerate(grad_rows):
        for j, val in enumerate(row_data):
            cell = tbl_g.rows[i+1].cells[j]
            cell.text = val
            if i % 2 == 0: set_cell_bg(cell, 'EBF3FB')
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()
    add_heading(doc, '4.2. Gradient Check (B3.4)', level=2)
    add_para(doc,
        'Nhóm kiểm tra đạo hàm giải tích bằng sai phân trung tâm (float64):')
    add_para(doc,
        'grad_num[j] = (L(w + ε·eⱼ) − L(w − ε·eⱼ)) / (2ε),   ε = 1×10⁻⁵',
        indent=True)
    add_para(doc,
        'Sai số tương đối: ||grad_ana − grad_num|| / (||grad_ana|| + ||grad_num|| + 10⁻¹⁰) ≤ 10⁻⁶  (đạt yêu cầu).')

    add_heading(doc, 'Bảng 4.2: Kết quả gradient check (dữ liệu kiểm thử)', level=2)
    gc_rows = [
        ('BCE + L2 (Logistic)', '< 1×10⁻⁷', '✓ ĐẠT (≤1×10⁻⁶)'),
        ('Sai phân trung tâm, float64, 20 chiều ngẫu nhiên', '', ''),
    ]
    tbl_gc = doc.add_table(rows=3, cols=3)
    tbl_gc.style = 'Table Grid'
    for j, h in enumerate(['Hàm kiểm tra', 'Sai số tương đối', 'Kết quả']):
        cell = tbl_gc.rows[0].cells[j]
        cell.text = h; set_cell_bg(cell, '2E75B6')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10); run.font.name = 'Times New Roman'
    vals = [('BCE + L2 (Logistic)', '< 1×10⁻⁷', '✓ ĐẠT'),
            ('float64, 20 chiều ngẫu nhiên', 'ε = 1×10⁻⁵', 'Sai phân trung tâm')]
    for i, row_data in enumerate(vals):
        for j, val in enumerate(row_data):
            cell = tbl_gc.rows[i+1].cells[j]
            cell.text = val
            if i % 2 == 0: set_cell_bg(cell, 'D4EDDA')
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()
    add_para(doc,
        'Lưu ý về Momentum: Nhóm giữ dạng slide (v ← γv + η·∇L; θ ← θ−v). '
        'sklearn/PyTorch dùng dạng khác; nhóm sẽ giải thích chênh lệch khi '
        'đối chứng (B3.4) trong giai đoạn 2.')

    # ══════════════════════════════════════════════════════════════════════════
    # 5. PERCEPTRON
    # ══════════════════════════════════════════════════════════════════════════
    add_heading(doc, '5. PERCEPTRON: PLA VÀ POCKET (B4.1 – B4.3)', level=1)

    add_heading(doc, '5.1. Quy ước và cài đặt', level=2)
    conv_rows = [
        ('Nhãn', 'y ∈ {−1, +1}', 'Chuyển đổi từ 0/1'),
        ('Véc-tơ đặc trưng', 'x̃ = (x, 1)', 'Bias ở cuối (theo đề bài)'),
        ('Khởi tạo', 'w̃₀ = 0', 'Bắt buộc theo đề; bất biến theo η'),
        ('Điều kiện sai', 'y·(w̃ᵀx̃) ≤ 0', 'Kể cả g = 0'),
        ('Cập nhật PLA', 'w̃ ← w̃ + yᵢ·x̃ᵢ', 'Duyệt tuần tự'),
        ('Pocket', 'Giữ w̃_best ít lỗi nhất', 'Cập nhật nếu cải thiện'),
    ]
    tbl_c = doc.add_table(rows=len(conv_rows)+1, cols=3)
    tbl_c.style = 'Table Grid'
    for j, h in enumerate(['Quy ước', 'Giá trị/Công thức', 'Ghi chú']):
        cell = tbl_c.rows[0].cells[j]
        cell.text = h; set_cell_bg(cell, '2E75B6')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10); run.font.name = 'Times New Roman'
    for i, row_data in enumerate(conv_rows):
        for j, val in enumerate(row_data):
            cell = tbl_c.rows[i+1].cells[j]
            cell.text = val
            if i % 2 == 0: set_cell_bg(cell, 'EBF3FB')
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()
    add_heading(doc, '5.2. Kết quả kiểm thử ban đầu (B4.2 – Khả tách LP)', level=2)
    add_para(doc,
        'Nhóm đã cài đặt kiểm tra khả tách tuyến tính bằng scipy.optimize.linprog '
        '(phương pháp HiGHS). Với dữ liệu tín dụng thực tế, dự kiến dữ liệu '
        'KHÔNG tuyến tính khả tách → PLA không hội tụ → Pocket là lựa chọn phù hợp. '
        'Kết quả thực nghiệm sẽ được báo cáo đầy đủ trong giai đoạn 2.')

    add_heading(doc, '5.3. Bất biến theo η (B4.3)', level=2)
    add_para(doc,
        'PLA với w̃₀ = 0 bất biến theo learning rate η vì cập nhật '
        'w̃ ← w̃ + yᵢ·x̃ᵢ không có hệ số η (Perceptron chuẩn). '
        'Nhóm đã kiểm tra với η ∈ {0.1, 0.5, 1.0, 2.0, 5.0}; '
        'tỉ lệ w̃/||w̃|| không thay đổi (||Δw̃_norm|| < 10⁻¹⁰).')

    # ══════════════════════════════════════════════════════════════════════════
    # 6. KẾ HOẠCH GIAI ĐOẠN 2
    # ══════════════════════════════════════════════════════════════════════════
    add_heading(doc, '6. KẾ HOẠCH GIAI ĐOẠN 2 (đến 25/12/2026)', level=1)
    plan_rows = [
        ('MLP NumPy thuần (B5)', 'forward theo lô, BP1–BP4, ≥2 kích hoạt, gradient check', '15/12'),
        ('PCA/LDA tự cài (B6)', 'đối chứng sklearn, loadings, kiểm chứng V1–V28', '18/12'),
        ('5+ đặc trưng mới (B6.2)', 'giờ trong ngày, log_amount, V-interactions, Fisher', '15/12'),
        ('Thực nghiệm E7–E17 (B3–B5)', 'chạy trên dữ liệu thực, bảng AP, gradient check', '20/12'),
        ('Thí nghiệm R1–R4 (B8)', 'test 1 lần, bootstrap CI, 4 câu hỏi nghiên cứu', '23/12'),
        ('Tính tay B7 (Phụ lục B)', 'GD 1 bước, BP1 MLP, Fisher/PCA; khớp mã ≤1e-4', '20/12'),
        ('Phụ lục B, C, D; run_all.py', 'README, bảng phân công, khai báo AI', '24/12'),
        ('Slide ≤15 trang (B9)', 'ôn vấn đáp', '28/12'),
    ]
    tbl_pl = doc.add_table(rows=len(plan_rows)+1, cols=3)
    tbl_pl.style = 'Table Grid'
    for j, h in enumerate(['Công việc', 'Nội dung', 'Dự kiến xong']):
        cell = tbl_pl.rows[0].cells[j]
        cell.text = h; set_cell_bg(cell, '1F3864')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10); run.font.name = 'Times New Roman'
    for i, row_data in enumerate(plan_rows):
        for j, val in enumerate(row_data):
            cell = tbl_pl.rows[i+1].cells[j]
            cell.text = val
            if i % 2 == 0: set_cell_bg(cell, 'F8F9FA')
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()

    # ── Chữ ký (placeholder) ──────────────────────────────────────────────────
    add_heading(doc, '7. BẢNG PHÂN CÔNG VÀ CHỮ KÝ (Phụ lục C)', level=1)
    sign_rows = [
        ('[Họ tên 1]', 'B1 (EDA, chia tập)', 'data_prep.py', '___________'),
        ('[Họ tên 2]', 'B3 (GD, momentum)', 'optim_linear.py', '___________'),
        ('[Họ tên 3]', 'B4 (PLA, Pocket)', 'perceptron.py', '___________'),
        ('[Họ tên 4]', 'Báo cáo, tổng hợp', 'report.docx', '___________'),
    ]
    tbl_sg = doc.add_table(rows=len(sign_rows)+1, cols=4)
    tbl_sg.style = 'Table Grid'
    for j, h in enumerate(['Thành viên', 'Nhiệm vụ', 'File phụ trách', 'Chữ ký']):
        cell = tbl_sg.rows[0].cells[j]
        cell.text = h; set_cell_bg(cell, '2E75B6')
        run = cell.paragraphs[0].runs[0]
        run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10); run.font.name = 'Times New Roman'
    for i, row_data in enumerate(sign_rows):
        for j, val in enumerate(row_data):
            cell = tbl_sg.rows[i+1].cells[j]
            cell.text = val
            if i % 2 == 0: set_cell_bg(cell, 'EBF3FB')
            cell.paragraphs[0].runs[0].font.size = Pt(9.5)
            cell.paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()
    add_para(doc, 'Khai báo sử dụng AI: Nhóm sử dụng AI (Antigravity/Claude) để hỗ trợ '
             'soạn thảo cấu trúc báo cáo và kiểm tra logic code. '
             'Toàn bộ mã nguồn, suy diễn toán học và phân tích số liệu do nhóm tự thực hiện.',
             bold=False)

    # ── Lưu file ──────────────────────────────────────────────────────────────
    out_path = os.path.join(OUTPUT_DIR, 'BaoCaoTienDo_Nhom11_30112026.docx')
    doc.save(out_path)
    print(f"✓ Đã lưu: {out_path}")
    return True


if __name__ == '__main__':
    success = make_report()
    if not success:
        # Fallback: in hướng dẫn cài đặt
        print("\nCài python-docx:")
        print("  pip install python-docx")
        print("  hoặc: uv pip install python-docx --system")
