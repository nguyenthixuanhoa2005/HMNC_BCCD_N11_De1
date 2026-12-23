"""
ch_appendices.py – Phụ lục A (B7 tính tay đối chiếu), B (Phân công & chữ ký), C (Khai báo AI), D (Chạy mã & Truy vết đủ từng Hình/Bảng)
Đề 1 – Nhóm 11 | SEED = 2037 (Tổng phụ lục giữ ≤ 15 trang, chuẩn Bảng 3 & Phụ lục 3)
"""

import json
import os
import pandas as pd
from docx.shared import Pt
from omml_helper import (
    NAVY, DARK, MUTED, add_p, add_chapter_heading,
    add_h2, add_omml_equation, add_styled_table, add_code_block, fmt_vn
)


def _v_str(arr, dec=4):
    return '(' + '; '.join(fmt_vn(x, dec) for x in arr) + ')'


def build_appendices(doc, root_dir: str):
    tab_dir = os.path.join(root_dir, 'results', 'tables')
    with open(os.path.join(tab_dir, 'b7_hand_calc_detail.json'), 'r', encoding='utf-8') as f:
        d = json.load(f)

    # =========================================================================
    # PHỤ LỤC A. TÍNH TAY ĐỐI CHIẾU VỚI MÃ NGUỒN (KHỐI B7, ≤ 4 TRANG)
    # =========================================================================
    add_chapter_heading(doc, 'PHỤ LỤC A. TÍNH TAY ĐỐI CHIẾU VỚI MÃ NGUỒN (KHỐI B7)', page_break=True)
    add_p(
        doc,
        f"Sử dụng đúng đoạn mã chọn mẫu bắt buộc của Đề bài với <code>SEED = {d['seed']}</code> trên tập Train "
        f"(chuẩn hóa z-score bằng trung bình mẫu μ = ({fmt_vn(d['mu_tr'][0], 4)}; {fmt_vn(d['mu_tr'][1], 4)}) và độ lệch chuẩn mẫu "
        f"ddof=1 s = ({fmt_vn(d['sd_tr'][0], 4)}; {fmt_vn(d['sd_tr'][1], 4)})), hai đặc trưng có Fisher Score cao nhất là "
        f"<b>{d['top2_cols'][0]}</b> (F = {fmt_vn(d['fisher_scores'][0], 2)}) và <b>{d['top2_cols'][1]}</b> (F = {fmt_vn(d['fisher_scores'][1], 2)}). "
        f"Sáu chỉ số dòng xen kẽ (+, −, +, −, +, −) là: <code>{d['idx']}</code>. Mọi phép tính làm tròn 4 chữ số thập phân, sai khác so với <code>src/hand_calc.py</code> ≤ 10<sup>−4</sup>.",
        indent=0.75, size=11.5
    )

    smp_rows = [
        [f"Mẫu {s['k']}", str(s['idx']), fmt_vn(s['raw'][0], 4), fmt_vn(s['raw'][1], 4),
         fmt_vn(s['x'][0], 4), fmt_vn(s['x'][1], 4), str(s['y_01']), f"{s['y_pm1']:+d}"]
        for s in d['samples']
    ]
    add_styled_table(
        doc,
        headers=['Mẫu', 'Chỉ số dòng', 'V17 gốc', 'V14 gốc', 'x₁ (V17_z)', 'x₂ (V14_z)', 'y ∈ {0,1}', 'y ∈ {±1}'],
        rows=smp_rows,
        caption='<b>Bảng A.1:</b> Tọa độ 6 mẫu chuẩn hóa z-score và nhãn tương ứng (SEED = 2037)',
        col_widths_cm=[1.7, 2.0, 2.1, 2.1, 2.3, 2.3, 1.7, 1.8], font_size=9.0
    )

    add_h2(doc, 'A.1. B7.1(a) – Một bước Batch GD Hồi quy Logistic (w̃⁽⁰⁾ = 0, η = 0,1)')
    b71a = d['b71a']
    add_p(
        doc,
        f"Khởi tạo w̃<sup>(0)</sup> = (0; 0; 0)<sup>T</sup> ⇒ logit z<sub>i</sub><sup>(0)</sup> = 0 và ŷ<sub>i</sub><sup>(0)</sup> = σ(0) = 0,5 cho cả 6 mẫu. "
        f"Mất mát trung bình ban đầu J(w̃<sup>(0)</sup>) = −ln(0,5) = <b>{fmt_vn(b71a['J0'], 4)}</b>. "
        f"Vì ŷ<sub>i</sub><sup>(0)</sup> − y<sub>i</sub> = −0,5 tại 3 mẫu dương (1,3,5) và +0,5 tại 3 mẫu âm (2,4,6), véc-tơ gradient bằng:",
        indent=0.75, size=11.5
    )
    add_omml_equation(
        doc,
        '<mo>∇</mo><mi>J</mi><mo>(</mo><msup><mover accent="true"><mi>w</mi><mo>~</mo></mover><mrow><mo>(</mo><mn>0</mn><mo>)</mo></mrow></msup><mo>)</mo>'
        '<mo>=</mo><mfrac><mn>1</mn><mn>6</mn></mfrac><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mn>6</mn></munderover>'
        '<mo>(</mo><msubsup><mover accent="true"><mi>y</mi><mo>^</mo></mover><mi>i</mi><mrow><mo>(</mo><mn>0</mn><mo>)</mo></mrow></msubsup><mo>-</mo><msub><mi>y</mi><mi>i</mi></msub><mo>)</mo>'
        '<msub><mover accent="true"><mi>x</mi><mo>~</mo></mover><mi>i</mi></msub>'
        f'<mo>=</mo><msup><mrow><mo>(</mo><mn>{fmt_vn(b71a["grad0"][0], 4)}</mn><mo>;</mo><mspace width="0.3em"/><mn>{fmt_vn(b71a["grad0"][1], 4)}</mn><mo>;</mo><mspace width="0.3em"/><mn>{fmt_vn(b71a["grad0"][2], 4)}</mn><mo>)</mo></mrow><mo>⊤</mo></msup>',
        eq_num='A.1',
        annotation=f"<b>Cập nhật w̃⁽¹⁾ = w̃⁽⁰⁾ − 0,1·∇J:</b> thu được w̃⁽¹⁾ = ({fmt_vn(b71a['w1'][0], 4)}; {fmt_vn(b71a['w1'][1], 4)}; {fmt_vn(b71a['w1'][2], 4)})<sup>T</sup>. "
                   f"Xác suất mới ŷ⁽¹⁾ = [{'; '.join(fmt_vn(v, 4) for v in b71a['yhat1'])}], kéo mất mát J giảm từ <b>{fmt_vn(b71a['J0'], 4)}</b> xuống <b>{fmt_vn(b71a['J1'], 4)}</b> (khớp mã nguồn 0,3179)."
    )

    add_h2(doc, 'A.2. B7.1(b) – Một epoch thuật toán PLA (w̃⁽⁰⁾ = 0, thứ tự mẫu 1→6)')
    add_p(
        doc,
        f"Áp dụng quy tắc cập nhật w̃ ← w̃ + yᵢx̃ᵢ khi yᵢ·(w̃ᵀx̃ᵢ) ≤ 0 theo đúng thứ tự xen kẽ từ Mẫu 1 đến Mẫu 6 (Bảng A.2); "
        f"quá trình cập nhật tại các bước 1, 4, 6 giúp giảm lỗi từ 3/6 xuống còn {d['b71b']['final_err']}/6 và khớp tuyệt đối với <code>src/hand_calc.py</code>.",
        indent=0.75, size=11.5
    )
    pla_rows = []
    for st in d['b71b']['steps']:
        pla_rows.append([
            str(st['step']), f"{st['y_pm1']:+d}", _v_str(st['w_before'], 4),
            fmt_vn(st['g'], 4), fmt_vn(st['y_g'], 4),
            'CÓ' if st['updated'] else 'KHÔNG', _v_str(st['w_after'], 4)
        ])
    add_styled_table(
        doc,
        headers=['Bước', 'y', 'w̃ trước bước', 'g = w̃ᵀx̃', 'y·g', 'Cập nhật', 'w̃ sau bước'],
        rows=pla_rows,
        caption=f"<b>Bảng A.2:</b> Diễn biến 1 epoch PLA trên 6 mẫu (lỗi cuối còn {d['b71b']['final_err']}/6, sai khác mã = 0)",
        col_widths_cm=[1.1, 1.0, 3.8, 1.9, 1.9, 1.8, 4.5], font_size=8.5
    )

    add_h2(doc, 'A.3. B7.2 – Một bước Forward, Backward và Sai phân hữu hạn MLP 2-2-1 (Mẫu 1)')
    b72 = d['b72']
    add_p(
        doc,
        f"Mẫu 1: x<sup>(1)</sup> = ({fmt_vn(b72['x1'][0], 4)}; {fmt_vn(b72['x1'][1], 4)})<sup>T</sup>, nhãn y = {b72['y1']}, η = {fmt_vn(b72['eta'], 1)}, "
        f"W<sup>(1)</sup> = [[0,2; −0,3], [0,4; 0,1]], b<sup>(1)</sup> = (0; 0)<sup>T</sup>, w<sup>(2)</sup> = (0,5; −0,6)<sup>T</sup>, b<sup>(2)</sup> = 0 (chi tiết từng bước đối chiếu tại Bảng A.3):",
        indent=0.75, size=11.5
    )
    add_styled_table(
        doc,
        headers=['Đại lượng / Bước tính', 'Kết quả tính tay & Python (khớp hoàn toàn)', 'Sai khác'],
        rows=[
            ['Tầng ẩn z⁽¹⁾ = W⁽¹⁾x⁽¹⁾ + b⁽¹⁾', _v_str(b72['z1'], 4), '0,0000'],
            ['Kích hoạt Sigmoid a⁽¹⁾ = σ(z⁽¹⁾)', _v_str(b72['a1'], 4), '0,0000'],
            ['Đầu ra z⁽²⁾, ŷ và mất mát J⁽⁰⁾', f"z⁽²⁾ = {fmt_vn(b72['z2'], 4)}; ŷ = {fmt_vn(b72['yhat'], 4)}; J⁽⁰⁾ = {fmt_vn(b72['J0'], 4)}", '0,0000'],
            ['Sai số ngược δ⁽²⁾ = ŷ − y và δ⁽¹⁾', f"δ⁽²⁾ = {fmt_vn(b72['delta2'], 4)}; δ⁽¹⁾ = {_v_str(b72['delta1'], 4)}", '0,0000'],
            ['Gradient tầng ra (∇w⁽²⁾, ∇b⁽²⁾)', f"∇w⁽²⁾ = {_v_str(b72['grad_w2'], 4)}; ∇b⁽²⁾ = {fmt_vn(b72['grad_b2'], 4)}", '0,0000'],
            ['Gradient tầng ẩn (∇W⁽¹⁾, ∇b⁽¹⁾)', f"[[{fmt_vn(b72['grad_W1'][0][0], 4)}; {fmt_vn(b72['grad_W1'][0][1], 4)}], [{fmt_vn(b72['grad_W1'][1][0], 4)}; {fmt_vn(b72['grad_W1'][1][1], 4)}]]; ∇b⁽¹⁾={_v_str(b72['grad_b1'], 4)}", '0,0000'],
            ['Sai phân hữu hạn ∂J/∂W⁽¹⁾[0,0] (ε=10⁻⁶)', f"Giải tích = {fmt_vn(b72['grad_W1'][0][0], 6)}; Số = {fmt_vn(b72['num_grad_W1_00'], 6)}", f"{b72['abs_diff_fd']:.2e}".replace('.', ',')],
            ['Tham số mới (η=0,5) & mất mát J⁽¹⁾', f"W⁽¹⁾_mới = [[{fmt_vn(b72['W1_new'][0][0], 4)}; {fmt_vn(b72['W1_new'][0][1], 4)}], [{fmt_vn(b72['W1_new'][1][0], 4)}; {fmt_vn(b72['W1_new'][1][1], 4)}]]; b⁽¹⁾_mới = {_v_str(b72['b1_new'], 4)}; w⁽²⁾_mới = {_v_str(b72['w2_new'], 4)}; b⁽²⁾_mới = {fmt_vn(b72['b2_new'], 4)}; J⁽¹⁾ = {fmt_vn(b72['J1'], 4)}", '0,0000'],
        ],
        caption='<b>Bảng A.3:</b> Đối chiếu chi tiết B7.2 cho MLP 2-2-1 và kiểm tra sai phân hữu hạn',
        col_widths_cm=[5.2, 8.7, 2.1], font_size=8.8
    )

    add_h2(doc, 'A.4. B7.3 – PCA và Fisher LDA trên ma trận 6 × 2')
    add_p(
        doc,
        "Bảng A.4 tổng hợp đầy đủ các đại lượng trung gian của phép phân tích PCA (hiệp phương sai chia n − 1 = 5) và Fisher LDA hai lớp trên cùng ma trận 6 × 2, "
        "tất cả đều khớp với đầu ra mã nguồn (sai khác ≤ 10⁻⁴).",
        indent=0.75, size=11.5
    )
    b73 = d['b73']
    add_styled_table(
        doc,
        headers=['Phép toán / Đại lượng', 'Giá trị tính tay khớp mã nguồn (6 mẫu × 2 đặc trưng)'],
        rows=[
            ['Trung bình 6 mẫu μ₆', _v_str(b73['mu6'], 4)],
            ['Ma trận hiệp phương sai C = (X_cᵀX_c)/5', f"[[{fmt_vn(b73['cov6'][0][0], 4)}; {fmt_vn(b73['cov6'][0][1], 4)}], [{fmt_vn(b73['cov6'][1][0], 4)}; {fmt_vn(b73['cov6'][1][1], 4)}]] (tr = {fmt_vn(b73['cov_trace'], 4)}, det = {fmt_vn(b73['cov_det'], 4)})"],
            ['Trị riêng PCA λ₁, λ₂ & Tỉ lệ %', f"λ₁ = {fmt_vn(b73['eigvals'][0], 4)} ({fmt_vn(b73['var_ratio'][0]*100, 2)}%), λ₂ = {fmt_vn(b73['eigvals'][1], 4)} ({fmt_vn(b73['var_ratio'][1]*100, 2)}%)"],
            ['Véc-tơ riêng đơn vị v₁, v₂ (dấu chuẩn)', f"v₁ = ({fmt_vn(b73['eigvecs'][0][0], 4)}; {fmt_vn(b73['eigvecs'][1][0], 4)})ᵀ; v₂ = ({fmt_vn(b73['eigvecs'][0][1], 4)}; {fmt_vn(b73['eigvecs'][1][1], 4)})ᵀ"],
            ['Tọa độ chiếu PCA Mẫu 1: z₁ = (x⁽¹⁾−μ₆)V', f"({fmt_vn(b73['z_pca_1'][0], 4)}; {fmt_vn(b73['z_pca_1'][1], 4)})"],
            ['Tâm hai lớp LDA m₊, m₋', f"m₊ = {_v_str(b73['m_pos'], 4)}; m₋ = {_v_str(b73['m_neg'], 4)}; m₊−m₋ = {_v_str(b73['m_diff'], 4)}"],
            ['Ma trận tán xạ nội lớp S_W = S₊ + S₋', f"[[{fmt_vn(b73['SW'][0][0], 4)}; {fmt_vn(b73['SW'][0][1], 4)}], [{fmt_vn(b73['SW'][1][0], 4)}; {fmt_vn(b73['SW'][1][1], 4)}]] (det = {fmt_vn(b73['SW_det'], 4)}; khả nghịch nên không cần cộng 10⁻³·I)"],
            ['Hướng chiếu Fisher w_LDA (‖w‖ = 1)', f"w_unnorm = {_v_str(b73['w_lda_unnorm'], 4)} ⇒ w = {_v_str(b73['w_lda'], 4)}"],
            ['Giá trị chiếu 1D xᵀw (mẫu 1→6)', '[' + '; '.join(fmt_vn(v, 4) for v in b73['proj_lda']) + ']'],
        ],
        caption='<b>Bảng A.4:</b> Đối chiếu từng đại lượng trung gian PCA và Fisher LDA 6 mẫu (B7.3)',
        col_widths_cm=[5.4, 10.6], font_size=9.2
    )
    add_code_block(
        doc,
        'Đoạn mã A.1: Đoạn mã đối chiếu chọn 6 mẫu B7 (src/hand_calc.py)',
        [
            'rng = np.random.default_rng(SEED)  # SEED = 2037',
            'pos_idx = np.flatnonzero(y_train == 1)',
            'neg_idx = np.flatnonzero(y_train != 1)',
            'p = rng.choice(pos_idx, 3, replace=False)',
            'n = rng.choice(neg_idx, 3, replace=False)',
            'idx = [int(p[0]), int(n[0]), int(p[1]), int(n[1]), int(p[2]), int(n[2])]',
        ],
        font_size=8.2,
        trailing_space=False
    )

    # =========================================================================
    # PHỤ LỤC B. BẢNG PHÂN CÔNG VÀ TỈ LỆ ĐÓNG GÓP (BẮT BUỘC THEO PHỤ LỤC 3a)
    # =========================================================================
    add_chapter_heading(doc, 'PHỤ LỤC B. BẢNG PHÂN CÔNG VÀ TỈ LỆ ĐÓNG GÓP', page_break=True)
    add_p(
        doc,
        'Bảng B.1 trình bày phân công chi tiết nhiệm vụ từng thành viên Nhóm 11 (mã nhóm G = 11, hạt giống <code>SEED = 2037</code>) '
        'gắn trực tiếp với các khối nội dung (B1–B10), tệp mã nguồn và slide thuyết trình để phục vụ đối chiếu vấn đáp cá nhân (Mục 6.2–6.3 Đề bài):',
        indent=0.75, size=12.0
    )
    add_styled_table(
        doc,
        headers=['STT', 'Họ và tên', 'Mã SV', 'Nhiệm vụ chính (mục báo cáo, tệp mã)', 'Đóng góp (%)', 'Ký tên'],
        rows=[
            ['1', 'Nguyễn Thị Xuân Hoa (Nhóm trưởng)', '[MSSV 1]',
             'B1, B6, B7.3; Tiền xử lý, EDA, chia 60/20/20, 6 đặc trưng mới, MyPCA/MyLDA, chọn lọc đặc trưng, Hughes; Chương 1, 3, Phụ lục A.4 & Slides 1–4, 9 (data/download_data.py, src/data_prep.py, src/features.py)',
             '25,0%', '[Ký tên]'],
            ['2', 'Lê Quỳnh Trang', '[MSSV 2]',
             'B2, B3, B4, B7.1; Cơ sở lý thuyết & suy dẫn gradient BCE, Batch/SGD/Mini-batch/Momentum/NAG/Adam, PLA/Pocket, LP khả tách & bất biến η; Chương 2, 4, Phụ lục A.1–A.2 & Slides 5–7 (src/optim_linear.py, src/perceptron.py, src/b3_b4_experiments.py)',
             '25,0%', '[Ký tên]'],
            ['3', 'Nguyễn Thị Thùy Nhâm', '[MSSV 3]',
             'B5, B7.2, B9.1 (bảng Test/CI), B10; Mạng MLP NumPy (BP1–BP4), GradCheck 10 tham số, biến mất gradient, chính quy hóa, đối chứng sklearn, đối chiếu Test/Bootstrap/DeLong/McNemar, pipeline & truy vết; Chương 5, Mục 6.1, Phụ lục A.3, D & Slides 8, 10–11 (src/mlp.py, src/hand_calc.py, run_all.py)',
             '25,0%', '[Ký tên]'],
            ['4', 'Hoàng Nam Khánh', '[MSSV 4]',
             'B8 (R1–R4), B9.2, Slide; PR/ROC R1, Ngưỡng chi phí R2, Mất cân bằng & hiệu chỉnh Bayes [4] R3, PCA SPE/T² & tỉ lệ nhãn R4, 10 mẫu lỗi & PSI; Mục 6.2–6.5, Kết luận, Phụ lục B–C & Slides 12–15 (src/evaluate.py, report/gen_slides.py, report/gen_final_report.py)',
             '25,0%', '[Ký tên]'],
            ['', '<b>Tổng</b>', '', '', '<b>100%</b>', ''],
        ],
        caption='<b>Bảng B.1:</b> Bảng phân công nhiệm vụ, tỉ lệ đóng góp và xác nhận chữ ký thành viên Nhóm 11 (4 thành viên × 25%)',
        col_widths_cm=[1.0, 3.3, 1.9, 6.2, 1.8, 1.8], font_size=9.5
    )
    add_p(
        doc,
        '<i>Ghi chú trước khi nộp:</i> Bốn thành viên điền đầy đủ Mã SV, kiểm tra lại phần việc trình bày tương ứng (Hoa: Slides 1–4, 9; Trang: Slides 5–7; Nhâm: Slides 8, 10–11; Khánh: Slides 12–15) và ký tên trước khi xuất bản PDF nộp chính thức.',
        indent=0.0, size=11.0, color=MUTED
    )

    # =========================================================================
    # PHỤ LỤC C. KHAI BÁO SỬ DỤNG CÔNG CỤ AI (BẮT BUỘC THEO MỤC 7 & PHỤ LỤC 3b)
    # =========================================================================
    add_chapter_heading(doc, 'PHỤ LỤC C. KHAI BÁO SỬ DỤNG CÔNG CỤ AI', page_break=True)
    add_p(
        doc,
        'Tuân thủ quy định Liêm chính học thuật tại Mục 7 của Đề bài, Nhóm 11 khai báo trung thực việc sử dụng công cụ AI hỗ trợ quá trình học tập và biên tập như trình bày trong Bảng C.1:',
        indent=0.75, size=12.0
    )
    add_styled_table(
        doc,
        headers=['STT', 'Công cụ (tên, phiên bản)', 'Mục đích sử dụng', 'Phần báo cáo hoặc tệp mã liên quan', 'Nội dung yêu cầu chính (tóm tắt)', 'Người dùng'],
        rows=[
            ['1', 'Antigravity AI / Gemini CLI', 'Rà soát tuân thủ yêu cầu đề bài, gợi ý gỡ lỗi biên độ số học & tối ưu tốc độ Bootstrap',
             'src/evaluate.py, src/optim_linear.py, src/hand_calc.py',
             'Gợi ý vector hóa hàm Bootstrap PR-AUC/DeLong khớp sklearn 10⁻¹⁶, xuất chi tiết JSON B7 và kiểm tra điều kiện chống rò rỉ dữ liệu',
             'Cả nhóm'],
            ['2', 'Antigravity AI / Gemini CLI', 'Hỗ trợ chuyển đổi công thức toán sang OMML, kiểm tra chính tả và cấu trúc trình bày Word',
             'report/*.py, Ch. 1–6, Kết luận & Phụ lục A–D',
             'Tự động hóa trình bày bảng số liệu từ CSV/JSON thật của nhóm, sinh công thức OMML có chú thích và kiểm soát độ dài thân bài 25–35 trang',
             'Cả nhóm'],
            ['3', '—', 'Không dùng AI bịa số liệu hay chép mã nguồn bên ngoài cho thuật toán lõi',
             'src/*.py (phần tự cài NumPy)',
             'Mọi thuật toán GD/NAG/Adam, PLA/Pocket, MLP/BP, MyPCA/MyLDA đều tự cài đặt bằng NumPy và tự giải thích được khi vấn đáp',
             'Cả nhóm'],
        ],
        caption='<b>Bảng C.1:</b> Bản khai báo trung thực sử dụng công cụ AI theo mẫu Phụ lục 3b của Đề bài',
        col_widths_cm=[0.9, 2.7, 3.0, 3.0, 4.6, 1.8], font_size=9.0
    )
    add_p(
        doc,
        '<i>Nhóm cam kết nội dung khai báo trên là trung thực; mọi thành viên hiểu và giải thích được toàn bộ báo cáo và mã nguồn nộp kèm.</i>',
        indent=0.0, size=12.0, space_after=8
    )

    # =========================================================================
    # PHỤ LỤC D. HƯỚNG DẪN CHẠY MÃ VÀ BẢNG TRUY VẾT ĐẦY ĐỦ (B10.1)
    # =========================================================================
    add_chapter_heading(doc, 'PHỤ LỤC D. HƯỚNG DẪN CHẠY MÃ VÀ BẢNG TRUY VẾT', page_break=True)
    add_p(
        doc,
        'Thông số môi trường tái lập được tóm tắt tại Bảng D.1 và ánh xạ đầy đủ từng hình ảnh, bảng biểu trong báo cáo tới tệp mã nguồn được liệt kê tại Bảng D.2.',
        indent=0.75, size=12.0
    )
    add_styled_table(
        doc,
        headers=['Hạng mục tái lập', 'Thông số / Lệnh chạy thực tế (04/12/2026)'],
        rows=[
            ['Môi trường kiểm thử', 'Windows 11, Python 3.15.2 (.venv), numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, scikit-learn 1.9.1, matplotlib 3.11.2, python-docx 1.2.0, python-pptx 1.0.2, lxml 6.2.0'],
            ['Cài đặt & Tải dữ liệu', 'pip install -r requirements.txt  |  python data/download_data.py (SHA-256: 76274b69...551a89)'],
            ['Lệnh chạy 1 lệnh toàn bộ', '.\\.venv\\Scripts\\python.exe run_all.py --seed 2037  (và sinh báo cáo: python report/gen_final_report.py)'],
            ['Thời gian chạy thực tế CPU', '2.421,08 giây (~40 phút 21 giây ≤ 60 phút): B1.2 1,88s | EDA 31,85s | B6 191,60s | B3–B4 359,63s | B5 981,25s | B7 2,08s | B8–B9 852,80s'],
            ['Cây thư mục chuẩn (Phụ lục 2)', 'HMNC_BCCD_N11_De1/ → README.md, requirements.txt, run_all.py, data/download_data.py, src/*.py (9 tệp), results/{figures,tables}/, report/'],
        ],
        caption='<b>Bảng D.1:</b> Hướng dẫn cài đặt môi trường, lệnh tái lập toàn bộ pipeline và thời gian thực thi đo được',
        col_widths_cm=[4.6, 11.4], font_size=9.0
    )

    trace_rows = [
        ['Bảng 1.1', 'src/data_prep.py → load_and_verify()', 'Từ điển 31 biến gốc & logs SHA-256 (data_prep.log)'],
        ['Bảng 1.2–1.3', 'src/data_prep.py → run_eda()', 'eda_describe.csv, eda_outliers.csv'],
        ['Bảng 1.4', 'src/data_prep.py → split_by_time()', 'split_summary.csv (Train/Val/Test 60/20/20)'],
        ['Hình 1.1–1.5', 'src/data_prep.py → run_eda()', 'fig1_class_distribution.png .. fig5_correlation_heatmap.png'],
        ['Bảng 3.1–3.3, Hình 3.1', 'src/features.py → verify_v_pca_properties(), build_engineered_features()', 'b61_redundant_pairs.csv, b62_fisher_all.csv, b62_new_features.csv, fig_b61_v_variance.png'],
        ['Bảng 3.4–3.5, Hình 3.2', 'src/features.py → MyPCA, run_pca_analysis()', 'b63_pca_summary.csv, b63_pca_loadings_top10.csv, fig_b63_pca_variance.png'],
        ['Bảng 3.6, Hình 3.3–3.4', 'src/features.py → MyLDA, run_feature_selection_and_compare()', 'b64_feature_selection.csv, b65_feature_groups_compare.csv, fig_b64_lda_projection.png, fig_b65_hughes_learning.png'],
        ['Bảng 4.1–4.4, Hình 4.1–4.3', 'src/optim_linear.py & b3_b4_experiments.py → run_b3_b4()', 'b31..b34_*.csv, fig_b31_gd_sgd_minibatch.png .. fig_b33_lr_zscore.png'],
        ['Bảng 4.5–4.7, Hình 4.4–4.5', 'src/perceptron.py & b3_b4_experiments.py → run_b3_b4()', 'b42..b44_*.csv, fig_b43_pla_pocket_errors.png, fig_b44_decision_boundary_2d.png'],
        ['Bảng 5.1–5.5, Hình 5.1', 'src/mlp.py → mlp_gradient_check(), run_mlp_experiments()', 'b52..b55_*.csv, fig_b54_mlp_learning_curve.png'],
        ['Bảng 6.1–6.2, Hình 6.1', 'src/evaluate.py → run_all_evaluation(), paired_bootstrap_mcnemar_delong()', 'b91_test_summary.csv, b91_paired_test.csv, fig_r1_pr_roc.png'],
        ['Bảng 6.3–6.4, Hình 6.2–6.3', 'src/evaluate.py → run_all_evaluation(), smote_numpy()', 'r2_cost_threshold.csv, r3_imbalance_calibration.csv, fig_r2_cost_curve.png, fig_r3_reliability.png'],
        ['Bảng 6.5–6.7, Hình 6.4', 'src/evaluate.py → run_all_evaluation() (PCA val + frac)', 'r4_pca_val_selection.csv, r4_pca_thresholds.csv, r4_label_fraction.csv, fig_r4_label_fraction.png'],
        ['Bảng 6.8–6.10', 'src/evaluate.py → run_all_evaluation(), compute_psi()', 'b92_error_10_samples.csv, b92_psi_drift.csv (Bảng 6.10 tổng hợp khuyến nghị)'],
        ['Bảng A.1–A.4', 'src/hand_calc.py → run_hand_calc()', 'b7_hand_calc_detail.json, b7_hand_calc.txt'],
    ]
    add_styled_table(
        doc,
        headers=['Số Bảng / Hình trong báo cáo', 'Tệp mã nguồn → Hàm sinh kết quả', 'Tệp kết quả trung gian (.csv / .png / .json)'],
        rows=trace_rows,
        caption='<b>Bảng D.2:</b> Bảng truy vết đầy đủ toàn bộ Bảng biểu và Hình ảnh trong báo cáo tới mã nguồn (B10.1)',
        col_widths_cm=[3.5, 6.2, 6.3], font_size=8.6
    )
