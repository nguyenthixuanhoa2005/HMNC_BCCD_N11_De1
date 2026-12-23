"""
ch_experiments_body.py – Chương 3–6, Kết luận & Tài liệu tham khảo (khớp chuẩn Bảng 3 Đề bài)
Đề 1 – Nhóm 11 | SEED = 2037
"""

import os
import pandas as pd
from omml_helper import (
    NAVY, DARK, MUTED, add_p, add_bullet, add_chapter_heading,
    add_h2, add_h3, add_omml_equation, add_figure, add_styled_table,
    add_code_block, fmt_vn
)


def _fmt_ci_vn(s: str) -> str:
    return str(s).replace('.', ',')


def build_ch3_to_conclusion(doc, root_dir: str):
    tab_dir = os.path.join(root_dir, 'results', 'tables')
    fig_dir = os.path.join(root_dir, 'results', 'figures')

    # =========================================================================
    # CHƯƠNG 3. XÂY DỰNG ĐẶC TRƯNG VÀ GIẢM CHIỀU (KHỐI B6)
    # =========================================================================
    add_chapter_heading(doc, 'CHƯƠNG 3. XÂY DỰNG ĐẶC TRƯNG VÀ GIẢM CHIỀU', page_break=True)

    add_h2(doc, '3.1. Phân tích thang đo, xếp hạng Fisher đặc trưng gốc và kiểm chứng V1–V28 (B6.1)')
    add_p(
        doc,
        'Ba mươi biến đầu vào có thang đo khác biệt rõ rệt: <code>Time</code> thuộc thang khoảng/tỉ lệ (giây kể từ t = 0), '
        '<code>Amount</code> là thang tỉ lệ có đơn vị EUR lệch phải nặng [0; 25.691,16], <code>V1–V28</code> thuộc thang khoảng đã chiếu trực giao trước, '
        'và <code>Class</code> là biến nhị phân định danh {0, 1}. Khi xếp hạng toàn bộ đặc trưng trên tập Train theo tiêu chí Fisher Score (2.14), '
        'khả năng phân tách lớp tập trung không đồng đều trên từng biến (Bảng 3.1).',
        indent=0.75
    )

    df_all = pd.read_csv(os.path.join(tab_dir, 'b62_fisher_all.csv'))
    scale_map = {
        'Amount': 'Tỉ lệ (EUR)', 'Time': 'Khoảng (giây)', 'is_night': 'Nhị phân {0,1}',
        'log_amount': 'Tỉ lệ biến đổi', 'mahalanobis_legit': 'Tỉ lệ (≥ 0)',
        'tx_density_600s': 'Tỉ lệ log(1+count)', 'hour_sin': 'Khoảng [−1,1]', 'hour_cos': 'Khoảng [−1,1]'
    }
    pick_names = ['mahalanobis_legit', 'V17', 'V14', 'V12', 'V3', 'V10', 'tx_density_600s', 'is_night', 'V26', 'V13', 'V25']
    sub_f = df_all[df_all['Dac_trung'].isin(pick_names)]
    f_rows = [
        [str(r['Dac_trung']), scale_map.get(str(r['Dac_trung']), 'Khoảng (PCA)'),
         fmt_vn(r['Mean_0'], 4), fmt_vn(r['Mean_1'], 4), fmt_vn(r['Fisher_score'], 4)]
        for _, r in sub_f.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Đặc trưng (Top mạnh & yếu)', 'Thang đo', 'TB Hợp lệ (0)', 'TB Gian lận (1)', 'Fisher Score'],
        rows=f_rows,
        caption='<b>Bảng 3.1:</b> Bảng xếp hạng tiêu biểu các đặc trưng mạnh nhất và yếu nhất theo Fisher Score trên Train',
        col_widths_cm=[3.6, 3.2, 3.0, 3.1, 3.1], font_size=9.5
    )
    add_p(
        doc,
        '<b>Nhận xét nghiệp vụ 3 nhóm đặc trưng mạnh và 3 nhóm đặc trưng yếu:</b> (1) <code>V17</code> (Fisher = 93,3361, TB −7,9465 ở gian lận vs +0,0586 ở hợp lệ), '
        '<code>V14</code> (62,1596, −7,1098 vs +0,0980) và <code>V12</code> (40,8325, −7,0685 vs −0,0841) là ba thành phần PCA nhạy nhất với các tổ hợp bất thường về hành vi chi tiêu '
        '(kênh trực tuyến/mã PIN/giá trị đột biến), tạo độ dịch chuyển âm sâu đặc trưng cho gian lận; (2) ngược lại, <code>V25</code> (0,0004), <code>V13</code> (0,0019) và '
        '<code>V26</code> (0,0024) là những thành phần phương sai nhỏ thuộc phần đuôi phổ PCA chủ yếu chứa nhiễu nền, tâm hai lớp gần như trùng khít nhau (~0,01–0,09) nên gần như vô ích khi tách lớp đơn biến; '
        '(3) <code>Amount</code> thô chỉ đạt Fisher = 0,0108 vì phương sai khổng lồ của lớp hợp lệ (max 25.691 EUR) che mờ chênh lệch trung bình 112,96 vs 87,40 EUR.',
        indent=0.75
    )

    add_figure(
        doc, os.path.join(fig_dir, 'fig_b61_v_variance.png'),
        '<b>Hình 3.1:</b> Kiểm chứng V1–V28 là thành phần chính: phương sai trên Train giảm dần từ V1 xuống V28.',
        width_cm=13.4
    )
    df_red = pd.read_csv(os.path.join(tab_dir, 'b61_redundant_pairs.csv'))
    red_rows = [
        [str(r['Bien_1']), str(r['Bien_2']), fmt_vn(r['Tuong_quan_r'], 4), fmt_vn(r['Tri_tuyet_doi'], 4)]
        for _, r in df_red.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Đặc trưng 1', 'Đặc trưng 2', 'Tương quan r', '|r|'],
        rows=red_rows,
        caption='<b>Bảng 3.2:</b> Top cặp đặc trưng có tương quan lớn nhất trên tập Train (phát hiện dư thừa với Amount)',
        col_widths_cm=[4.0, 4.0, 4.0, 4.0]
    )
    add_p(
        doc,
        '<b>Nhận xét Hình 3.1 & Bảng 3.2:</b> Đường phương sai trên <b>Hình 3.1</b> giảm đều theo thứ tự chỉ số từ <b>3,3725</b> (<code>V1</code>), <b>2,5738</b> (<code>V2</code>), '
        '<b>1,8779</b> (<code>V3</code>) xuống còn <b>0,1465</b> (<code>V27</code>) và <b>0,0924</b> (<code>V28</code>), với trị tuyệt đối tương quan ngoài đường chéo trung bình chỉ <b>0,0293</b> — '
        'xác nhận định lượng <code>V1–V28</code> đúng là các thành phần chính trực giao. Riêng <code>Amount</code> có độ dư thừa tuyến tính đáng kể với <code>V2</code> (r = −0,5474) '
        'và <code>V20</code> (+0,4341) vì số tiền chưa được đưa vào không gian PCA trực giao độc lập.',
        indent=0.75
    )

    add_h2(doc, '3.2. Thiết kế 6 đặc trưng mới không rò rỉ tương lai (B6.2)')
    add_p(
        doc,
        'Nhằm khắc phục giới hạn của biến thô mà vẫn tuân thủ tuyệt đối nguyên tắc mọi thống kê chỉ học trên tập Train và chỉ nhìn về quá khứ, nhóm xây dựng 6 đặc trưng mới: '
        '(1) <code>mahalanobis_legit</code> tính khoảng cách Mahalanobis trên không gian 28 chiều tới tâm và ma trận hiệp phương sai của riêng giao dịch hợp lệ Train; '
        '(2) <code>tx_density_600s</code> đếm mật độ giao dịch toàn hệ thống trong cửa sổ 10 phút quá khứ hoàn toàn nhân quả qua tham số <code>side="left"</code> (Đoạn mã 3.1); '
        '(3)–(5) <code>is_night</code>, <code>hour_sin</code>, <code>hour_cos</code> dựa trên giả định mốc Time = 0 ứng với nửa đêm (đã được kiểm chứng thực nghiệm trên <b>Hình 1.3</b> khi lưu lượng hệ thống '
        'chạm đáy đúng 0–6h sáng trong khi tỉ trọng gian lận đạt 24,3%); và (6) <code>log_amount = log(1 + Amount)</code> nén độ lệch phải.',
        indent=0.75
    )
    add_code_block(
        doc,
        'Đoạn mã 3.1: Tính mật độ giao dịch 10 phút quá khứ nhân quả chặt (src/features.py)',
        [
            'def _tx_density_past(times: np.ndarray, window_sec: float = 600.0) -> np.ndarray:',
            '    """Đếm mật độ hệ thống chỉ nhìn về quá khứ (t - 600s <= tau < t)."""',
            '    left = np.searchsorted(times, times - window_sec, side="left")',
            '    right = np.searchsorted(times, times, side="left")',
            '    return np.log1p(np.maximum(0, right - left).astype(np.float64))',
        ]
    )

    df_nf = pd.read_csv(os.path.join(tab_dir, 'b62_new_features.csv'))
    nf_rows = [
        [str(r['Dac_trung']), str(r['Cong_thuc']), str(r['Y_nghia']),
         str(r['Fisher_truoc']).replace('.', ','), fmt_vn(r['Fisher_sau'], 4)]
        for _, r in df_nf.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Đặc trưng mới', 'Công thức', 'Ý nghĩa nghiệp vụ', 'Fisher trước', 'Fisher sau'],
        rows=nf_rows,
        caption='<b>Bảng 3.3:</b> Bảng 6 đặc trưng mới kèm công thức, ý nghĩa và chỉ số Fisher trước/sau trên Train',
        col_widths_cm=[2.9, 4.3, 4.3, 2.5, 2.0], font_size=9.5
    )
    add_p(
        doc,
        '<b>Nhận xét Bảng 3.3:</b> Đặc trưng <code>mahalanobis_legit</code> bứt phá lên đứng đầu toàn tập với Fisher Score = <b>171,1020</b> (gấp <b>1,83×</b> biến đơn mạnh nhất '
        '<code>V17 = 93,3361</code>; giá trị trung bình đạt 42,80 ở gian lận so với 4,60 ở hợp lệ), do tổng hợp được độ lệch đa biến đồng thời. Tương tự, <code>tx_density_600s</code> tăng Fisher '
        'từ 0,0456 lên <b>0,5133</b> (gấp <b>11,3×</b>), <code>is_night</code> tăng gấp <b>7,0×</b> (0,3211) và <code>log_amount</code> tăng gấp <b>3,1×</b> so với <code>Amount</code> thô.',
        indent=0.75
    )

    add_h2(doc, '3.3. PCA, LDA tự cài đặt, diễn giải 2 thành phần chính và giá trị PCA thêm lần hai (B6.3–B6.4)')
    df_pca = pd.read_csv(os.path.join(tab_dir, 'b63_pca_summary.csv'))
    pca_rows = [
        [f"{int(r['k'])}", fmt_vn(float(r['Phuong_sai_tich_luy']) * 100.0, 2) + '%',
         fmt_vn(r['MSE_tai_tao_val'], 4), str(r['Sai_so_tri_rieng_vs_sklearn']).replace('.', ',')]
        for _, r in df_pca.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Số thành phần (k)', 'Phương sai tích lũy (%)', 'MSE tái tạo trên Val', 'Sai số trị riêng vs sklearn'],
        rows=pca_rows,
        caption='<b>Bảng 3.4:</b> Phương sai tích lũy, sai số tái tạo Val và đối chứng MyPCA tự cài đặt vs sklearn',
        col_widths_cm=[3.5, 4.2, 4.1, 4.2]
    )

    df_load = pd.read_csv(os.path.join(tab_dir, 'b63_pca_loadings_top10.csv'))
    load_rows = [
        [str(r['Dac_trung']), fmt_vn(r['PC1_loading'], 4), fmt_vn(r['PC2_loading'], 4), fmt_vn(r['Abs_PC1'], 4)]
        for _, r in df_load.head(8).iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Đặc trưng (trước z-score)', 'Hệ số tải PC1', 'Hệ số tải PC2', '|PC1|'],
        rows=load_rows,
        caption='<b>Bảng 3.5:</b> Hệ số tải (loadings) tiêu biểu cho hai thành phần chính đầu tiên PC1 và PC2',
        col_widths_cm=[4.5, 3.8, 3.8, 3.9]
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_b63_pca_variance.png'),
        '<b>Hình 3.2:</b> Phương sai giải thích từng thành phần và tích lũy của MyPCA (k = 26 đạt 90,78%, k = 29 đạt 95%).',
        width_cm=13.2
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_b64_lda_projection.png'),
        '<b>Hình 3.3:</b> Phân bố giá trị chiếu Fisher LDA 1 chiều trên Val (AP = 0,7623).',
        width_cm=12.6
    )
    add_p(
        doc,
        '<b>Phân tích PCA (Bảng 3.4–3.5, Hình 3.2) & Diễn giải 2 thành phần chính:</b> Ma trận hiệp phương sai của <code>MyPCA</code> (fit trên 34 đặc trưng đã chuẩn hóa z-score) '
        'cho trị riêng khớp tuyệt đối với <code>sklearn.decomposition.PCA</code> tới sai số cực đại <b>1,52×10<sup>−14</sup></b> (≪ 10<sup>−6</sup>). Trên <b>Hình 3.2</b>, đường phương sai '
        'giảm đều khiến ta cần tới <b>k = 26</b> thành phần để giữ <b>90,78%</b> phương sai (MSE tái tạo Val = <b>0,2221</b>) và k = 29 để đạt 95%. Qua Bảng 3.5 và toàn bộ ma trận tải 34 biến, có thể diễn giải rõ hai thành phần đầu: '
        '(1) <b>PC1</b> đại diện cho <i>trục nhịp độ và khung giờ giao dịch</i> với tải lớn tại <code>tx_density_600s (+0,5025)</code>, <code>is_night (−0,4601)</code> và <code>hour_sin (−0,3471)</code>; '
        '(2) <b>PC2</b> phản ánh <i>trục rủi ro và cấu trúc các chiều ẩn nhạy cảm gian lận</i> dẫn đầu trên toàn bộ 34 chiều bởi <code>mahalanobis_legit (+0,6150)</code>, <code>V1 (−0,3737)</code>, <code>V3 (−0,3390)</code>, <code>V7 (−0,2507)</code> và <code>V14 (−0,2422)</code> (trong Bảng 3.5 còn ghi nhận <code>V14 (−0,2422)</code> và <code>V12 (−0,1119)</code>).',
        indent=0.75
    )
    add_p(
        doc,
        '<b>Đánh giá giá trị khi chạy PCA thêm một lần nữa và vai trò của LDA (Hình 3.3):</b> Vì <code>V1–V28</code> vốn đã trực giao và mang phương sai đồng đều sau z-score, việc chạy PCA lần hai '
        'không nén được số chiều mạnh (vẫn cần k = 26/34) và thậm chí làm giảm AP của Logistic tuyến tính do vứt bỏ 8 thành phần đuôi nhỏ nơi ẩn chứa sai lệch gian lận. Tuy nhiên, PCA thêm lần hai vẫn '
        'có hai ích lợi: (i) khử đa cộng tuyến giữa 6 đặc trưng mới và nhóm biến cũ thành trục tổng hợp PC1, và (ii) cung cấp bộ phát hiện bất thường không giám sát SPE trong Yêu cầu R4. Ngược lại, '
        '<b>MyLDA</b> có giám sát nén toàn bộ 34 chiều xuống đúng 1 trục phân biệt vẫn đạt <b>AP_val = 0,7623</b> (<b>Hình 3.3</b>, tách rõ đuôi dương +8 đến +16 của lớp gian lận).',
        indent=0.75
    )

    add_h2(doc, '3.4. Chọn lọc đặc trưng (Lọc vs Nhúng), So sánh nhóm đặc trưng & Hughes (B6.4–B6.5)')
    df_fs = pd.read_csv(os.path.join(tab_dir, 'b64_feature_selection.csv'))
    add_p(
        doc,
        f"Kết quả chọn lọc đặc trưng thực hiện hoàn toàn trên tập Train cho thấy sự bổ trợ rõ nét giữa hai họ thuật toán <b>[1, tr. 521–567]</b>: "
        f"(1) <b>Họ Lọc (Fisher top-15)</b> giữ lại 15 biến có chỉ số đơn biến cao nhất: <code>{df_fs.iloc[0]['Danh_sach']}</code>; "
        f"(2) <b>Họ Nhúng (Logistic L<sub>1</sub> giải bằng ISTA, λ<sub>1</sub> = 0,005)</b> co thưa 12 trọng số về 0 và giữ lại <b>{int(df_fs.iloc[1]['So_dac_trung'])} đặc trưng</b>: "
        f"<code>{df_fs.iloc[1]['Danh_sach']}</code>. Cả hai phương pháp đều đồng thuận giữ lại <code>mahalanobis_legit</code>, <code>V14</code> và <code>V12</code>.",
        indent=0.75
    )

    df_cmp = pd.read_csv(os.path.join(tab_dir, 'b65_feature_groups_compare.csv'))
    cmp_rows = [
        [str(r['Nhom_dac_trung']), f"{int(r['So_chieu'])}", _fmt_ci_vn(r['AP_Logistic_val']), _fmt_ci_vn(r['AP_MLP_val'])]
        for _, r in df_cmp.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Nhóm đặc trưng khảo sát', 'Số chiều d', 'AP_val Logistic tự cài (TB ± SD)', 'AP_val MLP NumPy (TB ± SD)'],
        rows=cmp_rows,
        caption='<b>Bảng 3.6:</b> Đối chiếu cùng hai mô hình trên 5 nhóm đặc trưng tại Val (Bootstrap 1.000 lượt cho SD)',
        col_widths_cm=[5.2, 2.2, 4.3, 4.3]
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_b65_hughes_learning.png'),
        '<b>Hình 3.4:</b> (a) Hiện tượng Hughes với cỡ mẫu cố định n=12.000; (b) Đường cong học theo tỉ lệ dữ liệu huấn luyện (Val).',
        width_cm=13.6
    )
    add_p(
        doc,
        '<b>Phân tích Bảng 3.6 & Hình 3.4:</b> Trên MLP NumPy, tập rút gọn <b>Fisher-15</b> đạt đỉnh <b>AP_val = 0,7700 ± 0,0566</b> (nhỉnh hơn cả tập đầy đủ 34 chiều là 0,7592 ± 0,0571) '
        'vì loại bỏ 19 biến yếu gây nhiễu trên 57 ca gian lận Val. Với PCA (k = 26), Logistic tuyến tính mất mạnh tín hiệu (giảm từ 0,7518 xuống 0,6743) vì biên tuyến tính cần các đuôi nhỏ trực giao, '
        'còn MLP bù đắp được (0,7649). Quan sát <b>Hình 3.4a</b> khẳng định trực tiếp <b>hiện tượng Hughes</b>: khi giữ cố định cỡ mẫu n = 12.000, hiệu năng vọt lên đỉnh ~0,73 tại d = 10–15 '
        'rồi suy giảm (0,67–0,72) khi thêm các chiều nhiễu làm tăng phương sai ước lượng; đồng thời <b>Hình 3.4b</b> cho thấy tăng tỉ lệ dữ liệu Train từ 10% lên 100% giúp MLP tăng đều từ 0,714 lên 0,759.',
        indent=0.75
    )

    # =========================================================================
    # CHƯƠNG 4. MÔ HÌNH TUYẾN TÍNH: TỐI ƯU GD VÀ PERCEPTRON (KHỐI B3 & B4)
    # =========================================================================
    add_chapter_heading(doc, 'CHƯƠNG 4. MÔ HÌNH TUYẾN TÍNH: TỐI ƯU GD VÀ PERCEPTRON', page_break=True)

    add_h2(doc, '4.1. Thực nghiệm Gradient Descent: Batch, SGD, Mini-batch và Biến thể tăng tốc (B3.1–B3.2)')
    df_b31 = pd.read_csv(os.path.join(tab_dir, 'b31_gd_sgd_minibatch.csv'))
    b31_rows = [
        [str(r['Phuong_phap']), fmt_vn(r['lr'], 4), f"{int(r['So_cap_nhat']):,}".replace(',', '.'),
         fmt_vn(r['Thoi_gian_s'], 2), fmt_vn(r['Loss_cuoi_train'], 4), fmt_vn(r['AP_val'], 4)]
        for _, r in df_b31.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Phương pháp (Hồi quy Logistic BCE + L2)', 'η', 'Số cập nhật', 'Thời gian (s)', 'Loss Train cuối', 'AP trên Val'],
        rows=b31_rows,
        caption='<b>Bảng 4.1:</b> Đánh đổi tốc độ hội tụ và độ ổn định giữa Batch GD, Mini-batch GD và SGD (B3.1)',
        col_widths_cm=[4.5, 1.7, 2.4, 2.2, 2.7, 2.5]
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_b31_gd_sgd_minibatch.png'),
        '<b>Hình 4.1:</b> Quỹ đạo hàm mất mát của Batch GD, Mini-batch GD (B=2048) và SGD (B=1) theo epoch và số bước cập nhật.',
        width_cm=13.5
    )
    add_p(
        doc,
        '<b>Nhận xét Bảng 4.1 & Hình 4.1:</b> Trên cùng bài toán Hồi quy Logistic BCE trọng số lớp + L<sub>2</sub> (2.2)–(2.3), Batch GD thực hiện chỉ <b>15 bước</b> trong 15 epoch '
        'nên loss mới giảm chậm tới <b>0,3416</b> nhưng hướng cập nhật đúng gradient toàn cục nên đạt <b>AP_val = 0,7747</b>. Trái lại, SGD (B = 1) thực hiện 510.705 bước trong 11,88s nên đồ thị (Hình 4.1b) dao động nhiễu cao quanh vùng đáy '
        '(nảy từ 0,15 lên 0,175 quanh bước 390.000) vì mỗi ca dương tính mang trọng số c<sub>1</sub> ≈ 249 tạo xung gradient đột biến, làm AP_val tụt xuống <b>0,4917</b>. Giải pháp <b>Mini-batch GD xáo trộn ngẫu nhiên (B = 2048)</b> '
        'giảm mạnh nhiễu từng bước để hội tụ mượt xuống Loss = <b>0,1403</b> sau 1.260 bước (1,41s), đạt <b>AP_val = 0,6094</b> — tuy ổn định hơn SGD nhưng vẫn chịu phương sai giữa các lô ngẫu nhiên dưới trọng số c<sub>1</sub> ≈ 249 so với hướng chính xác của Batch GD.',
        indent=0.75
    )
    add_code_block(
        doc,
        'Đoạn mã 4.1: Tính gradient BCE trọng số lớp + L2 không phạt bias (src/optim_linear.py)',
        [
            'def bce_weighted_grad(w, X_tilde, y, lam, cw):',
            '    z = np.clip(X_tilde @ w, -500.0, 500.0)',
            '    y_hat = 1.0 / (1.0 + np.exp(-z))',
            '    sw = np.where(y == 1, cw[1], cw[0])',
            '    reg = lam * np.r_[w[:-1], 0.0]  # Không phạt thành phần bias cuối',
            '    return (X_tilde.T @ (sw * (y_hat - y))) / len(y) + reg',
        ]
    )

    df_b32 = pd.read_csv(os.path.join(tab_dir, 'b32_gd_variants.csv'))
    b32_rows = [
        [str(r['Phuong_phap']).replace('.', ','), f"{int(r['So_cap_nhat_dat_0.25'])}",
         fmt_vn(r['Loss_sau_300_buoc'], 4), fmt_vn(r['AP_val'], 4)]
        for _, r in df_b32.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Biến thể tối ưu (cùng w̃₀, η=0,05)', 'Số bước đạt J ≤ 0,25', 'Loss sau 300 bước', 'AP trên Val'],
        rows=b32_rows,
        caption='<b>Bảng 4.2:</b> Tăng tốc hội tụ nhờ Momentum, Nesterov NAG và Adam trên cùng điểm khởi tạo (B3.2)',
        col_widths_cm=[5.6, 3.6, 3.6, 3.2]
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_b32_gd_momentum_adam.png'),
        '<b>Hình 4.2:</b> Đường cong mất mát qua 300 bước cập nhật: Momentum, Nesterov NAG và Adam vượt trội Batch GD (~5,8×).',
        width_cm=13.2
    )
    add_p(
        doc,
        '<b>Phân tích so sánh Nesterov NAG & Adam vs Momentum (Bảng 4.2, Hình 4.2 – Bonus):</b> Cùng khởi tạo w̃<sub>0</sub> và cùng η = 0,05, Batch GD thường cần tới <b>105 bước</b> mới đưa J ≤ 0,25 '
        '(kết thúc 300 bước ở 0,1785; AP_val = 0,7108). Nhờ quán tính γ = 0,9 triệt tiêu thành phần dao động vuông góc thung lũng Hessian, cả <b>Momentum</b> và <b>Nesterov NAG</b> đều đạt mốc 0,25 chỉ sau '
        '<b>18 cập nhật</b> (nhanh gấp <b>5,8×</b>) và cùng nâng AP_val lên <b>0,7732</b>; trong đó NAG giữ loss cuối thấp hơn nhẹ (0,1368 vs 0,1371) nhờ ước lượng gradient tại vị trí nhìn trước w̃ − γv '
        'giúp hãm vọt lố. Riêng <b>Adam tự cài</b> đạt mức mất mát tối ưu nhanh nhất trong 300 bước (<b>0,1337</b>, qua mốc 0,25 tại bước 19) nhờ chia bước nhảy cho căn mô-men bậc 2 từng tọa độ; tuy nhiên tại mức '
        'bước lớn η = 0,05 cố định và ngắt đúng 300 bước, các trục có phương sai nhỏ vẫn bị bước nhảy chuẩn hóa khá mạnh làm lệch nhẹ hướng phân lớp cuối (AP_val = 0,7132), trước khi đạt nghiệm chuẩn xác <b>0,7671</b> '
        'khi chạy đủ điều kiện dừng <code>tol = 10⁻⁷</code> ở Mục 4.2.',
        indent=0.75
    )

    add_h2(doc, '4.2. Tốc độ học η, chuẩn hóa z-score, Kiểm tra Gradient & Đối chứng sklearn (B3.3–B3.4)')
    df_b33 = pd.read_csv(os.path.join(tab_dir, 'b33_lr_experiment.csv'))
    b33_rows = [
        [fmt_vn(r['eta'], 3), str(r['Chuan_hoa']), fmt_vn(r['Loss_cuoi'], 4),
         fmt_vn(r['AP_val'], 4), str(r['Hien_tuong']), str(r['Kappa_H']).replace('.', ',')]
        for _, r in df_b33.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['η', 'Chuẩn hóa', 'Loss cuối', 'AP Val', 'Hiện tượng quan sát', 'Số điều kiện κ_H'],
        rows=b33_rows,
        caption='<b>Bảng 4.3:</b> Thực nghiệm 5 mức η theo thang log × chuẩn hóa z-score gắn với số điều kiện Hessian (B3.3)',
        col_widths_cm=[1.5, 2.3, 2.0, 1.9, 5.5, 2.8], font_size=9.5
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_b33_lr_zscore.png'),
        '<b>Hình 4.3:</b> Đường mất mát minh họa mất ổn định trên dữ liệu thô (κ_H = 7,27×10⁵) vs hội tụ mượt sau z-score (κ_H = 5.177,9).',
        width_cm=13.2
    )
    add_p(
        doc,
        '<b>Giải thích bằng độ cong Hessian [3, ch. 9] (Bảng 4.3, Hình 4.3):</b> Trên dữ liệu chưa chuẩn hóa, biên độ khổng lồ của <code>Amount</code> kéo trị riêng lớn nhất λ<sub>max</sub>(<b>H</b>) '
        'tăng vọt và đẩy số điều kiện lên <b>κ<sub>H</sub> = 7,27×10<sup>5</sup></b>. Vì điều kiện ổn định bước nhảy của [3, ch. 9] đòi hỏi η < 2 / λ<sub>max</sub>, ngay tại η = 0,01 đường mất mát thô (Hình 4.3) '
        'đã bật nảy hỗn loạn giữa 0,5 và >5,0 suốt 80 bước khiến xếp hạng sụp đổ hoàn toàn (AP_val = <b>0,0016</b>). Sau khi chuẩn hóa z-score ở Chương 1, κ<sub>H</sub> giảm <b>140 lần</b> xuống '
        '<b>5.177,90</b>: η = 0,001 hội tụ rất chậm (Loss = 0,4554; AP = 0,7508), η = 0,01 và 0,1 hội tụ mượt tối ưu (Loss = 0,3751 và 0,2169; AP = <b>0,7786 / 0,7638</b>), η = 1,0 bắt đầu dao động quanh đáy (AP tụt về 0,7338), và η = 10,0 vọt lố phân kỳ '
        'cục bộ ban đầu kéo tụt AP xuống 0,6842.',
        indent=0.75
    )

    df_gc = pd.read_csv(os.path.join(tab_dir, 'b34_grad_check.csv'))
    df_sk = pd.read_csv(os.path.join(tab_dir, 'b34_sklearn_compare.csv'))
    sk_rows = [
        [str(r['Mo_hinh']), fmt_vn(r['AP_val'], 4), fmt_vn(r['C_tuong_duong'], 4),
         fmt_vn(r['Chenh_AP'], 4), fmt_vn(r['Max_diff_w'], 3)]
        for _, r in df_sk.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Mô hình Hồi quy Logistic (cùng trọng số lớp)', 'AP trên Val', 'C = 1/(n·λ₂)', 'Chênh lệch AP', 'Max |Δw|'],
        rows=sk_rows,
        caption='<b>Bảng 4.4:</b> Đối chứng AdamGD tự cài đặt vs sklearn LogisticRegression (B3.4)',
        col_widths_cm=[6.2, 2.4, 2.5, 2.5, 2.4], font_size=9.5
    )
    r_gc = df_gc.iloc[0]
    add_p(
        doc,
        f"<b>Kiểm chứng tính đúng (B3.4):</b> Sai phân hữu hạn trung tâm trên toàn bộ {int(r_gc['So_tham_so_kiem_tra'])} tham số (W và b) của <code>optim_linear.py</code> cho sai số tương đối "
        f"<b>{str(r_gc['Sai_so_tuong_doi']).replace('.', ',')}</b> ≤ 10<sup>−6</sup> (tuyệt đối cực đại <b>{str(r_gc['Sai_so_tuyet_doi_max']).replace('.', ',')}</b>). "
        f"Khi quy đổi đúng hệ số phạt không phạt bias C = 1/(n·λ<sub>2</sub>) = 0,0587 trên tập Train (n = 170.235), nghiệm <code>AdamGD</code> tự cài đặt và <code>sklearn LogisticRegression (L-BFGS)</code> "
        f"(Bảng 4.4) cho AP_val gần như trùng khít (<b>0,7671 vs 0,7686</b>, độ chênh <b>0,0016 ≤ 0,005</b>).",
        indent=0.75
    )

    add_h2(doc, '4.3. Perceptron (PLA), Pocket, Khả tách LP và Bất biến η (B4.1–B4.3)')
    df_lp = pd.read_csv(os.path.join(tab_dir, 'b42_linear_separability.csv'))
    r_lp = df_lp.iloc[0]
    add_p(
        doc,
        f"Mã nguồn <code>src/perceptron.py</code> cài đặt PLA và Pocket theo đúng quy ước Đề bài (B4.1): nhãn <code>y ∈ {{−1, +1}}</code> (+1 = gian lận), véc-tơ mở rộng <code>x̃ = (x, 1)</code>, "
        f"khởi tạo <code>w̃₀ = 0</code>, mẫu có <code>y·(w̃ᵀx̃) ≤ 0</code> bị tính là sai (bao gồm cả điểm nằm đúng trên siêu phẳng <code>g = 0</code>). Giải bài toán quy hoạch tuyến tính khả thi <b>[3, §8.6.1]</b> "
        f"bằng <code>scipy.optimize.linprog</code> (HiGHS) trên <b>{int(r_lp['n_checked']):,}</b>".replace(',', '.')
        + f" mẫu (tất cả <b>{int(r_lp['n_pos'])}</b> ca gian lận và <b>{int(r_lp['n_neg']):,}</b>".replace(',', '.')
        + " ca hợp lệ) trả về trạng thái <code>separable = False</code> (mã 2 – <i>Infeasible</i>), kết luận định lượng rằng dữ liệu <b>không khả tách tuyến tính</b>.",
        indent=0.75
    )

    df_b43 = pd.read_csv(os.path.join(tab_dir, 'b43_perceptron_multiseed.csv'))
    b43_rows = [
        [str(r['Thuat_toan']), str(r['Loi_train_TB_SD']).replace('.', ','),
         str(r['Loi_val_TB_SD']).replace('.', ','), str(r['AP_val_TB_SD']).replace('.', ',')]
        for _, r in df_b43.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Thuật toán / Thiết lập', 'Số lỗi Train (TB ± SD)', 'Số lỗi Val (TB ± SD)', 'AP trên Val (TB ± SD)'],
        rows=b43_rows,
        caption='<b>Bảng 4.5:</b> Thực nghiệm PLA và Pocket qua 5 hạt giống (SEED 2037–2041), chuẩn hóa & thứ tự duyệt (B4.3)',
        col_widths_cm=[5.6, 3.5, 3.5, 3.4]
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_b43_pla_pocket_errors.png'),
        '<b>Hình 4.4:</b> (a) PLA dao động hỗn loạn 128–343 lỗi; (b) Pocket giữ ổn định nghiệm ít lỗi nhất trong túi (tối thiểu 126 lỗi).',
        width_cm=13.5
    )
    add_code_block(
        doc,
        'Đoạn mã 4.2: Cơ chế giữ nghiệm ít lỗi nhất trong túi của thuật toán Pocket (src/perceptron.py)',
        [
            'for step in range(self.max_iter):',
            '    margins = y_pm1 * (X_tilde @ self.w_)',
            '    mis_mask = margins[order] <= 0.0',
            '    if not np.any(mis_mask): break',
            '    i = int(order[np.argmax(mis_mask)])',
            '    self.w_ = self.w_ + self.eta * y_pm1[i] * X_tilde[i]',
            '    n_err = count_errors(self.w_, X_tilde, y_pm1)',
            '    if n_err < self.best_errors_:',
            '        self.best_errors_, self.w_best_ = n_err, self.w_.copy()',
        ]
    )
    add_p(
        doc,
        '<b>Giải thích vì sao số lỗi PLA bị lớp đa số chi phối và cơ chế cứu nghiệm của Pocket (Bảng 4.5, Hình 4.4):</b> Trong tập Train có tới 99,80% mẫu là lớp âm (−1), '
        'nên chỉ cần một vài cập nhật cuối epoch đi qua cụm giao dịch hợp lệ nằm sát vùng ranh giới cũng lập tức đẩy siêu phẳng ra khỏi vùng gian lận nhằm sửa các điểm −1 vừa gặp — kết quả là một mô hình đoán '
        'thiên lệch về lớp đa số vẫn giữ tổng số lỗi <code>E_in</code> nhỏ nhưng làm bỏ lọt ca gian lận và kéo AP_val của PLA xáo trộn dao động mạnh (<b>0,5953 ± 0,2100</b>, lỗi Train 236,8 ± 94,0). '
        'Nếu bỏ chuẩn hóa z-score, thành phần <code>Amount</code> có biên độ lớn bẻ lệch vector w̃ một cách bất thường. Nhờ thuật toán <b>Pocket</b> (Đoạn mã 4.2) kiểm tra sai số toàn cục sau mỗi cập nhật '
        'và chỉ giữ lại trong túi nghiệm nào thực sự hạ <code>E_in</code> xuống thấp hơn kỷ lục trước, sai số Val ổn định ở <b>25,4 ± 4,5</b> và AP_val tăng vọt lên <b>0,7050 ± 0,0200</b> (SD giảm 10,5 lần).',
        indent=0.75
    )

    df_inv = pd.read_csv(os.path.join(tab_dir, 'b43_invariance_lr.csv'))
    inv_rows = [
        [str(r['Khoi_tao']).replace('w̃_0', 'w̃₀'), str(r['Cac_gia_tri_eta']).replace('.', ','), str(r['Loi_cuoi']),
         str(r['Max_sai_khac_huong_w']).replace('.', ','), str(r['Ket_luan'])]
        for _, r in df_inv.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Khởi tạo w̃₀', 'Tập giá trị η thử nghiệm', 'Số lỗi cuối', 'Max sai lệch hướng w̃', 'Kết luận'],
        rows=inv_rows,
        caption='<b>Bảng 4.6:</b> Kiểm chứng tính bất biến hướng nghiệm theo η khi w̃₀ = 0 trên mẫu phân tầng n=5.000 (B4.3)',
        col_widths_cm=[3.6, 3.2, 2.5, 3.0, 3.7], font_size=9.5
    )
    add_p(
        doc,
        '<b>Kiểm chứng bất biến theo η (Bảng 4.6):</b> Khi khởi tạo w̃<sub>0</sub> = 0, hướng siêu phẳng chuẩn hóa giữ sai khác cực đại chỉ <b>3,46×10<sup>−15</sup></b> '
        'và số lỗi cuối bằng nhau (53 lỗi) trên cả bốn mức η ∈ {0,01; 0,1; 1,0; 5,0}; trái lại, khi khởi tạo ngẫu nhiên w̃<sub>0</sub> ≠ 0, tính bất biến bị phá vỡ (sai lệch hướng 0,5029).',
        indent=0.75
    )

    add_h2(doc, '4.4. So sánh Perceptron, Hồi quy Logistic và MLP qua biên quyết định 2D (B4.4)')
    df_b44 = pd.read_csv(os.path.join(tab_dir, 'b44_linear_vs_mlp_val.csv'))
    b44_rows = [
        [str(r['Mo_hinh']), fmt_vn(r['AP_val'], 4), fmt_vn(r['ROC_AUC_val'], 4)]
        for _, r in df_b44.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Mô hình (cùng tập Val 34 đặc trưng)', 'AP trên Val', 'ROC-AUC trên Val'],
        rows=b44_rows,
        caption='<b>Bảng 4.7:</b> Đối chiếu Perceptron (PLA, Pocket), Logistic (B3) và MLP (B5) trên cùng tập kiểm định Val (B4.4)',
        col_widths_cm=[7.4, 4.3, 4.3]
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_b44_decision_boundary_2d.png'),
        '<b>Hình 4.5:</b> Vùng quyết định 2D trên mặt phẳng (V17, V14) của Pocket 2D, Logistic 2D và MLP 2-16-8-1.',
        width_cm=13.6
    )
    add_p(
        doc,
        '<b>Giải thích khác biệt qua hàm mất mát J<sub>P</sub> và liên hệ bài toán XOR (Bảng 4.7, Hình 4.5):</b> Mặc dù Pocket 2D, Logistic 2D (<b>Hình 4.5</b>) đều chỉ dựng được một siêu phẳng thẳng, '
        'Hồi quy Logistic vẫn vượt xa Perceptron trên tập Val (AP_val = <b>0,7526</b> so với 0,4367 của PLA và 0,6996 của Pocket). Nguyên nhân toán học nằm ở hàm mất mát: hàm Perceptron '
        '<code>J_P(w̃) = ∑ max(0, −y·w̃ᵀx̃)</code> hoàn toàn bằng 0 đối với mọi điểm đã phân đúng cho dù nằm sát ranh giới (chỉ còn 0,001 đơn vị), nên siêu phẳng dừng lại ngay khi hết lỗi cục bộ mà '
        'không cố mở rộng lề an toàn hay hiệu chỉnh xác suất; ngược lại, BCE trơn tiếp tục đẩy các điểm đúng ra xa biên nhằm tăng độ tự tin xác suất. Tuy nhiên, khi các điểm gian lận trên mặt phẳng '
        '<code>(V17, V14)</code> (Hình 4.5) tách thành nhiều cụm phi lồi rời rạc — tương tự cấu trúc phi khả tách tuyến tính của <b>bài toán XOR kinh điển [1, tr. 115–119]</b> khi đám mây hợp lệ xen giữa '
        'cụm gian lận góc dưới-trái và dải gian lận bên phải (V17 ∈ [+4, +7], V14 ∈ [−8, −5]) — mọi mô hình tuyến tính một siêu phẳng đều bất lực hoàn toàn, đòi hỏi kiến trúc nhiều tầng phi tuyến <b>MLP</b> '
        'để uốn cong vùng quyết định bao quanh đúng hình dạng phân bố thực.',
        indent=0.75
    )

    # =========================================================================
    # CHƯƠNG 5. MẠNG NEURAL NHIỀU LỚP (KHỐI B5)
    # =========================================================================
    add_chapter_heading(doc, 'CHƯƠNG 5. MẠNG NEURAL NHIỀU LỚP', page_break=True)

    add_h2(doc, '5.1. Cài đặt MLP bằng NumPy & Kiểm tra Gradient toàn bộ tham số (B5.1–B5.2)')
    add_p(
        doc,
        'Lớp <code>MLPNumPy</code> trong <code>src/mlp.py</code> tự cài đặt hoàn chỉnh theo Slide & giáo trình [1, tr. 115–146; 2, tr. 214–232]: lan truyền thuận dạng lô ma trận, '
        'hàm kích hoạt ẩn ReLU / Tanh / Sigmoid, tầng ra Sigmoid kết hợp hàm mất mát BCE có trọng số lớp + điều chuẩn L<sub>2</sub> (không phạt bias), lan truyền ngược bốn bước BP1–BP4 (Đoạn mã 5.1) '
        'và mini-batch phân tầng (hàm <code>_stratified_batches</code>) bảo đảm mọi lô đều có đủ cả giao dịch gian lận lẫn hợp lệ nhằm tránh gradient bằng 0 trên lô thuần âm.',
        indent=0.75
    )
    add_code_block(
        doc,
        'Đoạn mã 5.1: Lan truyền ngược BP1–BP4 dạng ma trận trong MLPNumPy (src/mlp.py)',
        [
            'dZ = (sw * (cache[f"A{L}"] - y)) / n             # BP1: BCE + class weight',
            'for l in range(L, 0, -1):',
            '    grads[f"W{l}"] = cache[f"A{l-1}"].T @ dZ + self.lam * p[f"W{l}"]',
            '    grads[f"b{l}"] = np.sum(dZ, axis=0, keepdims=True)',
            '    if l > 1:',
            '        dA = dZ @ p[f"W{l}"].T',
            '        if f"D{l-1}" in cache: dA *= cache[f"D{l-1}"]',
            '        a_u = _act_forward(cache[f"Z{l-1}"], act)',
            '        dZ = dA * _act_backward(cache[f"Z{l-1}"], a_u, act)',
        ],
        font_size=8.4
    )

    df_mlp_gc = pd.read_csv(os.path.join(tab_dir, 'b52_mlp_grad_check.csv'))
    mgc_rows = [
        [str(r['Kien_truc']), str(r['Kich_hoat']), str(r['Tham_so']), str(r['Kich_thuoc']),
         str(r['Sai_so_tuong_doi']).replace('.', ','), 'Đạt' if bool(r['Dat_1e_6']) else 'Không']
        for _, r in df_mlp_gc.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Kiến trúc', 'Kích hoạt', 'Tham số', 'Kích thước', 'Sai số tương đối', 'Đạt ≤ 10⁻⁶'],
        rows=mgc_rows,
        caption='<b>Bảng 5.1:</b> Kiểm chứng Gradient sai phân trung tâm toàn bộ tham số (W, b) trên hai kiến trúc MLP (B5.2)',
        col_widths_cm=[2.8, 2.2, 2.0, 2.5, 3.8, 2.7], font_size=9.5
    )
    add_p(
        doc,
        '<b>Nhận xét Bảng 5.1:</b> Toàn bộ 10 ma trận trọng số và véc-tơ bias thuộc cả kiến trúc nông <code>6-4-1 (tanh)</code> lẫn kiến trúc 2 tầng ẩn <code>6-5-3-1 (sigmoid)</code> đều có sai số tương đối '
        'nằm trong dải <b>2,29×10<sup>−12</sup> đến 2,80×10<sup>−9</sup></b> (nhỏ hơn ngưỡng kiểm chuẩn 10<sup>−6</sup> từ 350 đến 430.000 lần), chứng minh tính đúng tuyệt đối của bốn phương trình BP1–BP4.',
        indent=0.75
    )

    add_h2(doc, '5.2. Khảo sát kiến trúc, khởi tạo trọng số và định lượng biến mất Gradient (B5.3)')
    df_arch = pd.read_csv(os.path.join(tab_dir, 'b53_mlp_arch_init.csv'))
    arch_rows = [
        [str(r['Cau_hinh']).replace('.', ','), str(r['Kien_truc']), str(r['Kich_hoat']),
         str(r['Khoi_tao']), f"{int(r['Epoch_dung'])}", fmt_vn(r['AP_val'], 4)]
        for _, r in df_arch.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Cấu hình thí nghiệm', 'Kiến trúc', 'Kích hoạt', 'Khởi tạo', 'Epoch dừng', 'AP trên Val'],
        rows=arch_rows,
        caption='<b>Bảng 5.2:</b> Kết quả thực nghiệm 9 cấu hình độ rộng/sâu, khởi tạo trọng số và hàm kích hoạt trên Val (B5.3)',
        col_widths_cm=[5.2, 3.4, 2.0, 1.9, 1.8, 1.7], font_size=9.5
    )

    df_van = pd.read_csv(os.path.join(tab_dir, 'b53_vanishing_grad.csv'))
    van_rows = [
        [str(r['Kich_hoat_Khoi_tao']), fmt_vn(r['Norm_W1'], 5), fmt_vn(r['Norm_W3'], 5),
         fmt_vn(r['Norm_W5'], 4), fmt_vn(r['Norm_W6_ra'], 4), fmt_vn(r['Ti_le_W6_chia_W1'], 1) + '×']
        for _, r in df_van.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Kích hoạt (Khởi tạo)', '‖∇W₁‖ (tầng đầu)', '‖∇W₃‖', '‖∇W₅‖', '‖∇W₆‖ (tầng ra)', 'Tỉ lệ ‖∇W₆‖ / ‖∇W₁‖'],
        rows=van_rows,
        caption='<b>Bảng 5.3:</b> Bằng chứng định lượng hiện tượng biến mất gradient qua mạng sâu 5 tầng ẩn [64×4, 32] (B5.3)',
        col_widths_cm=[3.4, 2.7, 2.3, 2.3, 2.6, 2.7], font_size=9.5
    )
    add_p(
        doc,
        '<b>Phân tích đối xứng khởi tạo & biến mất gradient (Bảng 5.2 & 5.3):</b> (1) Khi khởi tạo toàn bằng <b>0 (Zeros)</b>, mọi trọng số W<sup>(l)</sup> = 0 khóa chết hoàn toàn đường truyền sai số '
        'từ tầng ra ngược về các tầng ẩn (δ<sup>(l)</sup> = 0), khiến mạng kẹt cứng ở mức đoán ngẫu nhiên <b>AP_val = 0,0010</b>; (2) Với khởi tạo <b>Hằng số 0,1</b>, do mọi hàng ma trận W<sup>(l)</sup> giống hệt nhau '
        'nên tất cả 64 nơ-ron trong cùng tầng nhận tín hiệu và đạo hàm giống nhau y đúc (hiện tượng <i>đối xứng nơ-ron sụp bậc rank-1</i>): mạng tuy vẫn học được dạng gần giống phép chiếu 1 chiều dương trên ReLU '
        'nhưng mất năng lực biểu diễn đa hướng nên AP_val tụt về <b>0,7475</b> dù tăng đến epoch 18; (3) Trên mạng 5 tầng ẩn (Bảng 5.3), <b>Sigmoid (Xavier)</b> bị co dồn bởi tích lũy đạo hàm σ\' ≤ 0,25 và trạng thái bão hòa '
        'làm chuẩn Frobenius gradient suy giảm <b>670,2 lần</b> từ ‖∇W<sub>6</sub>‖ = 2,2431 xuống còn ‖∇W<sub>1</sub>‖ = 0,00335, trong khi <b>ReLU (He)</b> duy trì gradient khỏe xuyên suốt (2,6697 ở W<sub>1</sub>, tỉ lệ chỉ 2,6×). '
        'Với dữ liệu bảng 34 chiều, mạng 2 tầng ẩn <b>[64, 32]</b> đạt điểm cân bằng tối ưu giữa sức chứa và tránh quá khớp (cấu hình 2 tầng ẩn [64, 32] Sigmoid Xavier tuy đạt 0,7770 tại Val hẹp nhưng không bền vững khi xếp sâu hoặc gặp miền bão hòa).',
        indent=0.75
    )

    add_h2(doc, '5.3. Tối ưu, chính quy hóa (L2, Early Stopping, Dropout) và Đối chứng sklearn (B5.4–B5.5)')
    df_opt = pd.read_csv(os.path.join(tab_dir, 'b54_b55_mlp_opt_sklearn.csv'))
    opt_rows = [
        [str(r['Bo_toi_uu']), fmt_vn(r['lr'], 3), f"{int(r['Epoch_dung'])}",
         fmt_vn(r['Loss_train'], 4), fmt_vn(r['Loss_val'], 4), fmt_vn(r['AP_val'], 4)]
        for _, r in df_opt.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Bộ tối ưu / Đối chứng', 'lr', 'Epoch dừng', 'Loss Train', 'Loss Val', 'AP trên Val'],
        rows=opt_rows,
        caption='<b>Bảng 5.4:</b> So sánh Mini-batch SGD, Momentum, Adam tự cài và đối chứng sklearn MLPClassifier (B5.4–B5.5)',
        col_widths_cm=[5.0, 1.8, 2.2, 2.3, 2.3, 2.4], font_size=9.5
    )

    df_reg = pd.read_csv(os.path.join(tab_dir, 'b54_mlp_reg_ablation.csv'))
    reg_rows = [
        [str(r['Cau_hinh_chinh_quy_hoa']), f"{int(r['Epoch'])}", fmt_vn(r['Loss_train'], 4),
         fmt_vn(r['Loss_val'], 4), fmt_vn(r['AP_train'], 4), fmt_vn(r['AP_val'], 4), str(r['Chan_doan'])]
        for _, r in df_reg.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Cấu hình chính quy hóa (Val)', 'Epoch', 'Loss Train', 'Loss Val', 'AP Train', 'AP Val', 'Chẩn đoán'],
        rows=reg_rows,
        caption='<b>Bảng 5.5:</b> Tách phần L2, Dừng sớm & Dropout 0,2 và chẩn đoán quá khớp / thiếu khớp trên Val (B5.4)',
        col_widths_cm=[4.8, 1.3, 2.0, 2.0, 1.9, 1.9, 2.1], font_size=9.5
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_b54_mlp_learning_curve.png'),
        '<b>Hình 5.1:</b> Đường cong học theo (a) bộ tối ưu Mini-batch SGD/Momentum/Adam và (b) chẩn đoán quá khớp/thiếu khớp MLP.',
        width_cm=13.6
    )
    add_p(
        doc,
        '<b>Phân tích Bảng 5.4–5.5 & Hình 5.1 (chọn siêu tham số hoàn toàn trên Val):</b> Trên <b>Hình 5.1a</b>, Mini-batch SGD thông thường giảm mất mát chậm và chỉ đạt AP_val = <b>0,7144</b> ở epoch 16, '
        'trong khi Momentum (γ = 0,9) và Adam tự cài lần lượt đạt <b>0,7635</b> và <b>0,7586</b> nhanh chóng tại epoch 11–12. Trên <b>Hình 5.1b</b> và Bảng 5.5, khi tắt hoàn toàn chính quy hóa (không L<sub>2</sub>, không dừng sớm), '
        'mạng ghi nhớ tập Train đến AP_train = <b>0,9099</b> nhưng Loss Val uốn ngược tăng lên <b>0,0728</b> và AP_val tụt về 0,7364 (<i>quá khớp rõ rệt</i>). Ngược lại, phạt quá mạnh λ<sub>2</sub> = 0,1 ép các ma trận trọng số sát 0, '
        'khiến tổng Loss cả Train lẫn Val kẹt cao ở mức <b>0,2381 / 0,2103</b> (gấp 5× ngưỡng chuẩn — <i>thiếu khớp</i>). Cấu hình phối hợp <b>L<sub>2</sub> = 10<sup>−4</sup> + Dropout 0,2 + Dừng sớm theo AP_val</b> '
        'thu được AP_val cao nhất là <b>0,7746</b> (cũng thử một biến thể đối chứng công bằng không trọng số lớp đạt AP_val = <b>0,7705</b>).',
        indent=0.75
    )
    add_p(
        doc,
        '<b>Giải thích chênh lệch khi đối chứng thư viện (B5.5):</b> Với cùng kiến trúc [34, 64, 32, 1], kích hoạt ReLU, bộ tối ưu Adam (lr = 0,001), phạt L<sub>2</sub> và không dùng trọng số lớp, '
        '<code>MLPNumPy</code> tự cài đặt đạt <b>AP_val = 0,7705</b> (tại epoch 20), nhỉnh hơn +0,0168 điểm so với <code>sklearn.neural_network.MLPClassifier</code> (<b>0,7537</b> tại epoch 24). Nguyên nhân chênh lệch nằm ở ba khác biệt cài đặt lõi: '
        '(1) <code>MLPNumPy</code> dùng <i>mini-batch phân tầng</i> giúp mọi lô luôn có ca gian lận ổn định gradient, trong khi <code>MLPClassifier</code> xáo trộn đều ngẫu nhiên dễ tạo nhiều lô 0 ca dương tính; '
        '(2) <code>MLPNumPy</code> dùng khởi tạo chuẩn Gaussian Xavier (từ <code>init="xavier"</code> trong <code>src/mlp.py</code>, trong khi mô hình chính dùng He) vs phân phối đều Glorot của sklearn; và (3) cơ chế dừng sớm của nhóm bám trực tiếp chỉ số xếp hạng <code>AP_val</code> trên tập kiểm định ngoài, còn sklearn chỉ theo dõi nội bộ BCE loss.',
        indent=0.75
    )

    # =========================================================================
    # CHƯƠNG 6. ĐÁNH GIÁ TỔNG HỢP VÀ YÊU CẦU RIÊNG CỦA ĐỀ (KHỐI B8 & B9)
    # =========================================================================
    add_chapter_heading(doc, 'CHƯƠNG 6. ĐÁNH GIÁ TỔNG HỢP VÀ YÊU CẦU RIÊNG CỦA ĐỀ', page_break=True)

    add_h2(doc, '6.1. Bảng tổng hợp kiểm thử Test (mở một lần), R1 và Kiểm định ghép cặp (B9.1, R1)')
    df_sum = pd.read_csv(os.path.join(tab_dir, 'b91_test_summary.csv'))
    sum_rows = [
        [str(r['Mo_hinh']), fmt_vn(r['AP_test'], 4), _fmt_ci_vn(r['CI_95']), fmt_vn(r['ROC_AUC'], 4),
         fmt_vn(r['P_0.1%'], 4), fmt_vn(r['R_0.1%'], 4), fmt_vn(r['P_0.5%'], 4), fmt_vn(r['R_0.5%'], 4),
         fmt_vn(r['P_1%'], 4), fmt_vn(r['R_1%'], 4)]
        for _, r in df_sum.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Mô hình (trên Test mở 1 lần)', 'AP Test', 'CI 95% (Boot)', 'ROC-AUC', 'P@0,1%', 'R@0,1%', 'P@0,5%', 'R@0,5%', 'P@1%', 'R@1%'],
        rows=sum_rows,
        caption='<b>Bảng 6.1:</b> Bảng đối chiếu tổng hợp 8 mô hình (kèm mô hình cơ sở) trên tập Test (56.746 giao dịch, 74 ca gian lận)',
        col_widths_cm=[3.6, 1.3, 2.5, 1.4, 1.2, 1.2, 1.2, 1.2, 1.2, 1.2], font_size=8.3
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_r1_pr_roc.png'),
        '<b>Hình 6.1:</b> Đường cong Precision–Recall và đường cong ROC trên tập Test cho đầy đủ các mô hình (bao gồm PLA, PCA SPE và PCA T²).',
        width_cm=13.6
    )
    add_p(
        doc,
        '<b>Phân tích R1 & Giải thích vì sao ROC-AUC rất cao trong khi AP có thể rất thấp:</b> Trên tập Test, <b>MLP NumPy [64, 32]</b> đứng đầu với <b>AP = 0,8030</b> (95% CI: [0,7163; 0,8775]), '
        'cao hơn +0,0290 so với Logistic đủ đặc trưng mới (<b>0,7740</b>) và +0,0637 so với Logistic biến gốc (<b>0,7393</b>). Tại ngưỡng nhân lực khắt khe <b>0,1%</b> (~56 cảnh báo), Logistic mới và Pocket đạt '
        '<b>Precision = 91,07%</b> (~51/56 cảnh báo trúng gian lận thật); mở rộng lên <b>0,5%</b> (~283 cảnh báo), cả MLP và Logistic đều đạt <b>Recall = 85,14%</b> (bắt 63/74 ca với Precision = 22,26%). '
        'Đặc biệt, quan sát <b>Hình 6.1</b> và Bảng 6.1 làm sáng tỏ nghịch lý R1: mẫu số của trục hoành ROC là <b>FPR = FP / N<sub>0</sub></b> với N<sub>0</sub> = 56.672 giao dịch hợp lệ, trong khi mẫu số của Precision là '
        '<b>TP + FP</b> với chỉ N<sub>1</sub> = 74 ca gian lận. Bằng chứng cực đoan nhất là mô hình không giám sát <b>PCA T² (k = 30)</b>: mặc dù đạt <b>ROC-AUC = 0,9438</b> (thậm chí cao hơn cả Pocket 0,8571 và PCA SPE 0,9194), '
        'chỉ số <b>AP của T² lao dốc còn 0,0271</b> (Precision@1% chỉ đạt 4,06%), bởi vì 500–1.500 giao dịch hợp lệ giá trị lớn nằm xa tâm dọc các trục chính chỉ làm tăng FPR khoảng 1–2,6% trên ROC nhưng áp đảo hoàn toàn vài chục ca gian lận trong thước đo Precision.',
        indent=0.75
    )

    df_pt = pd.read_csv(os.path.join(tab_dir, 'b91_paired_test.csv'))
    rp = df_pt.iloc[0]
    add_styled_table(
        doc,
        headers=['Kiểm định ghép cặp (MLP vs Logistic mới)', 'Thống kê đo được', 'Khoảng tin cậy / Tham số', 'p-value', 'Kết luận ý nghĩa thống kê'],
        rows=[
            ['Paired Bootstrap ΔAP (1.000 lượt)', f"+{fmt_vn(rp['delta_AP_mean'], 4)}",
             f"[{fmt_vn(rp['CI_95_low'], 4)}; {fmt_vn(rp['CI_95_high'], 4)}]", fmt_vn(rp['p_bootstrap'], 4),
             'Xu hướng dương (+0,0279) nhưng chưa có ý nghĩa ở α = 0,05'],
            ['DeLong ΔROC-AUC (chính xác)', fmt_vn(rp['delta_AUC'], 4),
             f"z = {fmt_vn(rp['DeLong_z'], 4)}", fmt_vn(rp['DeLong_p'], 4),
             'Không khác biệt có ý nghĩa trên toàn thang ROC'],
            [f"McNemar (ngưỡng Val-F1: τ_MLP={fmt_vn(rp['tau_MLP_valF1'], 3)}, τ_LR={fmt_vn(rp['tau_LR_valF1'], 3)})",
             f"n01={int(rp['McNemar_n01'])}, n10={int(rp['McNemar_n10'])}",
             f"χ² = {fmt_vn(rp['McNemar_chi2'], 4)}", fmt_vn(rp['McNemar_p'], 4),
             'MLP đúng nhưng Logistic sai nhiều hơn (20 vs 9, p = 0,0633)'],
        ],
        caption='<b>Bảng 6.2:</b> Ba kiểm định thống kê ghép cặp giữa MLP NumPy [64, 32] và Logistic Adam (gốc + mới) trên Test (Bonus)',
        col_widths_cm=[4.8, 2.7, 3.3, 1.6, 3.6], font_size=9.5
    )

    add_p(
        doc,
        '<b>Phân tích kiểm định thống kê ghép cặp (Bảng 6.2):</b> Đối chiếu trực tiếp hai mô hình tốt nhất trên tập Test qua ba kiểm định ghép cặp độc lập '
        'xác nhận xu hướng vượt trội của <code>MLP NumPy [64, 32]</code> về AP (+0,0279) chưa đạt ngưỡng ý nghĩa thống kê α = 0,05 vì số ca dương tính tập Test còn hạn chế (n = 74).',
        indent=0.75
    )

    add_h2(doc, '6.2. Yêu cầu R2: Chọn ngưỡng theo chi phí phụ thuộc số tiền & độ nhạy c')
    df_r2 = pd.read_csv(os.path.join(tab_dir, 'r2_cost_threshold.csv'))
    r2_rows = [
        [f"{int(r['c'])} EUR", str(r['Loai_nguong']).replace('.', ','), str(r['tau']).replace('.', ','),
         f"{int(r['So_canh_bao_test'])}", f"{int(r['TP_test'])}/74", fmt_vn(r['Chi_phi_test_EUR'], 2)]
        for _, r in df_r2.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Phí xử lý c', 'Chiến lược ngưỡng (tối ưu trên Val)', 'Ngưỡng τ', 'Cảnh báo Test', 'TP bắt được', 'Tổng chi phí Test (EUR)'],
        rows=r2_rows,
        caption='<b>Bảng 6.3:</b> Đối chiếu chi phí kiểm thử theo ba ngưỡng τ và quy tắc Bayes [4] ứng với c ∈ {2; 5; 10} EUR (R2)',
        col_widths_cm=[1.7, 4.9, 2.0, 2.3, 2.1, 3.0], font_size=9.5
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_r2_cost_curve.png'),
        '<b>Hình 6.2:</b> Đường chi phí theo ngưỡng τ của MLP trên Val và phân tích độ nhạy chi phí c ∈ {2; 5; 10} EUR.',
        width_cm=13.2
    )
    add_p(
        doc,
        '<b>Phân tích độ nhạy theo c trên Hình 6.2 & Bảng 6.3:</b> (1) Do chi phí mỗi cảnh báo thay đổi đáng kể giữa các mức kiểm tra (từ gửi SMS tự động c = 2 EUR tới nhân viên gọi xác minh c = 10 EUR), '
        'ngưỡng tối ưu chọn trên tập Val cũng dịch chuyển tương ứng trên <b>Hình 6.2</b>: khi phí rẻ (c = 2 EUR), đường cong Val ưu tiên bắt rộng tại τ* = 0,260 (270 cảnh báo trên Test, 63 TP); khi phí đắt (c = 5 và 10 EUR), '
        'ngưỡng thắt chặt nhảy vọt lên <b>τ* = 0,961</b> (gửi chỉ 51 cảnh báo chất lượng cao, giảm tổn thất Test từ 3.752,20 ở τ = 0,5 xuống còn <b>3.570,48 EUR</b> tại c = 10 EUR); '
        '(2) Đặc biệt, <b>Quy tắc Bayes cá thể hóa bằng xác suất đã hiệu chỉnh [4]</b> (chỉ cảnh báo khi p<sub>cal</sub> · Amount<sub>i</sub> > c) đạt tổng chi phí Test thấp nhất tại c = 5 EUR (<b>3.041,70 EUR</b>) và '
        'c = 10 EUR (<b>3.307,73 EUR</b>, tiết kiệm ~263 EUR so với ngưỡng cứng tối ưu nhất) nhờ tự động bỏ qua những ca gian lận thử thẻ 1 EUR có lợi ích cứu vãn nhỏ hơn chi phí điều tra 10 EUR.',
        indent=0.75
    )

    add_h2(doc, '6.3. Yêu cầu R3: Xử lý mất cân bằng, hiệu chỉnh xác suất & đối chiếu bài báo gốc [4]')
    df_r3 = pd.read_csv(os.path.join(tab_dir, 'r3_imbalance_calibration.csv'))
    r3_rows = [
        [str(r['Phuong_phap']).replace('.', ','), fmt_vn(r['AP_val'], 4),
         fmt_vn(r['ROC_AUC_val'], 4), fmt_vn(r['Brier_score_val'], 6)]
        for _, r in df_r3.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Phương pháp xử lý mất cân bằng (cùng mô hình Logistic trên Val)', 'AP Val', 'ROC-AUC Val', 'Brier Score (càng nhỏ càng chuẩn)'],
        rows=r3_rows,
        caption='<b>Bảng 6.4:</b> So sánh 5 phương pháp mất cân bằng và tác động của hiệu chỉnh xác suất Dal Pozzolo [4] (R3)',
        col_widths_cm=[6.4, 2.4, 2.9, 4.3]
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_r3_reliability.png'),
        '<b>Hình 6.3:</b> Biểu đồ độ tin cậy (6 bin đều) trên Val: công thức [4] kéo xác suất Undersampling về sát đường chéo y = x.',
        width_cm=12.6
    )
    add_p(
        doc,
        '<b>Kết luận R3 & Tái lập đối chiếu bài báo gốc Dal Pozzolo et al. [4] (Bảng 6.4, Hình 6.3 – Bonus):</b> Về chất lượng xếp hạng, <b>BCE có trọng số lớp</b> đạt AP_val cao nhất (<b>0,7650</b>) vì giữ lại 100% mẫu hợp lệ, '
        'trong khi Undersampling (β = 0,05), Oversampling ngẫu nhiên (×20) và SMOTE NumPy (×20) đạt AP từ 0,7227 đến 0,7285. Tuy nhiên về <b>độ tin cậy xác suất</b>, trọng số lớp gây hiệu ứng phình xác suất nghiêm trọng '
        '(Brier = <b>0,036531</b>, đường xanh dương trên Hình 6.3 lệch hẳn xuống dưới 0,10 tại bin 0,92). Áp dụng công thức hiệu chỉnh [4] cho Undersampling β = 0,05 giúp <b>bảo toàn nguyên vẹn AP_val = 0,7281</b> '
        'và <b>giảm Brier Score 3,5 lần (từ 0,001955 xuống 0,000562</b>, tốt hơn 65× trọng số lớp), đưa đường độ tin cậy trên <b>Hình 6.3</b> áp sát đường lý tưởng y = x. '
        '<i>Đối chiếu với kết quả trong [4, Mục IV–V, Hình 2 & Bảng I–II]:</i> Nhóm tái lập hoàn toàn đúng định tính kết luận của Dal Pozzolo [4] rằng biến đổi hậu nghiệm (2.15) triệt tiêu độ chệch xác suất mà không làm giảm khả năng xếp hạng AUC/PR; '
        'chênh lệch về giá trị Brier tuyệt đối giữa nhóm (0,000562) và [4] (~0,0010–0,0012 trên tập mô phỏng/đánh giá chéo) đến từ việc nhóm chia cứng theo thời gian (Val có tỉ lệ gian lận 0,1004% nhỏ hơn Train 0,2009%, làm prior dịch nhẹ) '
        'và dùng Logistic trên bộ 34 đặc trưng mở rộng thay vì Random Forest trên V1–V28.',
        indent=0.75
    )

    add_h2(doc, '6.4. Yêu cầu R4: Phát hiện bất thường PCA (T², SPE) và nhu cầu về nhãn')
    df_r4p = pd.read_csv(os.path.join(tab_dir, 'r4_pca_val_selection.csv'))
    r4p_rows = [
        [f"{int(r['k'])}", fmt_vn(r['Ty_le_phuong_sai_tich_luy_%'], 2) + '%',
         fmt_vn(r['AP_val_SPE'], 4), fmt_vn(r['AUC_val_SPE'], 4),
         fmt_vn(r['AP_val_T2'], 4), fmt_vn(r['AUC_val_T2'], 4),
         fmt_vn(r['tau_SPE_p99_val'], 2), fmt_vn(r['F1_SPE_p99_val'], 4)]
        for _, r in df_r4p.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['k', 'Var tích lũy', 'AP SPE (Val)', 'AUC SPE', 'AP T² (Val)', 'AUC T²', 'τ_SPE (p99)', 'F1_Val (p99)'],
        rows=r4p_rows,
        caption='<b>Bảng 6.5:</b> Chọn số thành phần k và ngưỡng bất thường PCA trên Val (chỉ học trên giao dịch hợp lệ Train)',
        col_widths_cm=[1.2, 2.2, 2.2, 1.9, 2.1, 1.9, 2.3, 2.2], font_size=9.0
    )

    df_r4t = pd.read_csv(os.path.join(tab_dir, 'r4_pca_thresholds.csv'))
    r4t_rows = [
        [str(r['Thong_ke']), str(r['Cach_chon_nguong_val']), fmt_vn(r['tau_val'], 4),
         f"{int(r['Canh_bao_test'])}", fmt_vn(r['Precision_test'], 4), fmt_vn(r['Recall_test'], 4), fmt_vn(r['F1_test'], 4)]
        for _, r in df_r4t.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Thống kê (k=30)', 'Cách chọn ngưỡng trên Val', 'Ngưỡng τ_val', 'Cảnh báo Test', 'Precision Test', 'Recall Test', 'F1 Test'],
        rows=r4t_rows,
        caption='<b>Bảng 6.6:</b> Kết quả trên Test của thống kê PCA SPE & T² ứng với ngưỡng p99 và F1-max chọn từ Val (R4)',
        col_widths_cm=[2.1, 4.3, 2.1, 2.1, 1.9, 1.8, 1.7], font_size=9.5
    )

    df_r4l = pd.read_csv(os.path.join(tab_dir, 'r4_label_fraction.csv'))
    r4l_rows = [
        [str(r['Ti_le_nhan_gian_lan']), f"{int(r['So_mau_gian_lan_train'])}",
         fmt_vn(r['AP_test_TB'], 4), fmt_vn(r['AP_test_SD'], 4)]
        for _, r in df_r4l.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Tỉ lệ nhãn gian lận dùng Train', 'Số ca gian lận Train', 'AP Test TB (5 seed)', 'Độ lệch chuẩn (SD)'],
        rows=r4l_rows,
        caption='<b>Bảng 6.7:</b> Hiệu năng Test của MLP theo tỉ lệ nhãn gian lận dùng huấn luyện (10%–100%, lặp 5 hạt giống)',
        col_widths_cm=[4.2, 3.8, 4.4, 3.6]
    )
    add_figure(
        doc, os.path.join(fig_dir, 'fig_r4_label_fraction.png'),
        '<b>Hình 6.4:</b> Đường cong độ nhạy AP Test của MLP theo tỉ lệ nhãn gian lận dùng huấn luyện (TB ± SD, 5 seed).',
        width_cm=12.4
    )
    add_p(
        doc,
        '<b>Phân tích Bảng 6.5–6.7 & Hình 6.4:</b> Chọn trên tập Val (Bảng 6.5), k = 30 cho AP_val(SPE) cao nhất và khi dùng ngưỡng F1-max trên Val (τ = 22,0781) đem áp dụng lên Test (Bảng 6.6), '
        '<b>PCA SPE không giám sát</b> chỉ cần phát 79 cảnh báo đã bắt được 56/74 ca gian lận (<b>Recall = 75,68%</b>, <b>Precision = 70,89%</b>, F1 = <b>0,7320</b>), đạt AP = 0,6733 (R@1% = 77,03% vs 86,49% của MLP có giám sát). '
        'Trong khi đó, trên <b>Hình 6.4</b> và Bảng 6.7, đường cong nhãn của MLP cho thấy chỉ cần giữ lại <b>25% số nhãn gian lận (86 ca)</b>, MLP đã đạt <b>AP_test = 0,7863 ± 0,0217</b> — đạt ~99% so với dùng 100% nhãn (0,7928 ± 0,0245), '
        'giúp doanh nghiệp tiết kiệm 75% chi phí gắn nhãn chuyên gia.',
        indent=0.75
    )

    add_h2(doc, '6.5. Phân tích 10 mẫu dự đoán sai (FP/FN), PSI Drift và Khuyến nghị (B9.2)')
    df_err = pd.read_csv(os.path.join(tab_dir, 'b92_error_10_samples.csv'))
    err_rows = [
        [str(r['Loai_loi']), fmt_vn(r['Hour'], 2), fmt_vn(r['Amount'], 2), fmt_vn(r['V17'], 3),
         fmt_vn(r['V14'], 3), fmt_vn(r['V12'], 3), fmt_vn(r['mahalanobis_legit'], 2), fmt_vn(r['p_mlp'], 4)]
        for _, r in df_err.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Nhóm lỗi', 'Giờ', 'Amount (EUR)', 'V17', 'V14', 'V12', 'Mahalanobis', 'p_MLP'],
        rows=err_rows,
        caption='<b>Bảng 6.8:</b> Phân tích 10 giao dịch dự đoán sai nghiêm trọng nhất của MLP trên Test (5 FP & 5 FN)',
        col_widths_cm=[2.6, 1.5, 2.3, 1.9, 1.9, 1.9, 2.1, 1.8], font_size=9.0
    )

    df_psi = pd.read_csv(os.path.join(tab_dir, 'b92_psi_drift.csv'))
    psi_rows = [
        [str(r['Dac_trung']), fmt_vn(r['PSI_train_val'], 4), fmt_vn(r['PSI_train_test'], 4),
         'Ổn định (< 0,1)' if float(r['PSI_train_test']) < 0.1 else ('Cảnh báo nhẹ (0,1–0,25)' if float(r['PSI_train_test']) < 0.25 else 'Trôi mạnh (≥ 0,25)')]
        for _, r in df_psi.iterrows()
    ]
    add_styled_table(
        doc,
        headers=['Biến / Điểm mô hình', 'PSI (Train vs Val)', 'PSI (Train vs Test)', 'Đánh giá ổn định phân phối'],
        rows=psi_rows,
        caption='<b>Bảng 6.9:</b> Chỉ số giám sát trôi phân phối PSI giữa các lát cắt thời gian (Bonus)',
        col_widths_cm=[4.2, 3.2, 3.2, 5.4], font_size=9.5
    )
    add_p(
        doc,
        '<b>Phân nhóm nguyên nhân 10 lỗi (Bảng 6.8) & PSI (Bảng 6.9):</b> Các lỗi phân thành hai nhóm đối lập: (1) <b>Nhóm 5 ca Báo nhầm (FP, p_MLP = 0,9523–0,9699)</b> đều là các giao dịch hợp lệ mang độ lệch đa biến cực cao '
        '(<code>mahalanobis_legit ∈ [15,35; 23,25]</code>, gấp 3,3–5× mức chuẩn 4,60 và có ít nhất một thành phần V14/V17 âm sâu −4,28 đến −7,36); '
        '(2) <b>Nhóm 5 ca Bỏ sót (FN, p_MLP = 0,0013–0,0257)</b> gồm 4 ca ngụy trang hoàn hảo trong lõi phân phối bình thường (Mahalanobis 4,53–6,44, V17/V12 dương +0,50 đến +1,73 như ca 1.096,99 EUR lúc 18,86 giờ) và 1 ca ngoại lai đơn biến trái chiều (V17 = +2,845 dương lớn nhưng V14 = −1,426 nhẹ nên xác suất bị kéo tụt). '
        'Về độ ổn định (Bảng 6.9), <code>V17</code> (0,0547), <code>Amount</code> (0,0081) và điểm đầu ra <code>p_mlp</code> (0,0565) hoàn toàn ổn định, trong khi <code>tx_density_600s</code> trôi mạnh (PSI = 1,4946 Test / 4,2253 Val) do Train trải dài qua hai nửa đêm thấp điểm còn Val/Test rơi vào ban ngày đông đúc. Tổng hợp khuyến nghị triển khai vận hành được tóm tắt tại <b>Bảng 6.10</b>.',
        indent=0.75
    )

    add_styled_table(
        doc,
        headers=['Khía cạnh vận hành', 'Phát hiện thực nghiệm cốt lõi', 'Khuyến nghị triển khai tại ngân hàng'],
        rows=[
            ['Hệ thống chấm điểm 2 lớp', 'MLP [64, 32] đạt AP_test = 0,8030; Logistic mới đạt 0,7740 (cùng R@0,5% = 85,14%).', 'Chạy MLP làm bộ xếp hạng chính; duy trì Logistic song song để giải thích quy tắc tuân thủ kiểm toán.'],
            ['Quy tắc ra quyết định (R2–R3)', 'Bayes hiệu chỉnh [4] p_cal·Amount > c tiết kiệm chi phí nhất tại c = 5 & 10 EUR (3.041,70 & 3.307,73 EUR).', 'Luôn hiệu chỉnh xác suất (Dal Pozzolo [4]) trước khi gắn giá trị Amount vào chính sách chặn/hỏi OTP.'],
            ['Giảm gánh nặng gắn nhãn (R4)', 'PCA SPE (k=30) đạt F1 = 0,7320 không cần nhãn; 25% nhãn giữ ~99% đỉnh AP của MLP.', 'Triển khai PCA SPE lọc bất thường zero-day ở tầng hai và ưu tiên kiểm toán viên gắn nhãn 25% ca nghi vấn đỉnh.'],
            ['Giám sát trôi & Cập nhật', 'p_mlp ổn định (PSI=0,0565), nhưng tx_density_600s nhạy giờ (PSI=1,4946) và thiếu dữ liệu RFM dài hạn.', 'Chuẩn hóa mật độ giao dịch theo lịch sử cùng khung giờ trong tuần, theo dõi PSI hàng tuần và tái huấn luyện cuốn chiếu định kỳ.'],
        ],
        caption='<b>Bảng 6.10:</b> Tổng hợp khuyến nghị triển khai thực tế và giám sát vận hành mô hình',
        col_widths_cm=[3.2, 6.2, 6.6], font_size=9.5
    )

    # =========================================================================
    # KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN (KHỐI B9.2 – Bắt buộc trả lời 4 câu hỏi)
    # =========================================================================
    add_chapter_heading(doc, 'KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN', page_break=True)
    add_p(
        doc,
        'Nghiên cứu đã tự cài đặt trọn vẹn bằng NumPy các thuật toán tối ưu bậc nhất, PLA/Pocket, MLP/BP1–BP4, MyPCA/MyLDA '
        'và giải quyết bài toán phát hiện gian lận thẻ của Nhóm 11 (<code>SEED = 2037</code>) không rò rỉ dữ liệu. Sau đây là lời giải đáp trực tiếp 4 câu hỏi nghiên cứu:',
        indent=0.75
    )
    add_bullet(
        doc,
        '<b>(1) Khả tách tuyến tính & tác động tới PLA/Pocket?</b> Tập huấn luyện <b>không khả tách tuyến tính</b>: quy hoạch tuyến tính <code>linprog</code> (5.342 mẫu) trả về <i>Infeasible</i> (cụm gian lận dạng phi lồi XOR). '
        'Do đó <b>PLA thuần túy không hội tụ</b> và dao động mạnh theo 99,8% mẫu âm (lỗi Train 236,8 ± 94,0; AP_val 0,5953 ± 0,2100), còn <b>Pocket</b> lưu nghiệm tốt nhất giúp cắt SD xuống 1/10 (lỗi Train 128,2 ± 1,9; AP_val 0,7050 ± 0,0200; AP_test = 0,7454).'
    )
    add_bullet(
        doc,
        '<b>(2) MLP có hơn hồi quy logistic về AP có ý nghĩa thống kê không?</b> Trên Test, <code>MLP [64, 32]</code> đạt <b>AP = 0,8030</b> [0,7163; 0,8775], cao hơn +0,0290 so với <code>Logistic (gốc+mới)</code> (<b>0,7740</b> [0,6766; 0,8633]). '
        'Tuy nhiên, ba kiểm định ghép cặp cho thấy sự chênh lệch này <b>chưa đạt ý nghĩa thống kê ở α = 0,05</b> (Bootstrap ΔAP = +0,0279, CI [−0,0134; +0,0850], p = 0,2420; DeLong p = 0,5715; McNemar p = 0,0633) do Test chỉ có 74 ca gian lận.'
    )
    add_bullet(
        doc,
        '<b>(3) Ngưỡng chi phí khác ngưỡng F1-max thế nào và vì sao?</b> Ngưỡng <b>τ<sub>F1</sub> = 0,959</b> bỏ qua giá trị tiền nên giữ ~52 cảnh báo (chi phí 3.164–3.580 EUR). '
        'Ngược lại, <b>ngưỡng R2</b> nhạy theo phí c: c = 2 EUR nới τ* = 0,260; c = 5–10 EUR siết τ* = <b>0,961</b> (51 cảnh báo); đặc biệt quy tắc Bayes hiệu chỉnh <code>p_cal·Amount > c</code> đạt chi phí thấp nhất ở c = 5 EUR (<b>3.041,70 EUR</b>) và c = 10 EUR (<b>3.307,73 EUR</b>).'
    )
    add_bullet(
        doc,
        '<b>(4) Khi V1–V28 đã là PC, PCA lần hai và LDA còn giá trị gì?</b> <b>PCA lần hai</b> không nén mạnh (k = 26 giữ 90,78%) và làm giảm AP Logistic (0,7518 → 0,6743), nhưng <b>SPE (k = 30)</b> chỉ học trên mẫu hợp lệ vẫn phát hiện bất thường đạt F<sub>1</sub> = 0,7320 (R@1% = 77,03%) không cần nhãn; '
        'còn <b>LDA 1D</b> có giám sát ép 34 chiều về 1 trục vẫn giữ <b>AP_val = 0,7623</b>.'
    )
    add_p(
        doc,
        '<b>Hạn chế & Hướng phát triển:</b> (1) Thiếu mã chủ thẻ/merchant nên chưa tạo được đặc trưng hành vi cá nhân RFM (nguyên nhân bỏ sót 4/5 ca FN trong lõi bình thường); '
        '(2) <code>V1–V28</code> đã qua PCA toàn cục trên cả 48h bởi Worldline; (3) Chuỗi dữ liệu ngắn 2 ngày (74 ca Test) làm CI rộng và <code>tx_density_600s</code> nhạy theo giờ (PSI = 1,4946). '
        'Hướng mở rộng: bổ sung RFM cuốn chiếu theo chủ thẻ, chuẩn hóa mật độ theo khung giờ tuần và đánh giá trên chuỗi dài ngày.',
        indent=0.75
    )

    # =========================================================================
    # TÀI LIỆU THAM KHẢO (Khớp chuẩn mục 8 trang 25 của Đề bài)
    # =========================================================================
    add_chapter_heading(doc, 'TÀI LIỆU THAM KHẢO', page_break=True)
    refs = [
        '[1] Đinh Mạnh Tường (2015). <i>Học máy: các kỹ thuật cơ bản và hiện đại</i>. NXB Đại học Quốc gia Hà Nội (Chương 3–4: Lan truyền ngược, MLP, Trích chọn và chọn lọc đặc trưng PCA, LDA, Fisher, tr. 88–99, 115–146, 521–567).',
        '[2] Fukunaga, K. (1990). <i>Introduction to Statistical Pattern Recognition</i> (2nd ed.). Academic Press (Chương 1–3: Gradient Descent, Phân tách tuyến tính Perceptron/PLA, Bộ phân lớp Bayes và Mạng neural, tr. 158–173, 175–183, 214–232).',
        '[3] Boyd, S., & Vandenberghe, L. (2004). <i>Convex Optimization</i>. Cambridge University Press (Mục 8.6.1: Kiểm tra khả tách tuyến tính bằng quy hoạch tuyến tính; Chương 9: Phân tích tốc độ hội tụ Gradient Descent và số điều kiện Hessian).',
        '[4] Dal Pozzolo, A., Caelen, O., Johnson, R. A., & Bontempi, G. (2015). Calibrating probability with undersampling for unbalanced classification. <i>IEEE Symposium Series on Computational Intelligence (SSCI/CIDM)</i>, tr. 159–166 (Bài báo gốc và bộ dữ liệu Credit Card Fraud Detection – ULB).',
        '[5] Goodfellow, I., Bengio, Y., & Courville, A. (2016). <i>Deep Learning</i>. MIT Press (Chương 6–8: Khởi tạo He/Xavier, Chính quy hóa L2/Dropout/Early Stopping, Thuật toán Momentum, Nesterov NAG và Adam).',
    ]
    for r in refs:
        add_p(doc, r, size=12.5, space_after=6, indent=0.0)


# Giữ tên cũ làm alias tương thích nếu script ngoài gọi
build_ch3_to_ch7 = build_ch3_to_conclusion
