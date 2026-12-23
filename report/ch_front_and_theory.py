"""
ch_front_and_theory.py – Trang bìa (Phụ lục 1), Danh mục, Ký hiệu, Chương 1 (B1) & Chương 2 (B2)
Đề 1 – Nhóm 11 | SEED = 2037
"""

import os
import pandas as pd
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

from omml_helper import (
    NAVY, DARK, MUTED, new_section, add_toc_field, add_p, add_bullet,
    add_chapter_heading, add_h2, add_h3, add_omml_equation, add_figure,
    add_styled_table, fmt_vn
)


def build_front_matter(doc, root_dir: str):
    """Trang bìa (Section 0, không đánh số) và Lời cam đoan/Mục lục/Danh mục/Ký hiệu (Section 1, La Mã)."""
    # ── TRANG BÌA (Theo đúng mẫu Phụ lục 1 của Đề bài) ───────────────────────
    add_p(doc, '<b>TRƯỜNG ĐẠI HỌC ĐIỆN LỰC</b>', align=WD_ALIGN_PARAGRAPH.CENTER, size=13.5, space_after=2, color=NAVY)
    add_p(doc, '<b>KHOA CÔNG NGHỆ THÔNG TIN</b>', align=WD_ALIGN_PARAGRAPH.CENTER, size=13.5, space_after=6, color=NAVY)
    add_p(doc, 'HỌC PHẦN: HỌC MÁY NÂNG CAO (MÃ HỌC PHẦN: 004295)', align=WD_ALIGN_PARAGRAPH.CENTER, size=12.5, space_after=28, color=MUTED)

    add_p(doc, '<b>BÁO CÁO CHUYÊN ĐỀ</b>', align=WD_ALIGN_PARAGRAPH.CENTER, size=20, space_after=6, color=NAVY)
    add_p(doc, '<b>HỌC PHẦN: HỌC MÁY NÂNG CAO</b>', align=WD_ALIGN_PARAGRAPH.CENTER, size=15, space_after=14, color=NAVY)
    add_p(doc, '<b>ĐỀ SỐ 1: PHÁT HIỆN GIAO DỊCH GIAN LẬN THẺ TÍN DỤNG</b>', align=WD_ALIGN_PARAGRAPH.CENTER, size=15.5, space_after=8, color=NAVY)
    add_p(
        doc,
        '<i>Khảo sát tối ưu hóa bậc nhất, Perceptron/Pocket, Mạng neural nhiều lớp tự cài đặt NumPy, '
        'PCA/LDA và chiến lược quyết định theo chi phí trên dữ liệu mất cân bằng nghiêm trọng</i>',
        align=WD_ALIGN_PARAGRAPH.CENTER, size=12.5, space_after=22, color=DARK
    )

    tbl = doc.add_table(rows=6, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="10" w:color="1B365D"/>'
        '<w:bottom w:val="single" w:sz="10" w:color="1B365D"/>'
        '<w:left w:val="single" w:sz="6" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="6" w:color="CBD5E1"/>'
        '<w:insideH w:val="single" w:sz="4" w:color="E2E8F0"/>'
        '<w:insideV w:val="single" w:sz="4" w:color="E2E8F0"/>'
        '</w:tblBorders>'
    ))
    cover_info = [
        ('Giảng viên hướng dẫn', '[Họ và tên Giảng viên hướng dẫn]'),
        ('Lớp học phần & Nhóm', '[Mã lớp học phần] – Mã nhóm G = 11 – SEED = 2037'),
        ('Sinh viên thực hiện', '1. Nguyễn Thị Xuân Hoa (Nhóm trưởng) – [MSSV 1]\n'
                                 '2. Lê Quỳnh Trang – [MSSV 2]\n'
                                 '3. Nguyễn Thị Thùy Nhâm – [MSSV 3]\n'
                                 '4. Hoàng Nam Khánh – [MSSV 4]'),
        ('Phạm vi thuật toán lõi', 'Tự cài NumPy 100%: Batch/SGD/Mini-batch/Momentum/NAG/Adam, PLA/Pocket, MLP/BP, MyPCA/MyLDA'),
        ('Bộ dữ liệu kiểm chứng', 'Credit Card Fraud Detection (ULB & Worldline), 284.807 giao dịch (492 gian lận)'),
        ('Lưu ý mã nguồn tái lập', 'Chạy một lệnh: python run_all.py --seed 2037 (thời gian CPU: 2.421,08 giây ≤ 60 phút)'),
    ]
    for i, (k, v) in enumerate(cover_info):
        c0, c1 = tbl.rows[i].cells[0], tbl.rows[i].cells[1]
        c0.width, c1.width = Cm(5.1), Cm(10.9)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before, p0.paragraph_format.space_after = Pt(4), Pt(4)
        p0.paragraph_format.line_spacing = 1.2
        r0 = p0.add_run(k)
        r0.font.name, r0.font.size, r0.font.bold = 'Times New Roman', Pt(12), True
        r0.font.color.rgb = NAVY

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before, p1.paragraph_format.space_after = Pt(4), Pt(4)
        p1.paragraph_format.line_spacing = 1.2
        r1 = p1.add_run(v)
        r1.font.name, r1.font.size = 'Times New Roman', Pt(12)
        r1.font.color.rgb = DARK

    add_p(doc, ' ', size=13, space_after=24)
    add_p(doc, '<b>Hà Nội, tháng 12 năm 2026</b>', align=WD_ALIGN_PARAGRAPH.CENTER, size=13, space_after=0, color=NAVY)

    # ── SECTION 1: PHẦN MỞ ĐẦU (số trang La Mã i, ii, iii...) ────────────────
    new_section(doc, fmt='lowerRoman', restart_at=1, suppress_footer=False)

    add_chapter_heading(doc, 'LỜI CAM ĐOAN', page_break=False)
    add_p(
        doc,
        'Nhóm 11 (mã nhóm G = 11) xin cam đoan toàn bộ mã nguồn, kết quả thực nghiệm, bảng số liệu, biểu đồ trực quan hóa '
        'và phần tính tay đối chiếu trong báo cáo này được thực hiện trung thực, tái lập hoàn toàn bằng Python với hạt giống '
        'cố định <code>SEED = 2026 + 11 = 2037</code> trên bộ dữ liệu công khai Credit Card Fraud Detection của Machine Learning Group '
        '(ULB) hợp tác với Worldline.',
        indent=0.75
    )
    add_p(
        doc,
        'Mọi hàm mất mát, suy dẫn gradient, tối ưu hóa bậc nhất (Batch GD, SGD, Mini-batch, Momentum, Nesterov NAG, Adam), '
        'thuật toán Perceptron (PLA, Pocket), mạng neural nhiều lớp (lan truyền thuận, lan truyền ngược BP1–BP4, kiểm tra gradient '
        'sai phân hữu hạn), PCA và Fisher LDA đều do nhóm tự cài đặt hoàn toàn bằng NumPy (không dùng autograd). Các thư viện '
        '<code>scikit-learn</code> và <code>scipy</code> chỉ được sử dụng cho đối chứng độc lập, chuẩn hóa tiền xử lý, bài toán '
        'quy hoạch tuyến tính khả tách (HiGHS) và các phép đo kiểm định thống kê.',
        indent=0.75
    )
    add_p(
        doc,
        'Bảng phân công chi tiết kèm tỉ lệ đóng góp và chữ ký từng thành viên được trình bày đầy đủ tại <b>Phụ lục B</b>; '
        'bản khai báo trung thực việc sử dụng công cụ AI hỗ trợ tra cứu và rà soát trình bày được ghi rõ tại <b>Phụ lục C</b>; '
        'và bảng truy vết từng bảng biểu/hình vẽ tới mã nguồn nằm tại <b>Phụ lục D</b>.',
        indent=0.75
    )

    # ── MỤC LỤC ───────────────────────────────────────────────────────────────
    add_chapter_heading(doc, 'MỤC LỤC', page_break=True)
    add_p(doc, '<i>(Cập nhật tự động số trang theo Heading 1–3 trong Microsoft Word và bản PDF xuất kèm)</i>',
          size=11, color=MUTED, space_after=4)
    add_toc_field(doc)

    # ── DANH MỤC HÌNH ẢNH (Đánh số theo chương chuẩn Mục 2.3) ────────────────
    add_chapter_heading(doc, 'DANH MỤC HÌNH ẢNH', page_break=True)
    fig_list = [
        ['Hình 1.1', 'Phân phối nhãn mất cân bằng nghiêm trọng (0,1667% gian lận sau loại trùng)', 'Mục 1.3'],
        ['Hình 1.2', 'Phân phối số tiền giao dịch Amount (EUR, thang log) theo nhãn', 'Mục 1.3'],
        ['Hình 1.3', 'Mật độ giao dịch theo giờ trong ngày (kiểm chứng giả định mốc 0 giờ)', 'Mục 1.3'],
        ['Hình 1.4', 'Top-15 đặc trưng phân biệt lớp mạnh nhất theo Fisher Score trên Train', 'Mục 1.3'],
        ['Hình 1.5', 'Ma trận tương quan Pearson đầy đủ 30 biến (Time, V1–V28, Amount)', 'Mục 1.3'],
        ['Hình 3.1', 'Kiểm chứng phương sai giảm dần trên các thành phần V1–V28 (Train)', 'Mục 3.1'],
        ['Hình 3.2', 'Phương sai giải thích và tích lũy của MyPCA tự cài đặt (k90=26, k95=29)', 'Mục 3.3'],
        ['Hình 3.3', 'Phân bố giá trị chiếu 1D của Fisher LDA trên tập kiểm định Val', 'Mục 3.3'],
        ['Hình 3.4', 'Hiện tượng Hughes (n=12.000) và đường cong học theo quy mô huấn luyện', 'Mục 3.4'],
        ['Hình 4.1', 'So sánh quỹ đạo mất mát Batch GD, Mini-batch GD (B=2048) và SGD (B=1)', 'Mục 4.1'],
        ['Hình 4.2', 'So sánh hội tụ Batch GD, Momentum, Nesterov NAG và Adam trên cùng w̃₀', 'Mục 4.1'],
        ['Hình 4.3', 'Ảnh hưởng tốc độ học η và chuẩn hóa z-score lên ổn định (số điều kiện κ_H)', 'Mục 4.2'],
        ['Hình 4.4', 'Diễn biến số lỗi của PLA qua epoch và Pocket giữ nghiệm tốt nhất trong túi', 'Mục 4.3'],
        ['Hình 4.5', 'Biên quyết định 2D trên (V17, V14) của Pocket, Logistic và MLP 2-16-8-1', 'Mục 4.4'],
        ['Hình 5.1', 'Đường cong học theo bộ tối ưu và phân tích tách phần chính quy hóa MLP', 'Mục 5.3'],
        ['Hình 6.1', 'Đường cong Precision–Recall và ROC trên tập kiểm tra cho toàn bộ 8 mô hình', 'Mục 6.1'],
        ['Hình 6.2', 'Đường chi phí theo ngưỡng τ và độ nhạy chi phí c ∈ {2; 5; 10} EUR (R2)', 'Mục 6.2'],
        ['Hình 6.3', 'Biểu đồ độ tin cậy (Reliability Diagram, 6 bin đều) hiệu chỉnh Bayes [4] (R3)', 'Mục 6.3'],
        ['Hình 6.4', 'Độ nhạy AP của MLP theo tỉ lệ nhãn gian lận dùng huấn luyện (R4, 5 seed)', 'Mục 6.4'],
    ]
    add_styled_table(
        doc, ['Số hình', 'Tên biểu đồ', 'Vị trí'], fig_list,
        col_widths_cm=[2.2, 11.4, 2.4], font_size=10.5
    )

    # ── DANH MỤC BẢNG BIỂU ───────────────────────────────────────────────────
    add_chapter_heading(doc, 'DANH MỤC BẢNG BIỂU', page_break=True)
    tbl_list = [
        ['Bảng 0.1', 'Bảng ký hiệu toán học, chữ viết tắt và quy ước đối chiếu Slide', 'Phần mở đầu'],
        ['Bảng 1.1–1.4', 'Từ điển 31 biến, Thống kê mô tả, Ngoại lai IQR và Phân chia thời gian 60/20/20', 'Chương 1'],
        ['Bảng 3.1–3.6', 'Xếp hạng Fisher, Dư thừa tương quan, 6 Đặc trưng mới, PCA/Loadings & So sánh 5 nhóm', 'Chương 3'],
        ['Bảng 4.1–4.7', 'GD/SGD/Mini-batch, Biến thể GD, η/κ_H, Sklearn Logistic, PLA/Pocket, Bất biến η & Val 2D', 'Chương 4'],
        ['Bảng 5.1–5.5', 'GradCheck MLP, Kiến trúc/Khởi tạo, Biến mất gradient, Tối ưu/sklearn & Chính quy hóa', 'Chương 5'],
        ['Bảng 6.1–6.10', 'Tổng hợp Test R1, Kiểm định ghép cặp, R2, R3, R4 PCA/Nhãn, 10 Lỗi, PSI & Triển khai', 'Chương 6'],
        ['Bảng A.1–A.4', '6 mẫu chuẩn hóa và đối chiếu từng bước tính tay B7.1–B7.3 (SEED = 2037)', 'Phụ lục A'],
        ['Bảng B.1 & C.1', 'Bảng phân công & chữ ký thành viên; Khai báo trung thực sử dụng công cụ AI', 'Phụ lục B–C'],
        ['Bảng D.1 & D.2', 'Thông số tái lập môi trường & Truy vết đầy đủ 19 Hình + 41 Bảng trong báo cáo', 'Phụ lục D'],
    ]
    add_styled_table(
        doc, ['Ký hiệu bảng', 'Nội dung chính', 'Chương / Mục'], tbl_list,
        col_widths_cm=[2.8, 10.6, 2.6], font_size=10.5
    )

    # ── BẢNG KÝ HIỆU VÀ CHỮ VIẾT TẮT ─────────────────────────────────────────
    add_chapter_heading(doc, 'BẢNG KÝ HIỆU VÀ CHỮ VIẾT TẮT', page_break=True)
    sym_rows = [
        ['<b>x</b>, <b>x̃</b> = (<b>x</b><sup>T</sup>, 1)<sup>T</sup>', 'Véc-tơ đặc trưng ∈ ℝ<sup>d</sup> và véc-tơ mở rộng ∈ ℝ<sup>d+1</sup>. <i>Quy ước Đề bài (B4.1/B7):</i> đặt thành phần 1 ở cuối (khác (1, <b>x</b>) ở Slide Chương 2); mã nguồn và Phụ lục A tuân nhất quán quy ước Đề bài.'],
        ['<b>w</b>, b, <b>w̃</b> = (<b>w</b><sup>T</sup>, b)<sup>T</sup>', 'Véc-tơ trọng số, hệ số chệch (bias) và véc-tơ tham số mở rộng của mô hình tuyến tính.'],
        ['y ∈ {0, 1}, y<sub>±1</sub> ∈ {−1, +1}', 'Nhãn nhị phân thực tế (1 = gian lận; 0 hoặc −1 = hợp lệ tùy Logistic/MLP hay PLA/Pocket).'],
        ['ŷ, σ(z)', 'Xác suất dự báo gian lận và hàm kích hoạt Logistic σ(z) = 1 / (1 + e<sup>−z</sup>).'],
        ['J(<b>w̃</b>), λ<sub>2</sub>, c<sub>y</sub>', 'Hàm mất mát BCE trung bình có trọng số lớp c<sub>y</sub> và hệ số phạt L<sub>2</sub> (không phạt bias b).'],
        ['η, γ, β<sub>1</sub>, β<sub>2</sub>, ε', 'Tốc độ học (learning rate), hệ số quán tính Momentum/NAG (0,9), tham số Adam (0,9; 0,999; 10<sup>−8</sup>).'],
        ['<b>H</b>, κ<sub>H</sub>, λ<sub>max</sub>', 'Ma trận Hessian của J(<b>w̃</b>), số điều kiện κ<sub>H</sub> = λ<sub>max</sub> / λ<sub>min</sub> và trị riêng cực đại [3, ch. 9].'],
        ['W<sup>(l)</sup>, <b>b</b><sup>(l)</sup>, <b>z</b><sup>(l)</sup>, <b>a</b><sup>(l)</sup>, <b>δ</b><sup>(l)</sup>', 'Ma trận trọng số, véc-tơ bias, tổng tuyến tính, kích hoạt và lỗi lan truyền ngược tại tầng l của MLP.'],
        ['<b>C</b>, λ<sub>j</sub>, <b>v</b><sub>j</sub>, SPE, T<sup>2</sup>', 'Ma trận hiệp phương sai mẫu (chia n−1), trị riêng/véc-tơ riêng PCA, sai số phần dư SPE (Q) và Hotelling T<sup>2</sup>.'],
        ['<b>S</b><sub>W</sub>, F<sub>j</sub>', 'Ma trận tán xạ nội lớp LDA và tiêu chí Fisher Score (mã dùng phương sai gộp s<sub>p</sub><sup>2</sup> ở B7, khác σ<sub>0</sub><sup>2</sup>+σ<sub>1</sub><sup>2</sup> ở Slide Ch. 4).'],
        ['AP (PR-AUC), ROC-AUC', 'Diện tích dưới đường cong Precision–Recall (chỉ số chính) và đường cong ROC (chỉ số phụ).'],
        ['P@k, R@k, F<sub>1</sub>', 'Precision và Recall trong top-k giao dịch điểm cao nhất (0,1%, 0,5%, 1%) và trung bình điều hòa F<sub>1</sub>.'],
        ['BCE, GD / SGD / NAG, PLA', 'Binary Cross-Entropy, Gradient Descent / Stochastic GD / Nesterov Accelerated Gradient, Perceptron Learning Algorithm.'],
        ['CI, IQR, PSI, SMOTE', 'Khoảng tin cậy Bootstrap 95%, Khoảng tứ phân vị, Population Stability Index, Synthetic Minority Over-sampling Technique.'],
        ['FP / FN, EUR', 'Báo nhầm (False Positive), Bỏ sót gian lận (False Negative), đơn vị tiền tệ Euro trong tập dữ liệu ULB.'],
    ]
    add_styled_table(
        doc, ['Ký hiệu / Thuật ngữ', 'Định nghĩa và quy ước sử dụng trong báo cáo'], sym_rows,
        caption='<b>Bảng 0.1:</b> Bảng ký hiệu toán học, chữ viết tắt và đối chiếu quy ước Slide – Đề bài',
        col_widths_cm=[4.8, 11.2], font_size=10.0
    )


def build_ch1_and_ch2(doc, root_dir: str):
    """Chương 1 (B1.1–B1.4) và Chương 2 (B2.1–B2.2 có suy dẫn tự viết và trích dẫn chuẩn)."""
    tab_dir = os.path.join(root_dir, 'results', 'tables')
    fig_dir = os.path.join(root_dir, 'results', 'figures')

    # ── SECTION 2: THÂN BÁO CÁO (Chương 1..6 + Kết luận, số Ả Rập từ 1) ──────
    new_section(doc, fmt='decimal', restart_at=1, suppress_footer=False)

    # =========================================================================
    # CHƯƠNG 1. TỔNG QUAN BÀI TOÁN VÀ DỮ LIỆU (KHỐI B1)
    # =========================================================================
    add_chapter_heading(doc, 'CHƯƠNG 1. TỔNG QUAN BÀI TOÁN VÀ DỮ LIỆU', page_break=False)

    add_h2(doc, '1.1. Bối cảnh nghiệp vụ, các bên liên quan và phát biểu bài toán (B1.1)')
    add_p(
        doc,
        'Trong hoạt động thanh toán thẻ tín dụng, mỗi lần chủ thẻ quẹt thẻ tại đơn vị chấp nhận thẻ (merchant), tổ chức phát hành '
        'phải ra quyết định gần như tức thời (chấp thuận, từ chối hoặc gắn cờ xác minh OTP/cuộc gọi) trước khi giao dịch được tất toán. '
        'Chuỗi vận hành nghiệp vụ gồm bốn bên liên quan trực tiếp: (1) <b>Ngân hàng phát hành</b> thiết lập ngưỡng cảnh báo và ngân sách điều tra; '
        '(2) <b>Bộ phận kiểm soát gian lận</b> chỉ đủ nhân lực thẩm định một tỉ lệ rất nhỏ (0,1%–1%) giao dịch nghi ngờ cao nhất; '
        '(3) <b>Chủ thẻ</b> kỳ vọng bảo vệ tài sản nhưng khó chịu khi thẻ bị khóa nhầm; và (4) <b>Đơn vị chấp nhận thẻ</b> mất doanh thu nếu khách bị từ chối oan. '
        'Sau khi xác minh/khiếu nại, nhãn thật quay lại cập nhật dữ liệu huấn luyện cho chu kỳ mô hình tiếp theo.',
        indent=0.75
    )
    add_p(
        doc,
        'Bài toán đặt ra hàm chi phí bất đối xứng rõ rệt với hai loại sai lầm: <b>Bỏ sót gian lận (FN)</b> làm ngân hàng mất xấp xỉ giá trị '
        'giao dịch <code>Amount<sub>i</sub></code> EUR, trong khi <b>Cảnh báo nhầm (FP)</b> tốn chi phí điều tra <code>c ∈ {2; 5; 10} EUR</code> mỗi cảnh báo. '
        '<i>Ví dụ minh họa cụ thể từ dữ liệu nhóm:</i> nếu bỏ sót một giao dịch gian lận có giá trị bằng trung bình gian lận là <b>123,87 EUR</b> '
        '(hoặc ca lớn <b>2.125,87 EUR</b>), thiệt hại trực tiếp gấp <b>25× đến 425×</b> chi phí xác minh một cảnh báo nhầm ở mức trung bình c = 5 EUR; '
        'trái lại, nếu mô hình báo nhầm quá nhạy để bắt những giao dịch gian lận thăm dò nhỏ chỉ <b>1,00 EUR</b> bằng chi phí xác minh <b>10,00 EUR</b>, '
        'ngân hàng lại lỗ ròng 9,00 EUR mỗi ca xử lý. Biến mục tiêu là nhãn nhị phân <code>Class ∈ {0, 1}</code> (1 = gian lận).',
        indent=0.75
    )
    add_p(
        doc,
        'Vì bộ dữ liệu gốc có 492 giao dịch gian lận trên tổng số 284.807 giao dịch (tỉ lệ <b>0,1727%</b>), một mô hình ngây thơ luôn đoán '
        '<i>“hợp lệ” (y = 0)</i> vẫn đạt <code>Accuracy = 1 − 492 / 284.807 = 99,8273%</code> nhưng bỏ lọt 100% gian lận và chỉ đạt '
        '<code>AP ≈ 0,0017</code>. Do đó, báo cáo không dùng Accuracy mà chọn <b>AP (Average Precision – diện tích dưới đường cong Precision–Recall)</b> '
        'làm chỉ số đánh giá chính nhằm đo chất lượng xếp hạng trên lớp hiếm; các chỉ số phụ gồm <b>ROC-AUC</b>, <b>Precision@k / Recall@k</b> tại '
        'ngân sách cảnh báo 0,1%, 0,5%, 1%, điểm <b>Brier</b> và tổng chi phí kỳ vọng bằng <b>EUR</b> (Yêu cầu R2).',
        indent=0.75
    )

    add_h2(doc, '1.2. Nguồn gốc, giấy phép, kiểm tra toàn vẹn và từ điển dữ liệu (B1.2)')
    add_p(
        doc,
        'Bộ dữ liệu sử dụng là <i>Credit Card Fraud Detection</i> công bố bởi nhóm nghiên cứu Machine Learning Group – Đại học Tự do Bruxelles (ULB) '
        'hợp tác với Worldline, trích dẫn gốc từ công trình của Dal Pozzolo và cộng sự <b>[4]</b>. Tệp <code>creditcard.csv</code> được cung cấp công khai '
        'trên Kaggle (<code>https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud</code>) theo giấy phép <b>Database Contents License (DbCL) v1.0</b> '
        'và bản phản chiếu OpenML mã <b>1597</b> (<code>fetch_openml(data_id=1597)</code>). Nhóm tải kiểm chứng ngày <b>28/11/2026</b> (rà soát lại 04/12/2026), '
        'thu được kích thước <b>143,84 MB</b> (284.807 dòng × 31 cột, 0 giá trị thiếu NaN) với mã băm toàn vẹn kiểm chứng từ <code>data/download_data.py</code>: '
        '<code>SHA-256: 76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89</code>.',
        indent=0.75
    )

    dict_rows = [
        ['Time', 'Số giây trôi qua kể từ giao dịch đầu tiên trong hai ngày thu thập', 'Giây (s)', 'float64', 'Khoảng / Tỉ lệ (≥ 0)'],
        ['V1 – V28', '28 thành phần chính rút trích bằng phép chiếu PCA từ biến gốc đã ẩn danh bởi Worldline', 'Không thứ nguyên (chuẩn hóa ẩn danh)', 'float64', 'Khoảng (lưỡng cực)'],
        ['Amount', 'Số tiền giá trị của giao dịch thanh toán thẻ', 'EUR', 'float64', 'Tỉ lệ (≥ 0, lệch phải)'],
        ['Class', 'Biến mục tiêu nhị phân xác định trạng thái giao dịch (1 = gian lận, 0 = hợp lệ)', 'Nhãn nhị phân', 'int64', 'Định danh {0, 1}'],
    ]
    add_styled_table(
        doc,
        headers=['Tên biến', 'Ý nghĩa mô tả trong bài toán', 'Đơn vị', 'Kiểu lưu trữ', 'Thang đo'],
        rows=dict_rows,
        caption='<b>Bảng 1.1:</b> Từ điển dữ liệu đầy đủ 31 biến gốc của bộ dữ liệu Credit Card Fraud Detection [4]',
        col_widths_cm=[2.3, 6.7, 2.7, 1.9, 2.4], font_size=9.5
    )

    add_h2(doc, '1.3. Phân tích khám phá dữ liệu (EDA) và nhận xét định lượng (B1.3)')
    add_figure(
        doc, os.path.join(fig_dir, 'fig1_class_distribution.png'),
        '<b>Hình 1.1:</b> Phân phối nhãn lớp sau khi làm sạch trùng lặp (283.253 hợp lệ vs 473 gian lận = 0,1667%).',
        width_cm=13.4
    )
    add_p(
        doc,
        '<b>Nhận xét Hình 1.1:</b> Sau khi loại bỏ bản ghi trùng lặp, tỉ lệ gian lận thực tế giảm nhẹ xuống còn <b>0,1667%</b> (tỉ lệ chênh lệch giữa hai lớp '
        'lên tới <b>599 : 1</b>), khẳng định vì sao quy tắc đoán hằng số <i>“luôn hợp lệ”</i> đạt Accuracy 99,8333% nhưng vô dụng về nghiệp vụ và buộc phải tối ưu '
        'theo xếp hạng xác suất hoặc trọng số lớp.',
        indent=0.75
    )

    df_desc = pd.read_csv(os.path.join(tab_dir, 'eda_describe.csv'))
    desc_rows = []
    for _, r in df_desc.iterrows():
        st_lbl = str(r['Thong_ke'])
        row_fmt = [st_lbl]
        for col in ['Time', 'Amount', 'V1', 'V2', 'V3', 'V14', 'V17', 'Class']:
            v = float(r[col])
            if st_lbl == 'count':
                row_fmt.append(f"{int(v):,}".replace(',', '.'))
            elif col in ('Time', 'Amount') and abs(v) >= 100:
                row_fmt.append(f"{v:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.'))
            else:
                row_fmt.append(fmt_vn(v, 4))
        desc_rows.append(row_fmt)
    add_styled_table(
        doc,
        headers=['Thống kê', 'Time (s)', 'Amount (EUR)', 'V1', 'V2', 'V3', 'V14', 'V17', 'Class'],
        rows=desc_rows,
        caption='<b>Bảng 1.2:</b> Thống kê mô tả 8 biến tiêu biểu trên tập dữ liệu đã làm sạch (n = 283.726)',
        col_widths_cm=[1.7, 1.9, 2.0, 1.6, 1.6, 1.6, 1.6, 1.6, 1.6], font_size=9.5
    )

    df_out = pd.read_csv(os.path.join(tab_dir, 'eda_outliers.csv'))
    out_rows = [
        [str(r['Bien']), fmt_vn(r['Q1'], 3), fmt_vn(r['Q3'], 3), fmt_vn(r['IQR'], 3),
         fmt_vn(r['Nguong_tren_IQR'], 2), fmt_vn(r['Ti_le_ngoai_lai_%'], 2) + '%']
        for _, r in df_out.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Biến khảo sát', 'Q1', 'Q3', 'IQR', 'Ngưỡng trên IQR', 'Tỉ lệ ngoại lai (%)'],
        rows=out_rows,
        caption='<b>Bảng 1.3:</b> Phân tích giá trị ngoại lai theo quy tắc tứ phân vị (Q3 + 1,5·IQR) trên tập Train',
        col_widths_cm=[2.6, 2.4, 2.4, 2.4, 3.1, 3.1]
    )

    add_figure(
        doc, os.path.join(fig_dir, 'fig2_amount_by_class.png'),
        '<b>Hình 1.2:</b> Phân phối giá trị giao dịch Amount (EUR, thang log trục tung) giữa hai lớp.',
        width_cm=13.4
    )
    add_p(
        doc,
        '<b>Nhận xét Hình 1.2 & Bảng 1.2–1.3:</b> Phân phối <code>Amount</code> lệch phải cực mạnh ở cả hai lớp (cực đại hợp lệ đạt <b>25.691,16 EUR</b>, gian lận tối đa '
        '<b>2.125,87 EUR</b>; có <b>11,05%</b> giao dịch tập Train vượt ngưỡng ngoại lai IQR 184,16 EUR). Đáng chú ý về nghiệp vụ, trung vị số tiền gian lận chỉ là '
        '<b>9,82 EUR</b> — nhỏ hơn một nửa so với mức <b>22,00 EUR</b> của giao dịch hợp lệ, trong khi trung bình gian lận cao hơn (<b>123,87 EUR</b> vs 88,41 EUR). '
        'Nguyên nhân là kẻ gian thường bắn thử hàng loạt giao dịch siêu nhỏ (<i>card testing</i>) để kiểm tra thẻ sống trước khi thực hiện giao dịch giá trị cao. Do đó, '
        'không thể cắt ngoại lai theo kiểu loại bỏ mẫu mà cần nén phân phối bằng <code>log(1 + Amount)</code> và chuẩn hóa z-score.',
        indent=0.75
    )

    add_figure(
        doc, os.path.join(fig_dir, 'fig3_time_of_day.png'),
        '<b>Hình 1.3:</b> Mật độ giao dịch theo giờ trong ngày (giả định Time = 0 ứng với nửa đêm 00:00).',
        width_cm=13.4
    )
    add_p(
        doc,
        '<b>Nhận xét Hình 1.3:</b> Đường mật độ giao dịch hợp lệ sụt giảm sâu từ <b>0h đến 6h</b> (chạm đáy ~0,012 tại khung 3–5h sáng) rồi tăng mạnh vào ban ngày (đỉnh ~0,058 giai đoạn 9–21h), '
        'cung cấp bằng chứng thực nghiệm xác nhận giả định <code>Time = 0</code> trùng với nửa đêm giờ châu Âu. Ngược lại, có tới <b>24,3% giao dịch gian lận</b> tập trung '
        'trong khung giờ thấp điểm 0–6h khi chủ thẻ ngủ và phản ứng chậm trước tin nhắn biến động số dư.',
        indent=0.75
    )

    add_figure(
        doc, os.path.join(fig_dir, 'fig4_fisher_scores.png'),
        '<b>Hình 1.4:</b> Top-15 đặc trưng phân biệt hai lớp mạnh nhất theo tiêu chí Fisher Score trên tập Train.',
        width_cm=13.2
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig5_correlation_heatmap.png'),
        '<b>Hình 1.5:</b> Ma trận tương quan Pearson đầy đủ 30 biến gốc (Time, V1–V28, Amount) trên tập Train.',
        width_cm=13.0
    )
    add_p(
        doc,
        '<b>Nhận xét Hình 1.4 & Hình 1.5 (kèm vấn đề dữ liệu phát hiện):</b> Trên <b>Hình 1.4</b>, ba thành phần đơn lẻ phân tách lớp mạnh nhất trên tập Train là '
        '<code>V17</code> (Fisher = <b>93,34</b>), <code>V14</code> (<b>62,16</b>) và <code>V12</code> (<b>40,83</b>). Trên <b>Hình 1.5</b>, 28 biến <code>V1–V28</code> '
        'gần như trực giao nhau hoàn toàn với trị tuyệt đối tương quan trung bình ngoài đường chéo chỉ <b>0,0293</b>, riêng <code>Amount</code> tương quan tuyến tính đáng kể '
        'với <code>V2</code> (r = <b>−0,5474</b>) và <code>V20</code> (+0,4341). <i>Bốn vấn đề dữ liệu cốt lõi phát hiện từ EDA & cách xử lý:</i> (1) mất cân bằng 0,1667% → dùng BCE trọng số và AP; '
        '(2) lệch phải <code>Amount</code> → biến đổi <code>log1p</code> + z-score; (3) tồn tại 1.081 dòng trùng lặp → loại trùng trước khi chia tập; (4) biến <code>V1–V28</code> do Worldline '
        'chiếu PCA toàn cục trên cả 48h trước khi công bố → ghi nhận như rò rỉ tiềm ẩn trong phần Hạn chế nghiên cứu.',
        indent=0.75
    )

    add_h2(doc, '1.4. Tiền xử lý, loại trùng lặp và chia dữ liệu theo thời gian (B1.4)')
    add_p(
        doc,
        'Quy trình tiền xử lý được thiết kế chặt chẽ chống mọi rò rỉ dữ liệu: đầu tiên, sắp xếp ổn định theo <code>Time</code> tăng dần rồi kiểm tra trùng lặp chính xác '
        'trên cả 31 cột, phát hiện <b>1.081 bản ghi trùng</b> (gồm <b>19 ca gian lận</b> và <b>1.062 ca hợp lệ</b>); kiểm tra đối chiếu không có nhóm trùng đặc trưng nào mang nhãn '
        'mâu thuẫn. Giữ lại bản xuất hiện đầu tiên còn <b>283.726 giao dịch duy nhất</b> (473 gian lận = <b>0,1667%</b>), bảo đảm không có hai bản sao giống hệt nằm ở hai tập khác nhau. '
        'Tiếp theo, cắt cứng theo trục thời gian không xáo trộn tỉ lệ <b>60% / 20% / 20%</b> với <code>SEED = 2037</code> (Bảng 1.4). Mọi tham số thống kê chuẩn hóa (mean, std), hiệp phương sai hợp lệ, '
        'PCA/LDA và chọn đặc trưng chỉ khớp trên tập <b>Train</b>; tập <b>Test</b> được khóa kín và chỉ mở <b>một lần duy nhất</b> ở Chương 6.',
        indent=0.75
    )

    df_sp = pd.read_csv(os.path.join(tab_dir, 'split_summary.csv'))
    sp_rows = [
        [str(r['Tap'] if 'Tap' in r else r.iloc[0]), f"{int(r['n']):,}".replace(',', '.'),
         f"{int(r['n_fraud'])}", fmt_vn(r['tỉ_lệ_%'], 4) + '%',
         f"{int(r['Time_min']):,}".replace(',', '.'), f"{int(r['Time_max']):,}".replace(',', '.')]
        for _, r in df_sp.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Tập dữ liệu', 'Tổng giao dịch (n)', 'Số ca gian lận', 'Tỉ lệ gian lận', 'Time tối thiểu (s)', 'Time tối đa (s)'],
        rows=sp_rows,
        caption='<b>Bảng 1.4:</b> Kết quả phân chia tập dữ liệu theo trục thời gian không xáo trộn (60/20/20)',
        col_widths_cm=[2.6, 3.0, 2.5, 2.5, 2.7, 2.7]
    )
    add_p(
        doc,
        '<b>Nhận xét Bảng 1.4:</b> Khoảng thời gian ba tập rời rạc nối tiếp nhau chặt chẽ (Train [0; 120.392s], Val [120.393; 145.233s], Test [145.234; 172.792s]). '
        'Tỉ lệ gian lận biến thiên tự nhiên giữa ba lát cắt thời gian (0,2009% → 0,1004% → 0,1304%), tạo điều kiện kiểm tra thực chất khả năng tổng quát hóa theo thời gian và trôi phân phối.',
        indent=0.75
    )

    # =========================================================================
    # CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ SUY DẪN THUẬT TOÁN (KHỐI B2)
    # =========================================================================
    add_chapter_heading(doc, 'CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ SUY DẪN THUẬT TOÁN', page_break=True)

    add_h2(doc, '2.1. Hồi quy Logistic có trọng số lớp và Chính quy hóa L2 [1, tr. 88–99; 2, tr. 158–173]')
    add_p(
        doc,
        'Kế thừa khung phân lớp tuyến tính thống kê trong Fukunaga <b>[2, tr. 158–173]</b> và Đinh Mạnh Tường <b>[1, tr. 88–99]</b>, đồng thời tuân thủ quy ước '
        'véc-tơ mở rộng đặt bias ở vị trí cuối của Đề bài (B4.1/B7), mô hình Hồi quy Logistic biểu diễn xác suất hậu nghiệm P(y = 1 | x) như sau:',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<msub><mover accent="true"><mi>x</mi><mo>~</mo></mover><mi>i</mi></msub>'
        '<mo>=</mo><msup><mrow><mo>(</mo><msubsup><mi>x</mi><mi>i</mi><mo>⊤</mo></msubsup><mo>,</mo><mn>1</mn><mo>)</mo></mrow><mo>⊤</mo></msup>'
        '<mo>∈</mo><msup><mi>ℝ</mi><mrow><mi>d</mi><mo>+</mo><mn>1</mn></mrow></msup><mo>,</mo>'
        '<mspace width="1.2em"/>'
        '<mover accent="true"><mi>w</mi><mo>~</mo></mover>'
        '<mo>=</mo><msup><mrow><mo>(</mo><msup><mi>w</mi><mo>⊤</mo></msup><mo>,</mo><mi>b</mi><mo>)</mo></mrow><mo>⊤</mo></msup><mo>,</mo>'
        '<mspace width="1.2em"/>'
        '<msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub>'
        '<mo>=</mo><mi>σ</mi><mo>(</mo><msup><mover accent="true"><mi>w</mi><mo>~</mo></mover><mo>⊤</mo></msup>'
        '<msub><mover accent="true"><mi>x</mi><mo>~</mo></mover><mi>i</mi></msub><mo>)</mo>'
        '<mo>=</mo><mfrac><mn>1</mn><mrow><mn>1</mn><mo>+</mo><msup><mi>e</mi><mrow><mo>-</mo><msup><mover accent="true"><mi>w</mi><mo>~</mo></mover><mo>⊤</mo></msup><msub><mover accent="true"><mi>x</mi><mo>~</mo></mover><mi>i</mi></msub></mrow></msup></mrow></mfrac>',
        eq_num='2.1',
        annotation='<b>Trong đó:</b> x<sub>i</sub> ∈ ℝ<sup>d</sup> là véc-tơ đặc trưng mẫu thứ i; '
                   'w ∈ ℝ<sup>d</sup> là véc-tơ trọng số; b ∈ ℝ là hệ số chệch (bias); '
                   'σ(·) là hàm Logistic biến đổi logit z<sub>i</sub> = w̃<sup>T</sup>x̃<sub>i</sub> sang xác suất dự báo ŷ<sub>i</sub> ∈ (0, 1).'
    )

    add_p(
        doc,
        'Để chống lại sự áp đảo của lớp hợp lệ (99,83%), hàm mục tiêu Cross-Entropy nhị phân (BCE) gắn trọng số cân bằng c<sub>y<sub>i</sub></sub> '
        'kết hợp thành phần điều chuẩn Tikhonov L<sub>2</sub> trên trọng số w (không phạt b để không bóp méo ngưỡng cơ bản [1, 3]):',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<mi>J</mi><mo>(</mo><mover accent="true"><mi>w</mi><mo>~</mo></mover><mo>)</mo><mo>=</mo>'
        '<mo>-</mo><mfrac><mn>1</mn><mi>n</mi></mfrac>'
        '<munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover>'
        '<msub><mi>c</mi><msub><mi>y</mi><mi>i</mi></msub></msub>'
        '<mo>[</mo><msub><mi>y</mi><mi>i</mi></msub><mi mathvariant="normal">ln</mi><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub>'
        '<mo>+</mo><mo>(</mo><mn>1</mn><mo>-</mo><msub><mi>y</mi><mi>i</mi></msub><mo>)</mo>'
        '<mi mathvariant="normal">ln</mi><mo>(</mo><mn>1</mn><mo>-</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>)</mo><mo>]</mo>'
        '<mo>+</mo><mfrac><msub><mi>λ</mi><mn>2</mn></msub><mn>2</mn></mfrac><msubsup><mrow><mo>‖</mo><mi>w</mi><mo>‖</mo></mrow><mn>2</mn><mn>2</mn></msubsup>',
        eq_num='2.2',
        annotation='<b>Trong đó:</b> n là số mẫu huấn luyện; y<sub>i</sub> ∈ {0, 1}; '
                   'trọng số lớp cân bằng c<sub>c</sub> = n / (2n<sub>c</sub>) (thỏa ∑ c<sub>y<sub>i</sub></sub> = n, ánh xạ chính xác C = 1/(n·λ<sub>2</sub>) khi đối chứng sklearn); '
                   'λ<sub>2</sub> ≥ 0 là hệ số chính quy hóa L<sub>2</sub> (mặc định λ<sub>2</sub> = 10<sup>−4</sup>).'
    )

    add_omml_equation(
        doc,
        '<msub><mo>∇</mo><mover accent="true"><mi>w</mi><mo>~</mo></mover></msub><mi>J</mi><mo>(</mo><mover accent="true"><mi>w</mi><mo>~</mo></mover><mo>)</mo><mo>=</mo>'
        '<mfrac><mn>1</mn><mi>n</mi></mfrac><msup><mover accent="true"><mi>X</mi><mo>~</mo></mover><mo>⊤</mo></msup>'
        '<mo>(</mo><mi>c</mi><mo>⊙</mo><mo>(</mo><mover accent="true"><mi>y</mi><mo>^</mo></mover><mo>-</mo><mi>y</mi><mo>)</mo><mo>)</mo>'
        '<mo>+</mo><msub><mi>λ</mi><mn>2</mn></msub><mrow><mo>[</mo><mtable><mtr><mtd><mi>w</mi></mtd></mtr><mtr><mtd><mn>0</mn></mtd></mtr></mtable><mo>]</mo></mrow>',
        eq_num='2.3',
        annotation='<b>Trong đó:</b> X̃ ∈ ℝ<sup>n×(d+1)</sup> là ma trận thiết kế mở rộng; '
                   'c = (c<sub>y<sub>1</sub></sub>, ..., c<sub>y<sub>n</sub></sub>)<sup>T</sup>; ⊙ là tích từng phần tử (Hadamard); '
                   'suy dẫn chi tiết từng bước từ hàm mục tiêu (2.2) ra (2.3) được chứng minh ở Mục 2.7 (Khối B2.2).'
    )

    add_h2(doc, '2.2. Các biến thể Gradient Descent và Độ cong hàm mất mát [2, tr. 158–173; 3, ch. 9]')
    add_p(
        doc,
        'Tùy kích thước lô dữ liệu B dùng ước lượng gradient mà thuật toán chia thành Batch GD (B = n), SGD (B = 1) và Mini-batch GD '
        '(B = 2048 phân tầng bảo đảm mỗi lô đều có ca gian lận). Theo lý thuyết tối ưu không ràng buộc trong Boyd & Vandenberghe <b>[3, ch. 9]</b> '
        'và phương pháp động lượng <b>[5, ch. 8]</b>, quán tính vận tốc (Momentum Polyak), nhìn trước (Nesterov NAG) và thích nghi từng tọa độ (Adam) '
        'giúp vượt qua các thung lũng hẹp có độ cong dị hướng cao:',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<msub><mi>v</mi><mi>t</mi></msub><mo>=</mo><mi>γ</mi><msub><mi>v</mi><mrow><mi>t</mi><mo>-</mo><mn>1</mn></mrow></msub>'
        '<mo>+</mo><mi>η</mi><mo>∇</mo><mi>J</mi><mo>(</mo><msub><mover accent="true"><mi>w</mi><mo>~</mo></mover><mrow><mi>t</mi><mo>-</mo><mn>1</mn></mrow></msub><mo>)</mo><mo>,</mo>'
        '<mspace width="1.2em"/>'
        '<msub><mover accent="true"><mi>w</mi><mo>~</mo></mover><mi>t</mi></msub><mo>=</mo><msub><mover accent="true"><mi>w</mi><mo>~</mo></mover><mrow><mi>t</mi><mo>-</mo><mn>1</mn></mrow></msub><mo>-</mo><msub><mi>v</mi><mi>t</mi></msub>',
        eq_num='2.4',
        annotation='<b>Trong đó (Momentum Polyak):</b> v<sub>t</sub> là véc-tơ vận tốc (v<sub>0</sub> = 0); γ ∈ [0, 1) là hệ số quán tính (γ = 0,9); η > 0 là tốc độ học.'
    )
    add_omml_equation(
        doc,
        '<msub><mi>v</mi><mi>t</mi></msub><mo>=</mo><mi>γ</mi><msub><mi>v</mi><mrow><mi>t</mi><mo>-</mo><mn>1</mn></mrow></msub>'
        '<mo>+</mo><mi>η</mi><mo>∇</mo><mi>J</mi><mo>(</mo><msub><mover accent="true"><mi>w</mi><mo>~</mo></mover><mrow><mi>t</mi><mo>-</mo><mn>1</mn></mrow></msub><mo>-</mo><mi>γ</mi><msub><mi>v</mi><mrow><mi>t</mi><mo>-</mo><mn>1</mn></mrow></msub><mo>)</mo><mo>,</mo>'
        '<mspace width="1.2em"/>'
        '<msub><mover accent="true"><mi>w</mi><mo>~</mo></mover><mi>t</mi></msub><mo>=</mo><msub><mover accent="true"><mi>w</mi><mo>~</mo></mover><mrow><mi>t</mi><mo>-</mo><mn>1</mn></mrow></msub><mo>-</mo><msub><mi>v</mi><mi>t</mi></msub>',
        eq_num='2.5',
        annotation='<b>Trong đó (Nesterov NAG):</b> điểm đánh giá nhìn trước w̃<sub>t−1</sub> − γv<sub>t−1</sub> giúp hãm đà sớm khi gần cực tiểu, giảm dao động vọt lố.'
    )
    add_omml_equation(
        doc,
        '<mtable><mtr><mtd>'
        '<msub><mi>m</mi><mi>t</mi></msub><mo>=</mo><msub><mi>β</mi><mn>1</mn></msub><msub><mi>m</mi><mrow><mi>t</mi><mo>-</mo><mn>1</mn></mrow></msub><mo>+</mo><mo>(</mo><mn>1</mn><mo>-</mo><msub><mi>β</mi><mn>1</mn></msub><mo>)</mo><msub><mi>g</mi><mi>t</mi></msub><mo>,</mo>'
        '<mspace width="1.2em"/>'
        '<msub><mi>v</mi><mi>t</mi></msub><mo>=</mo><msub><mi>β</mi><mn>2</mn></msub><msub><mi>v</mi><mrow><mi>t</mi><mo>-</mo><mn>1</mn></mrow></msub><mo>+</mo><mo>(</mo><mn>1</mn><mo>-</mo><msub><mi>β</mi><mn>2</mn></msub><mo>)</mo><msubsup><mi>g</mi><mi>t</mi><mrow><mo>⊙</mo><mn>2</mn></mrow></msubsup>'
        '</mtd></mtr><mtr><mtd>'
        '<msub><mover accent="true"><mi>w</mi><mo>~</mo></mover><mi>t</mi></msub><mo>=</mo><msub><mover accent="true"><mi>w</mi><mo>~</mo></mover><mrow><mi>t</mi><mo>-</mo><mn>1</mn></mrow></msub>'
        '<mo>-</mo><mi>η</mi><mfrac><mrow><msub><mi>m</mi><mi>t</mi></msub><mo>/</mo><mo>(</mo><mn>1</mn><mo>-</mo><msubsup><mi>β</mi><mn>1</mn><mi>t</mi></msubsup><mo>)</mo></mrow>'
        '<mrow><msqrt><mrow><msub><mi>v</mi><mi>t</mi></msub><mo>/</mo><mo>(</mo><mn>1</mn><mo>-</mo><msubsup><mi>β</mi><mn>2</mn><mi>t</mi></msubsup><mo>)</mo></mrow></msqrt><mo>+</mo><mi>ε</mi></mrow></mfrac>'
        '</mtd></mtr></mtable>',
        eq_num='2.6',
        annotation='<b>Trong đó (Adam):</b> g<sub>t</sub> = ∇J(w̃<sub>t−1</sub>); m<sub>t</sub>, v<sub>t</sub> là ước lượng mô-men bậc 1, bậc 2 hiệu chỉnh khởi tạo 0; '
                   'β<sub>1</sub> = 0,9, β<sub>2</sub> = 0,999, ε = 10<sup>−8</sup> giúp điều chỉnh bước nhảy riêng theo độ nhạy từng đặc trưng.'
    )

    add_p(
        doc,
        'Theo phân tích hội tụ tuyến tính của Gradient Descent trên hàm lồi trơn trong <b>[3, ch. 9, §9.3]</b>, số điều kiện κ<sub>H</sub> của ma trận '
        'Hessian chi phối tốc độ co lỗi (hệ số co 1 − 1/κ<sub>H</sub>) và đặt cận ổn định cứng lên bước nhảy η:',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<mi>η</mi><mo>&lt;</mo><mfrac><mn>2</mn><mrow><msub><mi>λ</mi><mo>max</mo></msub><mo>(</mo><mi>H</mi><mo>)</mo></mrow></mfrac><mo>,</mo>'
        '<mspace width="1.2em"/>'
        '<msub><mi>κ</mi><mi>H</mi></msub><mo>=</mo><mfrac><mrow><msub><mi>λ</mi><mo>max</mo></msub><mo>(</mo><mi>H</mi><mo>)</mo></mrow><mrow><msub><mi>λ</mi><mo>min</mo></msub><mo>(</mo><mi>H</mi><mo>)</mo></mrow></mfrac><mo>,</mo>'
        '<mspace width="1.2em"/>'
        '<mi>H</mi><mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac><msup><mover accent="true"><mi>X</mi><mo>~</mo></mover><mo>⊤</mo></msup><mi>D</mi><mover accent="true"><mi>X</mi><mo>~</mo></mover><mo>+</mo><msub><mi>λ</mi><mn>2</mn></msub><mover accent="true"><mi>I</mi><mo>~</mo></mover>',
        eq_num='2.7',
        annotation='<b>Trong đó:</b> D = diag(c<sub>y<sub>i</sub></sub> ŷ<sub>i</sub>(1 − ŷ<sub>i</sub>)) và Ĩ = diag(1, ..., 1, 0). '
                   'Chuẩn hóa z-score đồng nhất phương sai các cột của X̃, thu hẹp κ<sub>H</sub> hàng trăm lần để GD hội tụ ổn định.'
    )

    add_h2(doc, '2.3. Thuật toán Perceptron (PLA), Pocket và Khả tách tuyến tính [2, tr. 175–183; 3, §8.6.1]')
    add_p(
        doc,
        'Dựa trên lý thuyết phân tách tuyến tính trong Fukunaga <b>[2, tr. 175–183]</b> và Đinh Mạnh Tường <b>[1]</b>, thuật toán PLA dùng nhãn y<sub>i</sub> ∈ {−1, +1} '
        'và cực tiểu hóa hàm mất mát Perceptron J<sub>P</sub>(w̃) = ∑<sub>i ∈ M</sub> (−y<sub>i</sub> w̃<sup>T</sup>x̃<sub>i</sub>) trên tập mẫu phân sai M = {i : y<sub>i</sub>(w̃<sup>T</sup>x̃<sub>i</sub>) ≤ 0}:',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<mover accent="true"><mi>w</mi><mo>~</mo></mover><mo>←</mo><mover accent="true"><mi>w</mi><mo>~</mo></mover>'
        '<mo>+</mo><mi>η</mi><msub><mi>y</mi><mi>i</mi></msub><msub><mover accent="true"><mi>x</mi><mo>~</mo></mover><mi>i</mi></msub>'
        '<mtext>\u00a0\u00a0nếu\u00a0</mtext><msub><mi>y</mi><mi>i</mi></msub><mo>(</mo><msup><mover accent="true"><mi>w</mi><mo>~</mo></mover><mo>⊤</mo></msup><msub><mover accent="true"><mi>x</mi><mo>~</mo></mover><mi>i</mi></msub><mo>)</mo><mo>≤</mo><mn>0</mn><mo>;</mo>'
        '<mspace width="1.2em"/>'
        '<mi>T</mi><mo>≤</mo><mfrac><mrow><msup><mi>R</mi><mn>2</mn></msup><msubsup><mrow><mo>‖</mo><msup><mover accent="true"><mi>w</mi><mo>~</mo></mover><mo>*</mo></msup><mo>‖</mo></mrow><mn>2</mn><mn>2</mn></msubsup></mrow><msup><mi>γ</mi><mn>2</mn></msup></mfrac>',
        eq_num='2.8',
        annotation='<b>Trong đó (PLA & Định lý Novikoff):</b> R = max<sub>i</sub>‖x̃<sub>i</sub>‖<sub>2</sub>; γ > 0 là lề hình học khi khả tách tuyến tính. '
                   'Khi khởi tạo w̃<sub>0</sub> = 0, mọi cập nhật tỉ lệ thuận η nên w̃<sup>(t)</sup>(η) = η · w̃<sup>(t)</sup>(1), dẫn đến tính bất biến hướng hoàn toàn theo η.'
    )
    add_p(
        doc,
        'Để kiểm chứng chặt chẽ liệu tồn tại siêu phẳng tách chuẩn w̃ thỏa mãn y<sub>i</sub>(w̃<sup>T</sup>x̃<sub>i</sub>) ≥ 1 ∀i hay không, ta giải bài toán khả thi quy hoạch tuyến tính '
        'theo Boyd & Vandenberghe <b>[3, §8.6.1]</b>. Khi dữ liệu phi khả tách (nhiều ca gian lận lẫn trong đám mây hợp lệ), thuật toán <b>Pocket</b> bổ sung cơ chế giữ lại '
        'siêu phẳng có tổng số lỗi trên toàn tập huấn luyện nhỏ nhất:',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<msub><mover accent="true"><mi>w</mi><mo>~</mo></mover><mtext>best</mtext></msub>'
        '<mo>←</mo><msup><mover accent="true"><mi>w</mi><mo>~</mo></mover><mrow><mo>(</mo><mi>t</mi><mo>)</mo></mrow></msup>'
        '<mtext>\u00a0\u00a0nếu\u00a0</mtext><msub><mi>E</mi><mtext>in</mtext></msub><mo>(</mo><msup><mover accent="true"><mi>w</mi><mo>~</mo></mover><mrow><mo>(</mo><mi>t</mi><mo>)</mo></mrow></msup><mo>)</mo>'
        '<mo>&lt;</mo><msub><mi>E</mi><mtext>in</mtext></msub><mo>(</mo><msub><mover accent="true"><mi>w</mi><mo>~</mo></mover><mtext>best</mtext></msub><mo>)</mo><mo>,</mo>'
        '<mspace width="1.0em"/>'
        '<msub><mi>E</mi><mtext>in</mtext></msub><mo>(</mo><mover accent="true"><mi>w</mi><mo>~</mo></mover><mo>)</mo>'
        '<mo>=</mo><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover>'
        '<mi>𝕀</mi><mo>[</mo><msub><mi>y</mi><mi>i</mi></msub><mo>(</mo><msup><mover accent="true"><mi>w</mi><mo>~</mo></mover><mo>⊤</mo></msup><msub><mover accent="true"><mi>x</mi><mo>~</mo></mover><mi>i</mi></msub><mo>)</mo><mo>≤</mo><mn>0</mn><mo>]</mo>',
        eq_num='2.9',
        annotation='<b>Trong đó:</b> E<sub>in</sub>(w̃) là số mẫu phân loại sai trên tập huấn luyện; 𝕀[·] là hàm chỉ thị.'
    )

    add_h2(doc, '2.4. Mạng neural nhiều lớp (MLP), Lan truyền ngược và Kiểm tra gradient [1, tr. 115–146; 2, tr. 214–232]')
    add_p(
        doc,
        'Theo Đinh Mạnh Tường <b>[1, tr. 115–146]</b> và Fukunaga <b>[2, tr. 214–232]</b> (cùng đối chiếu lý thuyết khởi tạo và chính quy hóa trong Goodfellow và cs. <b>[5, ch. 6–7]</b>), '
        'mạng MLP gồm L tầng chuyển tiếp ánh xạ từ lô đầu vào A<sup>(0)</sup> = X ∈ ℝ<sup>B×d</sup> qua các tầng ẩn có hàm kích hoạt phi tuyến f<sub>l</sub> (ReLU, Tanh, Sigmoid) tới đầu ra Sigmoid:',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<mtable><mtr><mtd>'
        '<msup><mi>Z</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup><mo>=</mo><msup><mi>A</mi><mrow><mo>(</mo><mi>l</mi><mo>-</mo><mn>1</mn><mo>)</mo></mrow></msup><msup><mi>W</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup><mo>+</mo><mn>1</mn><msup><mi>b</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup><mo>,</mo>'
        '<mspace width="1.2em"/>'
        '<msup><mi>A</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup><mo>=</mo><msub><mi>f</mi><mi>l</mi></msub><mo>(</mo><msup><mi>Z</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup><mo>)</mo>'
        '</mtd></mtr><mtr><mtd>'
        '<msub><mi>σ</mi><mtext>He</mtext></msub><mo>=</mo><msqrt><mfrac><mn>2</mn><msub><mi>n</mi><mtext>in</mtext></msub></mfrac></msqrt><mo>,</mo>'
        '<mspace width="1.5em"/>'
        '<msub><mi>σ</mi><mtext>Xavier</mtext></msub><mo>=</mo><msqrt><mfrac><mn>2</mn><mrow><msub><mi>n</mi><mtext>in</mtext></msub><mo>+</mo><msub><mi>n</mi><mtext>out</mtext></msub></mrow></mfrac></msqrt>'
        '</mtd></mtr></mtable>',
        eq_num='2.10',
        annotation='<b>Trong đó:</b> W<sup>(l)</sup> ∈ ℝ<sup>n<sub>l−1</sub>×n<sub>l</sub></sup>, b<sup>(l)</sup> ∈ ℝ<sup>1×n<sub>l</sub></sup>; '
                   'khởi tạo He phá vỡ đối xứng và bảo toàn phương sai cho ReLU, còn Xavier (Glorot) giữ cân bằng tín hiệu cho Tanh/Sigmoid.'
    )
    add_p(
        doc,
        'Thuật toán lan truyền ngược (Backpropagation) truyền tín hiệu lỗi δ<sup>(l)</sup> = ∂J<sub>BCE</sub> / ∂Z<sup>(l)</sup> từ tầng ra L về tầng 1 theo bốn phương trình chuẩn (BP1–BP4):',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<mtable><mtr><mtd>'
        '<msup><mi>δ</mi><mrow><mo>(</mo><mi>L</mi><mo>)</mo></mrow></msup><mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac><mi>c</mi><mo>⊙</mo><mo>(</mo><msup><mi>A</mi><mrow><mo>(</mo><mi>L</mi><mo>)</mo></mrow></msup><mo>-</mo><mi>Y</mi><mo>)</mo><mo>;</mo>'
        '<mspace width="1.2em"/>'
        '<msup><mi>δ</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup><mo>=</mo><mo>(</mo><msup><mi>δ</mi><mrow><mo>(</mo><mi>l</mi><mo>+</mo><mn>1</mn><mo>)</mo></mrow></msup><msup><msup><mi>W</mi><mrow><mo>(</mo><mi>l</mi><mo>+</mo><mn>1</mn><mo>)</mo></mrow></msup><mo>⊤</mo></msup><mo>)</mo><mo>⊙</mo><msub><msup><mi>f</mi><mo>′</mo></msup><mi>l</mi></msub><mo>(</mo><msup><mi>Z</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup><mo>)</mo>'
        '</mtd></mtr><mtr><mtd>'
        '<msub><mo>∇</mo><msup><mi>W</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup></msub><mi>J</mi><mo>=</mo><msup><msup><mi>A</mi><mrow><mo>(</mo><mi>l</mi><mo>-</mo><mn>1</mn><mo>)</mo></mrow></msup><mo>⊤</mo></msup><msup><mi>δ</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup><mo>+</mo><msub><mi>λ</mi><mn>2</mn></msub><msup><mi>W</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup><mo>;</mo>'
        '<mspace width="1.2em"/>'
        '<msub><mo>∇</mo><msup><mi>b</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msup></msub><mi>J</mi><mo>=</mo><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msubsup><mi>δ</mi><mi>i</mi><mrow><mo>(</mo><mi>l</mi><mo>)</mo></mrow></msubsup>'
        '</mtd></mtr></mtable>',
        eq_num='2.11',
        annotation='<b>Trong đó (BP1–BP4):</b> do 0 ≤ σ\'<sub>sigmoid</sub>(z) ≤ 0,25 nên qua 5 tầng ẩn Sigmoid, '
                   'chuẩn gradient bị nhân dồn (0,25)<sup>5</sup> dẫn tới hiện tượng biến mất gradient (vanishing gradient); ngược lại ReLU có đạo hàm bằng 1 trên miền z > 0.'
    )
    add_omml_equation(
        doc,
        '<msub><mi>g</mi><mtext>num</mtext></msub><mo>(</mo><mi>θ</mi><mo>)</mo><mo>=</mo><mfrac><mrow><mi>J</mi><mo>(</mo><mi>θ</mi><mo>+</mo><mi>ε</mi><mo>)</mo><mo>-</mo><mi>J</mi><mo>(</mo><mi>θ</mi><mo>-</mo><mi>ε</mi><mo>)</mo></mrow><mrow><mn>2</mn><mi>ε</mi></mrow></mfrac><mo>,</mo>'
        '<mspace width="1.0em"/>'
        '<msub><mi>r</mi><mtext>err</mtext></msub><mo>=</mo><mfrac><msub><mrow><mo>‖</mo><msub><mi>g</mi><mtext>ana</mtext></msub><mo>-</mo><msub><mi>g</mi><mtext>num</mtext></msub><mo>‖</mo></mrow><mn>2</mn></msub><mrow><mtext>max</mtext><mo>(</mo><msub><mrow><mo>‖</mo><msub><mi>g</mi><mtext>ana</mtext></msub><mo>‖</mo></mrow><mn>2</mn></msub><mo>+</mo><msub><mrow><mo>‖</mo><msub><mi>g</mi><mtext>num</mtext></msub><mo>‖</mo></mrow><mn>2</mn></msub><mo>,</mo><msup><mn>10</mn><mrow><mo>-</mo><mn>12</mn></mrow></msup><mo>)</mo></mrow></mfrac>',
        eq_num='2.12',
        annotation='<b>Trong đó (Kiểm tra sai phân trung tâm):</b> ε = 10<sup>−5</sup> tính trên <code>float64</code>; tiêu chuẩn chấp nhận của Đề bài yêu cầu r<sub>err</sub> ≤ 10<sup>−6</sup>.'
    )

    add_h2(doc, '2.5. Giảm chiều PCA, Phát hiện bất thường, LDA và Chọn lọc đặc trưng [1, tr. 88–99, 521–567]')
    add_p(
        doc,
        'Theo lý thuyết trích chọn và giảm chiều đặc trưng trong Đinh Mạnh Tường <b>[1, tr. 88–99, 521–567]</b>, phân tích thành phần chính (PCA) giải bài toán cực đại hóa phương sai chiếu '
        '(thương Rayleigh <b>v</b><sup>T</sup><b>Cv</b> / <b>v</b><sup>T</sup><b>v</b>) qua chéo hóa ma trận hiệp phương sai mẫu <b>C</b>. Khi huấn luyện PCA duy nhất trên các giao dịch <i>hợp lệ</i> '
        'cho Yêu cầu R4, mỗi giao dịch kiểm tra được lượng giá độ bất thường bằng sai số tái tạo trong không gian phần dư (SPE / Q) và khoảng cách chuẩn hóa trong không gian chính (Hotelling T<sup>2</sup>):',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<mi>C</mi><mo>=</mo><mfrac><mn>1</mn><mrow><mi>n</mi><mo>-</mo><mn>1</mn></mrow></mfrac><msubsup><mi>X</mi><mi>c</mi><mo>⊤</mo></msubsup><msub><mi>X</mi><mi>c</mi></msub><mo>=</mo><mi>V</mi><mi>Λ</mi><msup><mi>V</mi><mo>⊤</mo></msup><mo>,</mo>'
        '<mspace width="1.0em"/>'
        '<mtext>SPE</mtext><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><msubsup><mrow><mo>‖</mo><msub><mi>x</mi><mi>c</mi></msub><mo>-</mo><msub><mi>z</mi><mi>k</mi></msub><msubsup><mi>V</mi><mi>k</mi><mo>⊤</mo></msubsup><mo>‖</mo></mrow><mn>2</mn><mn>2</mn></msubsup><mo>,</mo>'
        '<mspace width="1.0em"/>'
        '<msup><mi>T</mi><mn>2</mn></msup><mo>(</mo><mi>x</mi><mo>)</mo><mo>=</mo><munderover><mo>∑</mo><mrow><mi>j</mi><mo>=</mo><mn>1</mn></mrow><mi>k</mi></munderover><mfrac><msubsup><mi>z</mi><mi>j</mi><mn>2</mn></msubsup><msub><mi>λ</mi><mi>j</mi></msub></mfrac>',
        eq_num='2.13',
        annotation='<b>Trong đó:</b> X<sub>c</sub> = X − <b>1</b>μ<sup>T</sup>; z<sub>k</sub> = x<sub>c</sub> V<sub>k</sub> ∈ ℝ<sup>k</sup>; '
                   'SPE đo lệch cấu trúc tương quan ẩn (nằm vuông góc đa tạp hợp lệ), còn T<sup>2</sup> đo độ lớn độ lệch dọc theo k trục chính.'
    )
    add_p(
        doc,
        'Song song với PCA (không giám sát), Phân biệt tuyến tính Fisher (LDA) có giám sát tìm hướng chiếu w<sub>LDA</sub> cực đại tỉ số tán xạ giữa hai lớp trên tán xạ nội lớp S<sub>W</sub>; '
        'còn việc chọn lọc đặc trưng kết hợp họ Lọc (Fisher Score F<sub>j</sub>) và họ Nhúng (Logistic phạt L<sub>1</sub> giải bằng ISTA) <b>[1, 2]</b>:',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<msub><mi>w</mi><mtext>LDA</mtext></msub><mo>=</mo><msubsup><mi>S</mi><mi>W</mi><mrow><mo>-</mo><mn>1</mn></mrow></msubsup><mo>(</mo><msub><mi>m</mi><mo>+</mo></msub><mo>-</mo><msub><mi>m</mi><mo>-</mo></msub><mo>)</mo><mo>,</mo>'
        '<mspace width="1.0em"/>'
        '<msub><mi>S</mi><mi>W</mi></msub><mo>=</mo><msub><mi>S</mi><mo>+</mo></msub><mo>+</mo><msub><mi>S</mi><mo>-</mo></msub><mo>,</mo>'
        '<mspace width="1.0em"/>'
        '<msub><mi>F</mi><mi>j</mi></msub><mo>=</mo><mfrac><msup><mrow><mo>(</mo><msub><mi>μ</mi><mrow><mn>1</mn><mo>,</mo><mi>j</mi></mrow></msub><mo>-</mo><msub><mi>μ</mi><mrow><mn>0</mn><mo>,</mo><mi>j</mi></mrow></msub><mo>)</mo></mrow><mn>2</mn></msup><msubsup><mover accent="true"><mi>s</mi><mo>^</mo></mover><mrow><mi>p</mi><mo>,</mo><mi>j</mi></mrow><mn>2</mn></msubsup></mfrac>',
        eq_num='2.14',
        annotation='<b>Trong đó:</b> S<sub>±</sub> = ∑<sub>i∈I<sub>±</sub></sub>(x<sub>i</sub> − m<sub>±</sub>)(x<sub>i</sub> − m<sub>±</sub>)<sup>T</sup>; '
                   'ŝ<sub>p,j</sub><sup>2</sup> = [(n<sub>0</sub>−1)s<sub>0,j</sub><sup>2</sup> + (n<sub>1</sub>−1)s<sub>1,j</sub><sup>2</sup>]/(n<sub>0</sub>+n<sub>1</sub>−2) là phương sai gộp mẫu. '
                   '<i>Ghi chú:</i> Khác với Slide Chương 4 viết mẫu số σ<sub>0,j</sub><sup>2</sup> + σ<sub>1,j</sub><sup>2</sup>, báo cáo và mã dùng ŝ<sub>p,j</sub><sup>2</sup> đúng quy tắc ghép mẫu thực tế n<sub>0</sub> ≫ n<sub>1</sub>.'
    )

    add_h2(doc, '2.6. Chỉ số đánh giá, Hiệu chỉnh xác suất [4] và Ra quyết định chi phí')
    add_p(
        doc,
        'Khi sử dụng trọng số lớp hoặc lấy mẫu dưới (undersampling giữ lại tỉ lệ β lớp hợp lệ) để huấn luyện, xác suất đầu ra p<sub>s</sub> bị dịch tăng khỏi phân phối tiên nghiệm thực. '
        'Theo chứng minh Bayes của Dal Pozzolo và cs. <b>[4, tr. 159–166]</b>, xác suất chuẩn được khôi phục giải tích và đánh giá độ tin cậy bằng Brier Score; '
        'đồng thời bài toán quyết định R2 cân đối thiệt hại bỏ sót (FN) với phí điều tra c EUR/cảnh báo:',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<mi>p</mi><mo>=</mo><mfrac><mrow><mi>β</mi><msub><mi>p</mi><mi>s</mi></msub></mrow><mrow><mi>β</mi><msub><mi>p</mi><mi>s</mi></msub><mo>-</mo><msub><mi>p</mi><mi>s</mi></msub><mo>+</mo><mn>1</mn></mrow></mfrac><mo>,</mo>'
        '<mspace width="1.5em"/>'
        '<mtext>Brier</mtext><mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msup><mrow><mo>(</mo><msub><mi>p</mi><mi>i</mi></msub><mo>-</mo><msub><mi>y</mi><mi>i</mi></msub><mo>)</mo></mrow><mn>2</mn></msup>',
        eq_num='2.15',
        annotation='<b>Trong đó:</b> β ∈ (0, 1] là tỉ lệ giữ lại lớp hợp lệ (nhóm đặt β = 0,05); p<sub>s</sub> là xác suất trước hiệu chỉnh; p là xác suất hiệu chỉnh; '
                   'ngoài ra dùng chỉ số AP = ∑<sub>k</sub>(R<sub>k</sub> − R<sub>k−1</sub>)P<sub>k</sub>, ROC-AUC, P@k, R@k và PSI = ∑(p<sub>actual</sub> − p<sub>train</sub>)ln(p<sub>actual</sub>/p<sub>train</sub>).'
    )
    add_omml_equation(
        doc,
        '<mtable><mtr><mtd>'
        '<msub><mi>J</mi><mtext>cp</mtext></msub><mo>(</mo><mi>τ</mi><mo>)</mo><mo>=</mo>'
        '<munder><mo>∑</mo><mrow><mi>i</mi><mo>:</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>(</mo><mi>τ</mi><mo>)</mo><mo>=</mo><mn>0</mn><mo>,</mo><mspace width="0.2em"/><msub><mi>y</mi><mi>i</mi></msub><mo>=</mo><mn>1</mn></mrow></munder>'
        '<msub><mtext>Amount</mtext><mi>i</mi></msub>'
        '<mo>+</mo><mi>c</mi><munder><mo>∑</mo><mrow><mi>i</mi><mo>:</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>(</mo><mi>τ</mi><mo>)</mo><mo>=</mo><mn>1</mn></mrow></munder><mn>1</mn>'
        '</mtd></mtr><mtr><mtd>'
        '<mtext>Quy tắc Bayes cá thể hóa: cảnh báo nếu\u00a0</mtext>'
        '<msub><mi>p</mi><mrow><mtext>cal</mtext><mo>,</mo><mi>i</mi></mrow></msub><mo>·</mo><msub><mtext>Amount</mtext><mi>i</mi></msub><mo>&gt;</mo><mi>c</mi>'
        '</mtd></mtr></mtable>',
        eq_num='2.16',
        annotation='<b>Trong đó:</b> τ là ngưỡng cố định trên xác suất dự báo; c ∈ {2; 5; 10} EUR là chi phí mỗi cảnh báo; '
                   'quy tắc Bayes vế dưới tối ưu trực tiếp cho từng giao dịch dựa trên kỳ vọng thiệt hại.'
    )

    add_h2(doc, '2.7. Suy dẫn giải tích tự viết: Gradient BCE có trọng số lớp và Tính lồi (B2.2)')
    add_p(
        doc,
        'Nhóm thực hiện suy dẫn chi tiết từng bước đạo hàm bậc nhất và bậc hai của hàm mất mát (2.2) hoàn toàn khớp với hàm <code>bce_weighted_grad</code> trong '
        '<code>src/optim_linear.py</code>. Xét mất mát của mẫu thứ i tại logit z<sub>i</sub> = w̃<sup>T</sup>x̃<sub>i</sub> là '
        'ℓ<sub>i</sub>(z<sub>i</sub>) = −c<sub>y<sub>i</sub></sub>[y<sub>i</sub> ln σ(z<sub>i</sub>) + (1 − y<sub>i</sub>) ln(1 − σ(z<sub>i</sub>))]. '
        'Sử dụng đẳng thức σ\'(z<sub>i</sub>) = σ(z<sub>i</sub>)(1 − σ(z<sub>i</sub>)) = ŷ<sub>i</sub>(1 − ŷ<sub>i</sub>) và áp dụng quy tắc dây chuyền cho ∂ℓ<sub>i</sub> / ∂z<sub>i</sub>:',
        indent=0.75
    )
    add_omml_equation(
        doc,
        '<mfrac><mrow><mo>∂</mo><msub><mi>ℓ</mi><mi>i</mi></msub></mrow><mrow><mo>∂</mo><msub><mi>z</mi><mi>i</mi></msub></mrow></mfrac>'
        '<mo>=</mo><mo>-</mo><msub><mi>c</mi><msub><mi>y</mi><mi>i</mi></msub></msub>'
        '<mrow><mo>(</mo><mfrac><msub><mi>y</mi><mi>i</mi></msub><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub></mfrac>'
        '<mo>-</mo><mfrac><mrow><mn>1</mn><mo>-</mo><msub><mi>y</mi><mi>i</mi></msub></mrow><mrow><mn>1</mn><mo>-</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub></mrow></mfrac><mo>)</mo></mrow>'
        '<msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>(</mo><mn>1</mn><mo>-</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>)</mo>'
        '<mo>=</mo><mo>-</mo><msub><mi>c</mi><msub><mi>y</mi><mi>i</mi></msub></msub>'
        '<mrow><mo>(</mo><msub><mi>y</mi><mi>i</mi></msub><mo>(</mo><mn>1</mn><mo>-</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>)</mo>'
        '<mo>-</mo><mo>(</mo><mn>1</mn><mo>-</mo><msub><mi>y</mi><mi>i</mi></msub><mo>)</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>)</mo></mrow>'
        '<mo>=</mo><msub><mi>c</mi><msub><mi>y</mi><mi>i</mi></msub></msub><mo>(</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>-</mo><msub><mi>y</mi><mi>i</mi></msub><mo>)</mo>',
        eq_num='2.17',
        annotation='<b>Suy diễn tiếp tới w̃:</b> Vì ∂z<sub>i</sub>/∂w̃ = x̃<sub>i</sub>, lấy trung bình trên n mẫu thu được '
                   '(1/n) ∑ c<sub>y<sub>i</sub></sub>(ŷ<sub>i</sub> − y<sub>i</sub>)x̃<sub>i</sub> = (1/n) X̃<sup>T</sup>(c ⊙ (ŷ − y)); '
                   'cộng đạo hàm điều chuẩn λ<sub>2</sub>(w<sup>T</sup>, 0)<sup>T</sup> cho đúng công thức (2.3).'
    )
    add_omml_equation(
        doc,
        '<mi>H</mi><mo>(</mo><mover accent="true"><mi>w</mi><mo>~</mo></mover><mo>)</mo>'
        '<mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac><msup><mover accent="true"><mi>X</mi><mo>~</mo></mover><mo>⊤</mo></msup>'
        '<mi>D</mi><mover accent="true"><mi>X</mi><mo>~</mo></mover><mo>+</mo><msub><mi>λ</mi><mn>2</mn></msub><mover accent="true"><mi>I</mi><mo>~</mo></mover>'
        '<mspace width="0.8em"/><mo>⟹</mo><mspace width="0.8em"/>'
        '<msup><mi>u</mi><mo>⊤</mo></msup><mi>H</mi><mi>u</mi>'
        '<mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover>'
        '<msub><mi>c</mi><msub><mi>y</mi><mi>i</mi></msub></msub><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>(</mo><mn>1</mn><mo>-</mo><msub><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>)</mo>'
        '<msup><mrow><mo>(</mo><msup><mi>u</mi><mo>⊤</mo></msup><msub><mover accent="true"><mi>x</mi><mo>~</mo></mover><mi>i</mi></msub><mo>)</mo></mrow><mn>2</mn></msup>'
        '<mo>+</mo><msub><mi>λ</mi><mn>2</mn></msub><msubsup><mrow><mo>‖</mo><msub><mi>u</mi><mrow><mn>1</mn><mo>:</mo><mi>d</mi></mrow></msub><mo>‖</mo></mrow><mn>2</mn><mn>2</mn></msubsup><mo>&gt;</mo><mn>0</mn>',
        eq_num='2.18',
        annotation='<b>Kết luận tính lồi [3]:</b> Với c<sub>y<sub>i</sub></sub> > 0, ŷ<sub>i</sub>(1 − ŷ<sub>i</sub>) > 0 ∀z<sub>i</sub> hữu hạn và λ<sub>2</sub> > 0, '
                   'u<sup>T</sup>Hu > 0 với mọi u ≠ 0; do đó Hồi quy Logistic lồi chặt và nghiệm hội tụ không phụ thuộc điểm khởi tạo.'
    )
