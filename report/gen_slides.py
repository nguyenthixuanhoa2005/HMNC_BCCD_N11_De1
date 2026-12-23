"""
gen_slides.py – Sinh bộ Slide bảo vệ chuyên đề (15 trang chiếu, 16:9)
Đề 1: Phát hiện giao dịch gian lận thẻ tín dụng | Nhóm 11 | G = 11 | SEED = 2037

Thiết kế Academic Technology / Fintech / Data Science:
  - Nền chủ đạo Navy Blue đậm (#0B192C), card nâng lớp (#13294B)
  - Chữ & tiêu đề Trắng (#FFFFFF / #F1F5F9), thông tin phụ Xám nhạt (#CBD5E1 / #94A3B8)
  - Nhấn mạnh công nghệ & dữ liệu: Cyan / Blue (#22D3EE / #3B82F6)
  - Nhấn mạnh gian lận & cảnh báo: Đỏ / Cam (#F87171 / #F59E0B)
  - Nhấn mạnh đạt chuẩn & tối ưu: Xanh ngọc (#34D399)

Cấu trúc 15 slide & số liệu:
  - Đọc 100% số liệu trực tiếp từ results/tables/*.csv và b7_hand_calc_detail.json
  - Bám sát mã nguồn hiện tại trong src/*.py (data_prep, features, optim_linear, perceptron, mlp, hand_calc, evaluate)
  - Nhúng các biểu đồ PNG thật từ results/figures/ trong khung trình bày sáng rõ trên nền Navy

Đầu ra:
  - report/HMNC_BCCD_N11_De1_Slide.pptx (15 trang chiếu)
"""

import json
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

REPORT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(REPORT_DIR)
TAB_DIR = os.path.join(ROOT_DIR, 'results', 'tables')
FIG_DIR = os.path.join(ROOT_DIR, 'results', 'figures')
ASSET_DIR = os.path.join(REPORT_DIR, 'slide_assets')
os.makedirs(ASSET_DIR, exist_ok=True)

# ── BẢNG MÀU ACADEMIC TECHNOLOGY / FINTECH (NAVY DARK THEME) ──────────────────
NAVY_BG = RGBColor(0x0B, 0x19, 0x2C)       # Nền slide Navy Blue chủ đạo
NAVY_CARD = RGBColor(0x13, 0x29, 0x4B)     # Nền card chính
NAVY_ELEV = RGBColor(0x18, 0x35, 0x5E)     # Nền card/khối nổi bật hơn
NAVY_DEEP = RGBColor(0x08, 0x13, 0x22)     # Nền sâu cho code/table alt
NAVY_BORDER = RGBColor(0x28, 0x4B, 0x7A)   # Viền card tinh tế

WHITE = RGBColor(0xFF, 0xFF, 0xFF)         # Tiêu đề, chữ nhấn mạnh
TEXT_PRIMARY = RGBColor(0xF1, 0xF5, 0xF9)  # Nội dung chính trắng dịu
GRAY_LIGHT = RGBColor(0xCB, 0xD5, 0xE1)    # Thông tin phụ rõ
GRAY_MUTED = RGBColor(0x94, 0xA3, 0xB8)    # Footer, chú thích phụ

CYAN = RGBColor(0x22, 0xD3, 0xEE)          # Nhấn mạnh công nghệ, dữ liệu
BLUE_TECH = RGBColor(0x3B, 0x82, 0xF6)     # Xanh công nghệ
BLUE_SOFT_BG = RGBColor(0x0F, 0x2D, 0x52)  # Nền hộp công nghệ
BLUE_BRIGHT = RGBColor(0x7D, 0xD3, 0xFC)   # Chữ xanh sáng trên nền tối

RED_FRAUD = RGBColor(0xEF, 0x44, 0x44)     # Nhấn mạnh gian lận, lỗi
RED_BRIGHT = RGBColor(0xFC, 0xA5, 0xA5)    # Chữ đỏ sáng dễ đọc trên Navy
RED_DARK_BG = RGBColor(0x3A, 0x16, 0x22)   # Nền hộp cảnh báo đỏ

AMBER = RGBColor(0xF5, 0x9E, 0x0B)         # Cảnh báo, chi phí, highlight
AMBER_BRIGHT = RGBColor(0xFD, 0xBA, 0x74)  # Chữ cam sáng trên Navy
AMBER_DARK_BG = RGBColor(0x35, 0x24, 0x12) # Nền hộp cam tối

GREEN = RGBColor(0x10, 0xB9, 0x81)         # Đạt chuẩn, tốt nhất
GREEN_BRIGHT = RGBColor(0x6E, 0xE7, 0xB7)  # Chữ xanh ngọc sáng trên Navy
GREEN_DARK_BG = RGBColor(0x0D, 0x38, 0x32) # Nền hộp đạt chuẩn tối

TBL_HDR_BG = RGBColor(0x1A, 0x3F, 0x73)
TBL_ROW_ODD = RGBColor(0x10, 0x23, 0x40)
TBL_ROW_EVEN = RGBColor(0x15, 0x2E, 0x52)

FONT_MAIN = 'Segoe UI'
FONT_MATH = 'Cambria Math'
FONT_MONO = 'Consolas'

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def fmt_vn(val, dec=4):
    """Định dạng số dấu phẩy thập phân chuẩn văn bản tiếng Việt."""
    try:
        v = float(val)
    except (TypeError, ValueError):
        return str(val)
    return f'{v:.{dec}f}'.replace('.', ',')


def fmt_int_vn(val):
    return f'{int(round(float(val))):,}'.replace(',', '.')


def set_slide_bg(slide, color: RGBColor = NAVY_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill=None, border=None, border_pt=1.0, rounded=False, radius=0.04):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = radius
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_pill(slide, x, y, w, h, text, fill, text_color=NAVY_BG, font_size=8.8,
             bold=True, align=PP_ALIGN.CENTER, border=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.5
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(0.8)
    else:
        shp.line.fill.background()
    tf = shp.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Pt(6)
    tf.margin_top = tf.margin_bottom = Pt(1)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = text_color
    return shp


def rich(runs, space_after=3.2, align=PP_ALIGN.LEFT, space_before=0):
    return {'runs': runs, 'space_after': space_after, 'align': align, 'space_before': space_before}


def add_textbox(slide, x, y, w, h, lines, default_size=10.0, default_color=TEXT_PRIMARY,
                line_spacing=1.15, valign=MSO_ANCHOR.TOP, margin_lr=0.05, margin_tb=0.03):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)

    for idx, item in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        if isinstance(item, str):
            p.space_after = Pt(3)
            r = p.add_run()
            r.text = item
            r.font.name = FONT_MAIN
            r.font.size = Pt(default_size)
            r.font.color.rgb = default_color
        else:
            p.alignment = item.get('align', PP_ALIGN.LEFT)
            p.space_after = Pt(item.get('space_after', 3))
            p.space_before = Pt(item.get('space_before', 0))
            for run_spec in item.get('runs', []):
                text = run_spec[0]
                bold = run_spec[1] if len(run_spec) > 1 else False
                italic = run_spec[2] if len(run_spec) > 2 else False
                color = run_spec[3] if len(run_spec) > 3 and run_spec[3] is not None else default_color
                size = run_spec[4] if len(run_spec) > 4 and run_spec[4] is not None else default_size
                fname = run_spec[5] if len(run_spec) > 5 and run_spec[5] is not None else FONT_MAIN
                r = p.add_run()
                r.text = text
                r.font.name = fname
                r.font.size = Pt(size)
                r.font.bold = bold
                r.font.italic = italic
                r.font.color.rgb = color
    return tb


def add_card(slide, x, y, w, h, title=None, title_color=WHITE, accent_color=CYAN,
             fill=NAVY_CARD, border=NAVY_BORDER, header_fill=None, title_size=11.0):
    """Tạo card nền Navy tối với viền mảnh + thanh nhấn công nghệ/cảnh báo."""
    add_rect(slide, x, y, w, h, fill=fill, border=border, border_pt=0.9, rounded=True, radius=0.03)
    if header_fill is not None and title:
        add_rect(slide, x, y, w, 0.34, fill=header_fill, border=None, rounded=False)
        add_rect(slide, x, y + 0.34, w, 0.025, fill=accent_color, border=None)
        add_textbox(slide, x + 0.10, y + 0.02, w - 0.20, 0.30,
                    [rich([(title, True, False, WHITE, title_size)], space_after=0)],
                    valign=MSO_ANCHOR.MIDDLE, margin_lr=0.03, margin_tb=0.0)
    elif title:
        add_rect(slide, x, y + 0.07, 0.055, 0.22, fill=accent_color, border=None)
        add_textbox(slide, x + 0.10, y + 0.04, w - 0.18, 0.28,
                    [rich([(title, True, False, title_color, title_size)], space_after=0)],
                    valign=MSO_ANCHOR.MIDDLE, margin_lr=0.03, margin_tb=0.0)


def add_figure_card(slide, x, y, w, h, title, img_path, accent_color=CYAN, caption=None):
    """Khung hiển thị biểu đồ: card tối + khung trắng sáng cho hình vẽ giữ nguyên tỉ lệ."""
    add_card(slide, x, y, w, h, title=title, accent_color=accent_color, title_size=10.2)
    cap_h = 0.26 if caption else 0.0
    plate_x = x + 0.10
    plate_y = y + 0.36
    plate_w = w - 0.20
    plate_h = h - 0.44 - cap_h
    add_rect(slide, plate_x, plate_y, plate_w, plate_h, fill=WHITE, border=NAVY_BORDER, border_pt=0.6, rounded=True, radius=0.02)
    add_picture_fit(slide, img_path, plate_x + 0.04, plate_y + 0.04, plate_w - 0.08, plate_h - 0.08)
    if caption:
        add_textbox(slide, x + 0.10, y + h - cap_h - 0.04, w - 0.20, cap_h,
                    [rich([(caption, False, True, GRAY_LIGHT, 8.2)], space_after=0, align=PP_ALIGN.CENTER)],
                    valign=MSO_ANCHOR.MIDDLE, margin_lr=0.02, margin_tb=0.0)


def add_header_footer(slide, slide_num, total_slides, kicker, title, part_tag,
                      kicker_color=CYAN, kicker_text_color=NAVY_BG):
    set_slide_bg(slide, NAVY_BG)
    # Thanh nhấn trên cùng 2 màu công nghệ
    add_rect(slide, 0.0, 0.0, 9.5, 0.055, fill=BLUE_TECH, border=None)
    add_rect(slide, 9.5, 0.0, 3.833, 0.055, fill=CYAN, border=None)

    kicker_w = max(2.60, min(6.60, len(kicker) * 0.086 + 0.46))
    add_pill(slide, 0.45, 0.13, kicker_w, 0.23, kicker, fill=kicker_color,
             text_color=kicker_text_color, font_size=8.4)
    add_pill(slide, 10.35, 0.13, 2.53, 0.23, part_tag, fill=NAVY_ELEV,
             text_color=GRAY_LIGHT, font_size=8.3, bold=True, border=NAVY_BORDER)

    add_textbox(slide, 0.45, 0.39, 12.43, 0.42,
                [rich([(title, True, False, WHITE, 19.0)], space_after=0)],
                valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)

    # Đường phân cách có thanh sáng bên trái
    add_rect(slide, 0.45, 0.84, 12.43, 0.018, fill=NAVY_BORDER, border=None)
    add_rect(slide, 0.45, 0.84, kicker_w, 0.018, fill=kicker_color, border=None)

    # Footer
    add_rect(slide, 0.45, 7.12, 12.43, 0.014, fill=NAVY_BORDER, border=None)
    add_textbox(
        slide, 0.45, 7.15, 10.60, 0.26,
        [rich([
            ('Học máy nâng cao (004295)  ·  Credit Card Fraud Detection  ·  ', False, False, GRAY_MUTED, 8.4),
            ('Nhóm 11 (G = 11)  |  SEED = 2037', True, False, GRAY_LIGHT, 8.4),
        ], space_after=0)],
        valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0
    )
    add_textbox(
        slide, 11.40, 7.15, 1.48, 0.26,
        [rich([(f'Slide {slide_num} / {total_slides}', True, False, CYAN, 8.8)],
              space_after=0, align=PP_ALIGN.RIGHT)],
        valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0
    )


def add_picture_fit(slide, img_path, box_x, box_y, max_w, max_h, center_x=True, center_y=True):
    """Chèn ảnh giữ nguyên tuyệt đối tỉ lệ khung hình gốc."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    w = max_w
    h = w / ratio
    if h > max_h:
        h = max_h
        w = h * ratio
    x = box_x + (max_w - w) / 2.0 if center_x else box_x
    y = box_y + (max_h - h) / 2.0 if center_y else box_y
    slide.shapes.add_picture(img_path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    return x, y, w, h


def _set_cell_border(cell, border_hex='284B7A', width_emu='6350'):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
        ln = parse_xml(
            f'<{tag} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="{width_emu}" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="{border_hex}"/></a:solidFill>'
            f'</{tag}>'
        )
        tcPr.append(ln)


def add_styled_table(slide, x, y, w, row_h, headers, rows, col_widths,
                     font_size=8.3, header_size=8.5, header_bg=TBL_HDR_BG,
                     highlight_rows=None, align_cols=None):
    """Bảng dark-theme độ tương phản cao trên nền Navy."""
    highlight_rows = highlight_rows or {}
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(row_h * n_rows))
    tbl = tbl_shape.table
    tbl.first_row = True
    tbl.horz_banding = False

    for j, cw in enumerate(col_widths):
        tbl.columns[j].width = Inches(cw)

    tbl.rows[0].height = Inches(row_h * 1.08)
    for j, h_text in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = cell.margin_right = Pt(4)
        cell.margin_top = cell.margin_bottom = Pt(1.5)
        _set_cell_border(cell, '3B82F6', '6350')
        p = cell.text_frame.paragraphs[0]
        p.alignment = align_cols[j] if align_cols else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_MAIN
        r.font.size = Pt(header_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for i, rdata in enumerate(rows):
        tbl.rows[i + 1].height = Inches(row_h)
        hl = highlight_rows.get(i)
        bg = hl[0] if hl else (TBL_ROW_EVEN if i % 2 == 1 else TBL_ROW_ODD)
        fg = hl[1] if hl else TEXT_PRIMARY
        is_bold = hl[2] if hl else False
        for j, val in enumerate(rdata):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Pt(4)
            cell.margin_top = cell.margin_bottom = Pt(1.2)
            _set_cell_border(cell, '284B7A', '6350')
            p = cell.text_frame.paragraphs[0]
            p.alignment = align_cols[j] if align_cols else (PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.bold = is_bold or (j == 0 and hl is not None)
            r.font.color.rgb = fg
    return tbl_shape


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def load_data():
    """Đọc toàn bộ kết quả thực nghiệm thật từ results/tables/."""
    data = {
        'split': pd.read_csv(os.path.join(TAB_DIR, 'split_summary.csv')),
        'describe': pd.read_csv(os.path.join(TAB_DIR, 'eda_describe.csv')),
        'outliers': pd.read_csv(os.path.join(TAB_DIR, 'eda_outliers.csv')),
        'b61_var': pd.read_csv(os.path.join(TAB_DIR, 'b61_v_pca_verify.csv')),
        'b61_red': pd.read_csv(os.path.join(TAB_DIR, 'b61_redundant_pairs.csv')),
        'b62_fisher': pd.read_csv(os.path.join(TAB_DIR, 'b62_fisher_all.csv')),
        'b62_nf': pd.read_csv(os.path.join(TAB_DIR, 'b62_new_features.csv')),
        'b63_pca': pd.read_csv(os.path.join(TAB_DIR, 'b63_pca_summary.csv')),
        'b63_load': pd.read_csv(os.path.join(TAB_DIR, 'b63_pca_loadings_top10.csv')),
        'b64_fs': pd.read_csv(os.path.join(TAB_DIR, 'b64_feature_selection.csv')),
        'b65_cmp': pd.read_csv(os.path.join(TAB_DIR, 'b65_feature_groups_compare.csv')),
        'b31': pd.read_csv(os.path.join(TAB_DIR, 'b31_gd_sgd_minibatch.csv')),
        'b32': pd.read_csv(os.path.join(TAB_DIR, 'b32_gd_variants.csv')),
        'b33': pd.read_csv(os.path.join(TAB_DIR, 'b33_lr_experiment.csv')),
        'b34_gc': pd.read_csv(os.path.join(TAB_DIR, 'b34_grad_check.csv')),
        'b34_sk': pd.read_csv(os.path.join(TAB_DIR, 'b34_sklearn_compare.csv')),
        'b42_lp': pd.read_csv(os.path.join(TAB_DIR, 'b42_linear_separability.csv')),
        'b43_ms': pd.read_csv(os.path.join(TAB_DIR, 'b43_perceptron_multiseed.csv')),
        'b43_inv': pd.read_csv(os.path.join(TAB_DIR, 'b43_invariance_lr.csv')),
        'b44': pd.read_csv(os.path.join(TAB_DIR, 'b44_linear_vs_mlp_val.csv')),
        'b52_gc': pd.read_csv(os.path.join(TAB_DIR, 'b52_mlp_grad_check.csv')),
        'b53_arch': pd.read_csv(os.path.join(TAB_DIR, 'b53_mlp_arch_init.csv')),
        'b53_van': pd.read_csv(os.path.join(TAB_DIR, 'b53_vanishing_grad.csv')),
        'b54_opt': pd.read_csv(os.path.join(TAB_DIR, 'b54_b55_mlp_opt_sklearn.csv')),
        'b54_reg': pd.read_csv(os.path.join(TAB_DIR, 'b54_mlp_reg_ablation.csv')),
        'b91': pd.read_csv(os.path.join(TAB_DIR, 'b91_test_summary.csv')),
        'b91_pt': pd.read_csv(os.path.join(TAB_DIR, 'b91_paired_test.csv')),
        'r2': pd.read_csv(os.path.join(TAB_DIR, 'r2_cost_threshold.csv')),
        'r3': pd.read_csv(os.path.join(TAB_DIR, 'r3_imbalance_calibration.csv')),
        'r4_val': pd.read_csv(os.path.join(TAB_DIR, 'r4_pca_val_selection.csv')),
        'r4_thr': pd.read_csv(os.path.join(TAB_DIR, 'r4_pca_thresholds.csv')),
        'r4_frac': pd.read_csv(os.path.join(TAB_DIR, 'r4_label_fraction.csv')),
        'err10': pd.read_csv(os.path.join(TAB_DIR, 'b92_error_10_samples.csv')),
        'psi': pd.read_csv(os.path.join(TAB_DIR, 'b92_psi_drift.csv')),
    }
    with open(os.path.join(TAB_DIR, 'b7_hand_calc_detail.json'), 'r', encoding='utf-8') as f:
        data['b7'] = json.load(f)
    return data


def build_slide11_chart(df_b91: pd.DataFrame) -> str:
    """Sinh biểu đồ so sánh AP Test kèm khoảng tin cậy Bootstrap 95% từ b91_test_summary.csv."""
    df = df_b91.copy()
    lo_list, hi_list = [], []
    for ci_str in df['CI_95']:
        parts = str(ci_str).strip('[]').split(';')
        lo_list.append(float(parts[0].strip()))
        hi_list.append(float(parts[1].strip()))
    df['lo'] = lo_list
    df['hi'] = hi_list
    df = df.sort_values('AP_test', ascending=True).reset_index(drop=True)

    short_labels = {
        'Cơ sở: Luôn đoán hợp lệ': 'Cơ sở (Luôn hợp lệ)',
        'PCA Anomaly T² (k=30)': 'PCA T² (k=30, KGS)',
        'PLA (tự cài)': 'PLA (tự cài)',
        'PCA Anomaly SPE (k=30)': 'PCA SPE (k=30, KGS)',
        'Logistic tự cài (biến gốc)': 'Logistic (29 gốc)',
        'Pocket (tự cài)': 'Pocket (tự cài)',
        'Logistic tự cài (gốc + mới)': 'Logistic (34 gốc+mới)',
        'MLP NumPy [64, 32] (tự cài)': 'MLP [64, 32] (tự cài)',
    }
    labels = [short_labels.get(m, m) for m in df['Mo_hinh']]
    aps = df['AP_test'].to_numpy()
    err_lo = np.maximum(aps - df['lo'].to_numpy(), 0.0)
    err_hi = np.maximum(df['hi'].to_numpy() - aps, 0.0)

    colors = []
    for m in df['Mo_hinh']:
        if 'MLP' in m:
            colors.append('#10B981')
        elif 'Logistic' in m:
            colors.append('#2563EB')
        elif 'PCA' in m:
            colors.append('#F59E0B')
        elif 'Pocket' in m or 'PLA' in m:
            colors.append('#6366F1')
        else:
            colors.append('#94A3B8')

    fig, ax = plt.subplots(figsize=(6.4, 3.35))
    y = np.arange(len(df))
    ax.barh(y, aps, color=colors, edgecolor='#0F172A', linewidth=0.6, height=0.64)
    ax.errorbar(aps, y, xerr=[err_lo, err_hi], fmt='none', ecolor='#0F172A', elinewidth=1.3, capsize=3.5)
    for idx, (val, hi) in enumerate(zip(aps, df['hi'])):
        ax.text(hi + 0.020, idx, f'{val:.4f}'.replace('.', ','), va='center', fontsize=8.5, fontweight='bold', color='#0F172A')
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_xlim(0, 1.06)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xticklabels(['0,0', '0,2', '0,4', '0,6', '0,8', '1,0'], fontsize=8.3)
    ax.set_xlabel('Average Precision (AP) trên Test + Bootstrap 95% CI', fontsize=8.8)
    ax.set_title('Xếp hạng AP Test kèm khoảng tin cậy 95% (1.000 Bootstrap)', fontsize=9.8, fontweight='bold', color='#0F2342')
    ax.grid(axis='x', alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    out_path = os.path.join(ASSET_DIR, 'fig_slide11_ap_ci.png')
    fig.savefig(out_path, dpi=160, bbox_inches='tight')
    plt.close(fig)
    return out_path


# =============================================================================
# SLIDE 1 – TRANG BÌA
# =============================================================================
def build_slide_1(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s, NAVY_BG)

    # Mảng trang trí Fintech bên phải
    add_rect(s, 11.72, 0.0, 1.613, 7.5, fill=NAVY_CARD)
    add_rect(s, 11.64, 0.0, 0.08, 7.5, fill=CYAN)
    add_rect(s, 11.57, 0.0, 0.035, 7.5, fill=RED_FRAUD)

    # Họa tiết nút dữ liệu trừu tượng bên phải
    for idx, (ny, col) in enumerate([(1.0, BLUE_TECH), (2.2, CYAN), (3.4, GREEN), (4.6, AMBER), (5.8, RED_FRAUD)]):
        add_rect(s, 12.15, ny, 0.72, 0.72, fill=NAVY_ELEV, border=col, border_pt=1.4, rounded=True, radius=0.15)
        add_textbox(s, 12.15, ny, 0.72, 0.72, [
            rich([(f'0{idx+1}', True, False, col, 14.0)], space_after=0, align=PP_ALIGN.CENTER)
        ], valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)

    # Trường & Khoa
    add_textbox(s, 0.65, 0.36, 10.6, 0.38, [
        rich([
            ('TRƯỜNG ĐẠI HỌC ĐIỆN LỰC   |   ', True, False, WHITE, 12.5),
            ('KHOA CÔNG NGHỆ THÔNG TIN', True, False, CYAN, 12.5),
        ], space_after=0)
    ], margin_lr=0.0, margin_tb=0.0)

    add_pill(s, 0.65, 0.84, 6.45, 0.28,
             'BÁO CÁO CHUYÊN ĐỀ  ·  HỌC PHẦN: HỌC MÁY NÂNG CAO (MÃ: 004295)',
             fill=BLUE_TECH, text_color=WHITE, font_size=9.2)

    # Tiêu đề đề tài
    add_textbox(s, 0.65, 1.24, 10.65, 1.80, [
        rich([('PHÁT HIỆN GIAO DỊCH GIAN LẬN THẺ TÍN DỤNG\nBẰNG CÁC THUẬT TOÁN HỌC MÁY',
               True, False, WHITE, 26.5)], space_after=6),
        rich([('Credit Card Fraud Detection  ·  Tự cài đặt 100% NumPy (GD/Adam, PLA/Pocket, MLP/BP, PCA/LDA), '
               'Hiệu chỉnh xác suất Bayes & Ra quyết định theo chi phí',
               False, True, GRAY_LIGHT, 11.5)], space_after=0),
    ], line_spacing=1.15, margin_lr=0.0, margin_tb=0.0)

    # 4 KPI Cards
    kpis = [
        ('284.807 GD', '492 gian lận (0,1727%) · ULB', CYAN),
        ('100% NumPy', 'GradCheck ≤ 2,80×10⁻⁹', GREEN),
        ('AP = 0,8030', 'MLP Test · R@0,5% = 85,14%', AMBER),
        ('SEED = 2037', 'Nhóm 11 (G=11) · run_all.py', RED_FRAUD),
    ]
    for idx, (val, desc, col) in enumerate(kpis):
        kx = 0.65 + idx * 2.68
        add_rect(s, kx, 3.16, 2.50, 0.88, fill=NAVY_CARD, border=NAVY_BORDER, border_pt=1.0, rounded=True)
        add_rect(s, kx, 3.16, 2.50, 0.055, fill=col)
        add_textbox(s, kx + 0.12, 3.26, 2.26, 0.72, [
            rich([(val, True, False, WHITE, 15.5)], space_after=2),
            rich([(desc, False, False, GRAY_LIGHT, 8.8)], space_after=0),
        ], margin_lr=0.0, margin_tb=0.0)

    # Thông tin GVHD + Lớp + Danh sách 4 thành viên theo Phụ lục B
    add_rect(s, 0.65, 4.18, 10.56, 0.44, fill=NAVY_ELEV, border=NAVY_BORDER, rounded=True)
    add_textbox(s, 0.78, 4.21, 10.30, 0.38, [
        rich([
            ('Giảng viên hướng dẫn: ', True, False, CYAN, 10.2),
            ('[Họ và tên GVHD]     |     ', False, False, WHITE, 10.2),
            ('Lớp học phần: ', True, False, CYAN, 10.2),
            ('[Mã lớp]     |     ', False, False, WHITE, 10.2),
            ('Hà Nội, tháng 12/2026', False, True, GRAY_LIGHT, 10.2),
        ], space_after=0)
    ], valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)

    add_textbox(s, 0.65, 4.72, 10.56, 0.26, [
        rich([('DANH SÁCH THÀNH VIÊN NHÓM 11 & PHÂN CÔNG ĐÓNG GÓP (25% × 4 THEO PHỤ LỤC B)',
               True, False, BLUE_BRIGHT, 9.5)], space_after=0)
    ], margin_lr=0.0, margin_tb=0.0)

    members = [
        ('1. Nguyễn Thị Xuân Hoa (NT)', '[MSSV 1] · 25%', 'B1, B6, B7.3 · Tiền xử lý, EDA,\n6 đặc trưng, MyPCA/LDA · Slides 1–4, 9', BLUE_TECH),
        ('2. Lê Quỳnh Trang', '[MSSV 2] · 25%', 'B2, B3, B4, B7.1 · Lý thuyết, GD/\nNAG/Adam, PLA/Pocket · Slides 5–7', CYAN),
        ('3. Nguyễn Thị Thùy Nhâm', '[MSSV 3] · 25%', 'B5, B7.2, B9.1, B10 · MLP NumPy,\nGradCheck, Test/CI · Slides 8, 10–11', GREEN),
        ('4. Hoàng Nam Khánh', '[MSSV 4] · 25%', 'B8 (R1–R4), B9.2, Slide · R2 chi phí,\nBayes [4], R4 SPE, Lỗi/PSI · Slides 12–15', AMBER),
    ]
    for idx, (m_name, m_id, m_scope, col) in enumerate(members):
        mx = 0.65 + idx * 2.68
        add_rect(s, mx, 5.02, 2.50, 1.54, fill=NAVY_CARD, border=NAVY_BORDER, rounded=True)
        add_rect(s, mx, 5.02, 0.06, 1.54, fill=col)
        add_textbox(s, mx + 0.12, 5.10, 2.30, 1.38, [
            rich([(m_name, True, False, WHITE, 9.6)], space_after=2),
            rich([(m_id, True, False, col, 8.8)], space_after=4),
            rich([(m_scope, False, False, GRAY_LIGHT, 8.4)], space_after=0),
        ], line_spacing=1.15, margin_lr=0.0, margin_tb=0.0)

    add_textbox(s, 0.65, 6.72, 10.56, 0.44, [
        rich([
            ('Tài liệu nền tảng: [1] Đinh Mạnh Tường (2015) · [2] Fukunaga (1990) · [3] Boyd & Vandenberghe (2004) · [4] Dal Pozzolo et al. (2015) · [5] Goodfellow et al. (2016)',
             False, False, GRAY_MUTED, 8.5),
        ], space_after=0)
    ], margin_lr=0.0, margin_tb=0.0)

    add_notes(s, (
        "Slide 1 – Trang bìa: Nhóm 11 (G=11, SEED=2037) trình bày đề tài Phát hiện giao dịch gian lận thẻ tín dụng "
        "(Credit Card Fraud Detection) học phần Học máy nâng cao (004295). Nhóm 4 thành viên chia đều 25% khối lượng "
        "theo Phụ lục B: (1) Nguyễn Thị Xuân Hoa (Nhóm trưởng) – Slides 1–4, 9 (B1, B6, B7.3); (2) Lê Quỳnh Trang – "
        "Slides 5–7 (B2, B3, B4, B7.1); (3) Nguyễn Thị Thùy Nhâm – Slides 8, 10–11 (B5, B7.2, B9.1, B10); "
        "(4) Hoàng Nam Khánh – Slides 12–15 (B8 R1–R4, B9.2, Slide). Tự cài đặt 100% thuật toán lõi bằng NumPy và tái lập bằng run_all.py --seed 2037."
    ))


# =============================================================================
# SLIDE 2 – BỐI CẢNH VÀ BÀI TOÁN THỰC TẾ
# =============================================================================
def build_slide_2(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 2, 15, 'PHẦN 1 · BỐI CẢNH & BÀI TOÁN',
                      'Bối cảnh Nghiệp vụ, Chi phí Bất đối xứng & Mục tiêu Hệ thống',
                      'Phần 1 · Giới thiệu', kicker_color=CYAN)

    # Sơ đồ bắt buộc theo prompt: Giao dịch → Phân tích rủi ro → Chấm điểm → Cảnh báo → Xử lý
    add_textbox(s, 0.45, 0.94, 12.43, 0.24, [
        rich([('QUY TRÌNH PHÁT HIỆN GIAN LẬN GẦN NHƯ TỨC THỜI TRƯỚC KHI TẤT TOÁN (AUTHORIZATION FLOW)',
               True, False, CYAN, 9.8)], space_after=0)
    ], margin_lr=0.0, margin_tb=0.0)

    flow = [
        ('1. Giao dịch', 'Chủ thẻ quẹt thẻ tại\nMerchant → Ngân hàng', BLUE_TECH),
        ('2. Phân tích rủi ro', 'Trích xuất đặc trưng\nthời gian, số tiền, PCA', CYAN),
        ('3. Chấm điểm', 'Mô hình ước lượng xác\nsuất rủi ro p(y=1 | x)', GREEN),
        ('4. Cảnh báo', 'So ngưỡng chi phí τ hoặc\nlọc Top 0,1%–1% cao nhất', AMBER),
        ('5. Xử lý', 'Chấp thuận / Hỏi OTP /\nChặn & phản hồi nhãn', RED_FRAUD),
    ]
    for i, (ft, fd, col) in enumerate(flow):
        fx = 0.45 + i * 2.52
        add_rect(s, fx, 1.22, 2.34, 0.98, fill=NAVY_CARD, border=col, border_pt=1.2, rounded=True)
        add_rect(s, fx, 1.22, 2.34, 0.06, fill=col)
        add_textbox(s, fx + 0.08, 1.32, 2.18, 0.82, [
            rich([(ft, True, False, col, 10.6)], space_after=2),
            rich([(fd, False, False, TEXT_PRIMARY, 8.8)], space_after=0),
        ], line_spacing=1.14, margin_lr=0.0, margin_tb=0.0)
        if i < 4:
            arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(fx + 2.37), Inches(1.62), Inches(0.12), Inches(0.18))
            arr.fill.solid()
            arr.fill.fore_color.rgb = CYAN
            arr.line.fill.background()

    # Left Card: Vấn đề thực tế & Chi phí bất đối xứng
    add_card(s, 0.45, 2.34, 6.22, 4.66, 'Bài toán Thực tế & Chi phí Bất đối xứng (B1.1)', accent_color=AMBER)
    add_textbox(s, 0.58, 2.72, 5.96, 1.78, [
        rich([('• Bản chất gian lận thẻ: ', True, False, CYAN, 10.0),
              ('Giao dịch trái phép chiếm tỉ lệ cực hiếm (', False, False, TEXT_PRIMARY, 9.8),
              ('0,1727%', True, False, RED_BRIGHT, 9.8),
              ('), biến thiên liên tục theo hành vi.', False, False, TEXT_PRIMARY, 9.8)], space_after=4),
        rich([('• Vì sao cần phát hiện tức thời? ', True, False, CYAN, 10.0),
              ('Ngân hàng phải quyết định trong vài mili-giây trước khi tiền rời tài khoản; đội ngũ kiểm soát chỉ rà soát được ',
               False, False, TEXT_PRIMARY, 9.8),
              ('Top 0,1%–1%', True, False, AMBER_BRIGHT, 9.8), (' giao dịch nghi ngờ nhất.', False, False, TEXT_PRIMARY, 9.8)], space_after=4),
        rich([('• Các bên chịu tác động: ', True, False, CYAN, 10.0),
              ('Ngân hàng phát hành, Bộ phận kiểm soát, Chủ thẻ & Đơn vị chấp nhận thẻ (Merchant).',
               False, False, GRAY_LIGHT, 9.6)], space_after=0),
    ], line_spacing=1.16)

    # FN box
    add_rect(s, 0.58, 4.54, 5.96, 1.12, fill=RED_DARK_BG, border=RED_FRAUD, border_pt=1.0, rounded=True)
    add_textbox(s, 0.68, 4.60, 5.76, 1.00, [
        rich([('HẬU QUẢ BỎ SÓT GIAN LẬN (FN) — Tổn thất ≈ Amountᵢ (EUR)', True, False, RED_BRIGHT, 10.2)], space_after=3),
        rich([('Ví dụ từ dữ liệu thật: ', True, False, WHITE, 9.4),
              ('Trung bình một ca gian lận là ', False, False, TEXT_PRIMARY, 9.4),
              ('123,87 EUR', True, False, RED_BRIGHT, 9.4),
              (' (tối đa ', False, False, TEXT_PRIMARY, 9.4),
              ('2.125,87 EUR', True, False, RED_BRIGHT, 9.4),
              (') — thiệt hại gấp ', False, False, TEXT_PRIMARY, 9.4),
              ('25× đến 425×', True, False, WHITE, 9.4),
              (' chi phí gọi xác minh c = 5 EUR.', False, False, TEXT_PRIMARY, 9.4)], space_after=0),
    ], line_spacing=1.14, margin_lr=0.02, margin_tb=0.02)

    # FP box
    add_rect(s, 0.58, 5.76, 5.96, 1.10, fill=AMBER_DARK_BG, border=AMBER, border_pt=1.0, rounded=True)
    add_textbox(s, 0.68, 5.82, 5.76, 0.98, [
        rich([('CHI PHÍ CẢNH BÁO NHẦM (FP) — Phí xử lý c ∈ {2; 5; 10} EUR', True, False, AMBER_BRIGHT, 10.2)], space_after=3),
        rich([('Tốn nhân lực xác minh, gây phiền chủ thẻ & mất doanh thu merchant. Ví dụ: gắn cờ nhầm ca thử thẻ ',
               False, False, TEXT_PRIMARY, 9.4),
              ('1,00 EUR', True, False, WHITE, 9.4),
              (' với phí c = ', False, False, TEXT_PRIMARY, 9.4),
              ('10 EUR', True, False, AMBER_BRIGHT, 9.4),
              (' → ngân hàng ', False, False, TEXT_PRIMARY, 9.4),
              ('lỗ ròng 9,00 EUR/ca', True, False, AMBER_BRIGHT, 9.4), ('.', False, False, TEXT_PRIMARY, 9.4)], space_after=0),
    ], line_spacing=1.14, margin_lr=0.02, margin_tb=0.02)

    # Right Card: Mục tiêu & Vì sao không dùng Accuracy
    add_card(s, 6.85, 2.34, 6.03, 4.66, 'Mục tiêu Hệ thống & Lựa chọn Chỉ số Đánh giá', accent_color=RED_FRAUD)

    add_rect(s, 7.00, 2.74, 5.73, 1.50, fill=RED_DARK_BG, border=RED_FRAUD, border_pt=1.0, rounded=True)
    add_textbox(s, 7.12, 2.80, 5.49, 1.38, [
        rich([('BẪY ACCURACY TRÊN DỮ LIỆU MẤT CÂN BẰNG', True, False, RED_BRIGHT, 10.6)], space_after=3),
        rich([('• Tập gốc chỉ có ', False, False, TEXT_PRIMARY, 9.6),
              ('492 / 284.807 = 0,1727%', True, False, RED_BRIGHT, 9.6),
              (' giao dịch gian lận.', False, False, TEXT_PRIMARY, 9.6)], space_after=2),
        rich([('• Mô hình ngây thơ ', False, False, TEXT_PRIMARY, 9.6),
              ('"luôn đoán hợp lệ (ŷ = 0)"', True, True, CYAN, 9.6), (' đạt ngay:', False, False, TEXT_PRIMARY, 9.6)], space_after=2),
        rich([('  Accuracy = 1 − 492/284.807 = 99,8273%', True, False, WHITE, 10.6),
              ('  nhưng bỏ lọt 100% gian lận (AP = 0,0017)!', False, False, RED_BRIGHT, 9.4)], space_after=0),
    ], line_spacing=1.14, margin_lr=0.02, margin_tb=0.02)

    add_rect(s, 7.00, 4.38, 5.73, 2.48, fill=BLUE_SOFT_BG, border=CYAN, border_pt=1.0, rounded=True)
    add_textbox(s, 7.12, 4.44, 5.49, 2.36, [
        rich([('MỤC TIÊU & CHỈ SỐ CHÍNH: AP (Average Precision)', True, False, CYAN, 10.8)], space_after=4),
        rich([('  AP = ∑ₖ (Rₖ − Rₖ₋₁) Pₖ', True, False, WHITE, 10.8, FONT_MATH),
              ('  — đo trực tiếp chất lượng xếp hạng trên lớp thiểu số; cực nhạy với cảnh báo nhầm FP.',
               False, False, TEXT_PRIMARY, 9.4)], space_after=8),
        rich([('HỆ THỐNG CHỈ SỐ BỔ TRỢ:', True, False, BLUE_BRIGHT, 9.8)], space_after=3),
        rich([('• ROC-AUC:', True, False, WHITE, 9.4), (' đánh giá tách lớp tổng thể (đối chứng nghịch lý R1).', False, False, GRAY_LIGHT, 9.4)], space_after=2),
        rich([('• Precision@k & Recall@k (0,1%; 0,5%; 1%):', True, False, WHITE, 9.4), (' bám sát giới hạn nhân lực kiểm soát.', False, False, GRAY_LIGHT, 9.4)], space_after=2),
        rich([('• Chi phí R2 (EUR) & Brier Score:', True, False, WHITE, 9.4), (' tối ưu thiệt hại tài chính & độ tin cậy p(y=1|x).', False, False, GRAY_LIGHT, 9.4)], space_after=0),
    ], line_spacing=1.14, margin_lr=0.02, margin_tb=0.02)

    add_notes(s, (
        "Slide 2: Trình bày bối cảnh nghiệp vụ và sơ đồ 5 bước Giao dịch -> Phân tích rủi ro -> Chấm điểm -> Cảnh báo -> Xử lý. "
        "Giải thích chi phí bất đối xứng bằng số liệu thật từ dữ liệu sạch (TB gian lận 123,87 EUR, max 2.125,87 EUR vs c=2,5,10 EUR) "
        "và bẫy Accuracy 99,8273% khi đoán toàn 0, dẫn tới việc chọn AP làm chỉ số chính."
    ))


# =============================================================================
# SLIDE 3 – BỘ DỮ LIỆU VÀ PHÂN TÍCH DỮ LIỆU (EDA)
# =============================================================================
def build_slide_3(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 3, 15, 'PHẦN 1 · DỮ LIỆU & EDA',
                      'Bộ dữ liệu ULB & Phân tích Khám phá Dữ liệu (EDA)',
                      'Phần 1 · Dữ liệu', kicker_color=CYAN)

    # Top Data Specification Bar
    add_rect(s, 0.45, 0.94, 12.43, 0.66, fill=NAVY_CARD, border=CYAN, border_pt=0.9, rounded=True)
    add_rect(s, 0.45, 0.94, 0.08, 0.66, fill=CYAN)
    add_textbox(s, 0.62, 0.98, 12.16, 0.58, [
        rich([
            ('Nguồn & Toàn vẹn: ', True, False, CYAN, 9.6),
            ('Credit Card Fraud Detection (ULB & Worldline [4], DbCL v1.0) · Kaggle / OpenML ID 1597 · '
             'Tải 28/11/2026 · 143,84 MB · SHA-256: 76274b69...551a89', False, False, TEXT_PRIMARY, 9.4),
        ], space_after=2),
        rich([
            ('Quy mô & Thuộc tính: ', True, False, CYAN, 9.6),
            ('284.807 giao dịch (48 giờ, 09/2013) · ', False, False, TEXT_PRIMARY, 9.4),
            ('492 gian lận (0,1727% ≈ 0,172%)', True, False, RED_BRIGHT, 9.4),
            (' · 0 giá trị thiếu (NaN) · Biến: ', False, False, TEXT_PRIMARY, 9.4),
            ('Time', True, False, BLUE_BRIGHT, 9.4), (' (0–172.792s), ', False, False, GRAY_LIGHT, 9.3),
            ('V1–V28', True, False, BLUE_BRIGHT, 9.4), (' (PCA ẩn danh), ', False, False, GRAY_LIGHT, 9.3),
            ('Amount', True, False, BLUE_BRIGHT, 9.4), (' (EUR), ', False, False, GRAY_LIGHT, 9.3),
            ('Class', True, False, BLUE_BRIGHT, 9.4), (' ∈ {0,1}.', False, False, GRAY_LIGHT, 9.3),
        ], space_after=0),
    ], line_spacing=1.14, margin_lr=0.0, margin_tb=0.0)

    # Middle 2 EDA Charts
    add_figure_card(
        s, 0.45, 1.68, 5.85, 3.00,
        'Hình 1.1: Phân phối nhãn mất cân bằng nghiêm trọng (599 : 1)',
        os.path.join(FIG_DIR, 'fig1_class_distribution.png'),
        accent_color=RED_FRAUD,
        caption='Sau loại 1.081 bản ghi trùng: còn 283.726 GD, trong đó chỉ có 473 ca gian lận (0,1667%).'
    )
    add_figure_card(
        s, 6.45, 1.68, 6.43, 3.00,
        'Hình 1.2: Phân phối số tiền Amount (EUR) theo nhãn (thang log)',
        os.path.join(FIG_DIR, 'fig2_amount_by_class.png'),
        accent_color=AMBER,
        caption='Median gian lận (9,82 €) < hợp lệ (22,00 €) do card testing; nhưng Mean cao hơn (123,87 vs 88,41 €).'
    )

    # Bottom 3 Insight Cards
    # Card 1: Mất cân bằng & Thời gian
    add_card(s, 0.45, 4.78, 3.98, 2.24, 'Mất cân bằng & Phân bố Giờ (Hình 1.3)', accent_color=RED_FRAUD)
    add_textbox(s, 0.56, 5.14, 3.76, 1.82, [
        rich([('• Mất cân bằng cực độ: ', True, False, RED_BRIGHT, 9.4),
              ('492/284.807 = 0,1727% gốc (473/283.726 = 0,1667% sạch → 599:1).', False, False, TEXT_PRIMARY, 9.1)], space_after=4),
        rich([('• Chu kỳ ngày/đêm: ', True, False, CYAN, 9.4),
              ('Mật độ hợp lệ chạm đáy 0–6h (~0,012) xác nhận Time=0 là nửa đêm; ', False, False, TEXT_PRIMARY, 9.1),
              ('24,3% gian lận', True, False, AMBER_BRIGHT, 9.1), (' xảy ra lúc 0–6h.', False, False, TEXT_PRIMARY, 9.1)], space_after=4),
        rich([('• Tỉ lệ gian lận thay đổi theo thời gian: ', True, False, CYAN, 9.4),
              ('Train 0,2009% → Val 0,1004% → Test 0,1304%.', False, False, GRAY_LIGHT, 9.0)], space_after=0),
    ], line_spacing=1.14, margin_lr=0.02, margin_tb=0.0)

    # Card 2: Thiếu & Ngoại lai IQR
    add_card(s, 4.58, 4.78, 4.10, 2.24, 'Giá trị Thiếu & Ngoại lai IQR (Train)', accent_color=AMBER)
    add_textbox(s, 4.68, 5.14, 3.90, 1.82, [
        rich([('• Giá trị thiếu: ', True, False, GREEN_BRIGHT, 9.4),
              ('0 NaN trên cả 31 cột (sạch tuyệt đối).', False, False, TEXT_PRIMARY, 9.1)], space_after=4),
        rich([('• Ngoại lai Amount: ', True, False, AMBER_BRIGHT, 9.4),
              ('Lệch phải mạnh (0 → 25.691,16 €); ', False, False, TEXT_PRIMARY, 9.1),
              ('11,05%', True, False, WHITE, 9.1), (' tập Train vượt ngưỡng IQR 184,16 €.', False, False, TEXT_PRIMARY, 9.1)], space_after=4),
        rich([('• Ngoại lai V1–V28: ', True, False, CYAN, 9.4),
              ('V14 (5,51%), V2 (5,01%), V17 (2,74%), V1 (2,52%) → giữ nguyên vì chính là tín hiệu gian lận!', False, False, GRAY_LIGHT, 9.0)], space_after=0),
    ], line_spacing=1.14, margin_lr=0.02, margin_tb=0.0)

    # Card 3: Tương quan & Top Fisher
    add_card(s, 8.83, 4.78, 4.05, 2.24, 'Tương quan & Top Fisher (Hình 1.4–1.5)', accent_color=BLUE_TECH)
    add_textbox(s, 8.93, 5.14, 3.85, 1.82, [
        rich([('• V1–V28 trực giao: ', True, False, CYAN, 9.4),
              ('|r| ngoài đường chéo TB = ', False, False, TEXT_PRIMARY, 9.1),
              ('0,0293', True, False, WHITE, 9.1), (', xác nhận đúng là thành phần chính PCA.', False, False, TEXT_PRIMARY, 9.1)], space_after=4),
        rich([('• Dư thừa với Amount: ', True, False, AMBER_BRIGHT, 9.4),
              ('r(V2, Amount) = −0,5474; r(V20, Amount) = +0,4341; r(V5, Amount) = −0,3789.', False, False, TEXT_PRIMARY, 9.0)], space_after=4),
        rich([('• Top Fisher (Train): ', True, False, GREEN_BRIGHT, 9.4),
              ('V17 (93,34), V14 (62,16), V12 (40,83); ngược lại V25 (0,0004) rất yếu.', False, False, GRAY_LIGHT, 9.0)], space_after=0),
    ], line_spacing=1.14, margin_lr=0.02, margin_tb=0.0)

    add_notes(s, (
        "Slide 3: Dữ liệu ULB (Kaggle/OpenML 1597, DbCL v1.0, 143,84 MB, SHA-256 kiểm chứng, 0 NaN). "
        "Làm nổi bật mất cân bằng nghiêm trọng (0,1727% gốc -> 0,1667% sau lọc trùng, 599:1), phân tích Amount lệch phải "
        "(11,05% ngoại lai IQR nhưng không xóa để giữ tín hiệu card testing 9,82 EUR và ca lớn 2.125,87 EUR), phân bố giờ (24,3% gian lận lúc 0-6h) "
        "và ma trận tương quan (|r| V1-V28 = 0,0293; Top Fisher V17, V14, V12)."
    ))


# =============================================================================
# SLIDE 4 – TIỀN XỬ LÝ VÀ PHƯƠNG PHÁP CHIA DỮ LIỆU
# =============================================================================
def build_slide_4(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 4, 15, 'PHẦN 1 · TIỀN XỬ LÝ & CHIA DỮ LIỆU',
                      'Tiền xử lý, Chia 60/20/20 Theo Thời gian & Chống Data Leakage',
                      'Phần 1 · Dữ liệu', kicker_color=BLUE_TECH, kicker_text_color=WHITE)

    # Top 3 Preprocessing cards (strictly matching src/data_prep.py & src/features.py)
    prep_cards = [
        ('1. Xử lý Bản ghi Trùng lặp', RED_FRAUD, [
            rich([('• Phát hiện trên cả 31 cột (', False, False, TEXT_PRIMARY, 9.3),
                  ('df.duplicated()', True, False, CYAN, 9.2, FONT_MONO), ('): ', False, False, TEXT_PRIMARY, 9.3),
                  ('1.081 dòng trùng', True, False, RED_BRIGHT, 9.4), (' (19 gian lận + 1.062 hợp lệ).', False, False, TEXT_PRIMARY, 9.2)], space_after=3),
            rich([('• Loại bỏ ', False, False, TEXT_PRIMARY, 9.2),
                  ('TRƯỚC khi chia tập', True, False, GREEN_BRIGHT, 9.2),
                  (' → còn ', False, False, TEXT_PRIMARY, 9.2), ('283.726 GD', True, False, WHITE, 9.2),
                  (' duy nhất (473 gian lận), chặn tuyệt đối bản sao nằm chéo 2 tập.', False, False, TEXT_PRIMARY, 9.2)], space_after=0),
        ]),
        ('2. Chuẩn hóa Time & Amount', CYAN, [
            rich([('• Amount: ', True, False, CYAN, 9.3),
              ('nén lệch phải bằng ', False, False, TEXT_PRIMARY, 9.2),
              ('log1p(Amount)', True, False, WHITE, 9.1, FONT_MONO),
              (' rồi z-score (ddof=1) chỉ fit trên Train (', False, False, TEXT_PRIMARY, 9.2),
              ('μ=3,1436; σ=1,6567', True, False, BLUE_BRIGHT, 9.2), (').', False, False, TEXT_PRIMARY, 9.2)], space_after=3),
            rich([('• Time: ', True, False, CYAN, 9.3),
              ('sắp xếp tăng dần để chia tập; thay thế Time thô bằng ', False, False, TEXT_PRIMARY, 9.2),
              ('hour_sin/cos, is_night, tx_density_600s', True, False, GREEN_BRIGHT, 9.1),
              (' rồi z-score từ Train.', False, False, TEXT_PRIMARY, 9.2)], space_after=0),
        ]),
        ('3. Xử lý V1–V28 Theo Phân tích', GREEN, [
            rich([('• Giữ nguyên đủ ', False, False, TEXT_PRIMARY, 9.3),
              ('28 thành phần V1–V28', True, False, GREEN_BRIGHT, 9.3),
              (' (không loại bỏ V đuôi vì mang tín hiệu phần dư cho PCA SPE & MLP).', False, False, TEXT_PRIMARY, 9.1)], space_after=3),
            rich([('• Chuẩn hóa lại ', False, False, TEXT_PRIMARY, 9.2),
              ('z-score trên Train', True, False, WHITE, 9.2),
              (' đồng nhất phương sai (cắt số điều kiện Hessian κ_H ', False, False, TEXT_PRIMARY, 9.1),
              ('140×', True, False, AMBER_BRIGHT, 9.2), (': 7,27×10⁵ → 5.177,9).', False, False, TEXT_PRIMARY, 9.1)], space_after=0),
        ]),
    ]
    for i, (ct, col, clines) in enumerate(prep_cards):
        cx = 0.45 + i * 4.20
        add_card(s, cx, 0.96, 4.03, 1.54, ct, accent_color=col)
        add_textbox(s, cx + 0.08, 1.32, 3.87, 1.12, clines, line_spacing=1.14, margin_lr=0.02, margin_tb=0.0)

    # Middle Visual Timeline Diagram: Time-ordered Split (No Shuffling)
    add_card(s, 0.45, 2.62, 12.43, 1.66,
             'Sơ đồ Chia Dữ liệu Theo Thứ tự Thời gian — KHÔNG Xáo trộn (df.sort_values("Time"))',
             accent_color=CYAN)

    # Proportional segments: 60% (7.26 in), 20% (2.42 in), 20% (2.42 in) -> total 12.10 in
    segs = [
        (0.60, 7.20, BLUE_TECH, 'TRAIN (60%) · 170.235 GD', '342 gian lận (0,2009%) · Time: 0 → 120.392s\nFit z-score, Mahalanobis, MyPCA/LDA, Chọn biến & Huấn luyện'),
        (7.86, 2.46, AMBER, 'VAL (20%) · 56.745 GD', '57 gian lận (0,1004%) · 120.393 → 145.233s\nEarly Stopping, Chọn siêu tham số & Ngưỡng τ*'),
        (10.38, 2.35, RED_FRAUD, 'TEST (20%) · 56.746 GD', '74 gian lận (0,1304%) · 145.234 → 172.792s\nKHÓA KÍN — Mở duy nhất 1 lần ở Chương 6'),
    ]
    for sx, sw, col, s_top, s_bot in segs:
        add_rect(s, sx, 3.04, sw, 1.06, fill=NAVY_ELEV, border=col, border_pt=1.3, rounded=True)
        add_rect(s, sx, 3.04, sw, 0.30, fill=col)
        t_col = NAVY_BG if col == AMBER else WHITE
        add_textbox(s, sx + 0.06, 3.05, sw - 0.12, 0.28, [
            rich([(s_top, True, False, t_col, 9.5)], space_after=0, align=PP_ALIGN.CENTER)
        ], valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)
        add_textbox(s, sx + 0.08, 3.38, sw - 0.16, 0.68, [
            rich([(s_bot, False, False, TEXT_PRIMARY, 8.6)], space_after=0, align=PP_ALIGN.CENTER)
        ], valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15, margin_lr=0.0, margin_tb=0.0)

    # Bottom Left: split_summary.csv table
    add_card(s, 0.45, 4.40, 6.35, 2.62, 'Bảng 1.4: Thống kê Số lượng & Tỉ lệ Gian lận Từng Tập (split_summary.csv)', accent_color=GREEN)
    df_sp = d['split']
    sp_rows = []
    roles_sp = ['Học tham số & Fit biến đổi', 'Chọn siêu tham số & Ngưỡng', 'Đánh giá cuối (Mở 1 lần)']
    for idx, (_, r) in enumerate(df_sp.iterrows()):
        nm = str(r['Tập']) if 'Tập' in r else str(r.iloc[0])
        sp_rows.append([
            nm, fmt_int_vn(r['n']), fmt_int_vn(r['n_fraud']),
            fmt_vn(r['tỉ_lệ_%'], 4) + '%',
            f"[{fmt_int_vn(r['Time_min'])}; {fmt_int_vn(r['Time_max'])}]",
            roles_sp[idx]
        ])
    sp_rows.append(['Tổng sạch', '283.726', '473', '0,1667%', '[0; 172.792]', '1.081 trùng đã lọc trước chia'])
    add_styled_table(
        s, 0.57, 4.78, 6.11, 0.34,
        ['Tập', 'Số GD (n)', 'Gian lận', 'Tỉ lệ', 'Khoảng Time (s)', 'Vai trò trong Pipeline'],
        sp_rows,
        col_widths=[0.80, 0.85, 0.72, 0.76, 1.32, 1.66],
        font_size=8.1, header_size=8.2,
        highlight_rows={2: (RED_DARK_BG, RED_BRIGHT, True), 3: (GREEN_DARK_BG, GREEN_BRIGHT, True)}
    )
    add_textbox(s, 0.57, 6.66, 6.11, 0.30, [
        rich([('Kiểm tra assert: ', True, False, GREEN_BRIGHT, 8.6),
              ('Train.Time_max (120.392) < Val.Time_min (120.393) & Val.Time_max (145.233) < Test.Time_min (145.234).',
               False, False, GRAY_LIGHT, 8.5)], space_after=0)
    ], margin_lr=0.0, margin_tb=0.0)

    # Bottom Right: Anti-Data Leakage Principles
    add_card(s, 6.95, 4.40, 5.93, 2.62, 'Chiến lược Chống Rò rỉ Dữ liệu (Anti-Data Leakage)', accent_color=RED_FRAUD)
    add_textbox(s, 7.08, 4.76, 5.67, 2.18, [
        rich([('1. Không xáo trộn ngẫu nhiên: ', True, False, CYAN, 9.5),
              ('Thực tế mô hình chỉ học từ quá khứ để dự báo tương lai; xáo trộn làm rò rỉ mẫu cùng thời điểm sang Val/Test.', False, False, TEXT_PRIMARY, 9.1)], space_after=4),
        rich([('2. Fit duy nhất trên Train: ', True, False, CYAN, 9.5),
              ('Scaler (μ, σ), tâm hợp lệ Mahalanobis (μ₀, Σ₀), MyPCA, MyLDA, Fisher-15, L1-ISTA & SMOTE/Undersampling đều chỉ chạy trên Train sau khi đã chia.', False, False, TEXT_PRIMARY, 9.1)], space_after=4),
        rich([('3. Mật độ nhân quả chặt: ', True, False, CYAN, 9.5),
              ('tx_density_600s dùng ', False, False, TEXT_PRIMARY, 9.1),
              ('searchsorted(..., side="left")', True, False, GREEN_BRIGHT, 9.0, FONT_MONO),
              (' chỉ đếm cửa sổ [t−600s, t).', False, False, TEXT_PRIMARY, 9.1)], space_after=4),
        rich([('4. Lưu ý minh bạch: ', True, False, AMBER_BRIGHT, 9.5),
              ('V1–V28 đã qua PCA toàn cục bởi Worldline trước khi công bố → ghi nhận ở Hạn chế.', False, False, GRAY_LIGHT, 9.0)], space_after=0),
    ], line_spacing=1.14, margin_lr=0.02, margin_tb=0.0)

    add_notes(s, (
        "Slide 4: Trình bày đúng chuẩn code data_prep.py và features.py: (1) Loại 1.081 bản trùng trước khi chia còn 283.726 GD; "
        "(2) Chuẩn hóa log1p(Amount)+z-score, chuyển Time thành đặc trưng chu kỳ/mật độ nhân quả rồi z-score; "
        "(3) Giữ nguyên toàn bộ V1-V28 và chuẩn hóa lại z-score trên Train giúp giảm 140x số điều kiện Hessian; "
        "(4) Chia cứng 60/20/20 theo Time tăng dần (342 / 57 / 74 ca gian lận) và khóa Test mở 1 lần."
    ))


# =============================================================================
# SLIDE 5 – TỔNG QUAN KIẾN TRÚC VÀ PHƯƠNG PHÁP NGHIÊN CỨU
# =============================================================================
def build_slide_5(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 5, 15, 'PHẦN 2 · KIẾN TRÚC & PHƯƠNG PHÁP',
                      'Tổng quan Quy trình Nghiên cứu & 4 Nhóm Phương pháp Cốt lõi',
                      'Phần 2 · Phương pháp', kicker_color=CYAN)

    # Full 8-step Pipeline Architecture (2 rows x 4 boxes connected cleanly)
    add_textbox(s, 0.45, 0.94, 12.43, 0.24, [
        rich([('QUY TRÌNH TOÀN TRÌNH TÁI LẬP BẰNG 1 LỆNH (run_all.py --seed 2037)', True, False, CYAN, 9.8)], space_after=0)
    ], margin_lr=0.0, margin_tb=0.0)

    pipe_top = [
        ('1. Dữ liệu đầu vào', 'creditcard.csv\n284.807 × 31 (ULB)', BLUE_TECH),
        ('2. Khám phá EDA', '599:1, Amount lệch\nTime 0–6h, Fisher', CYAN),
        ('3. Tiền xử lý', 'Lọc 1.081 trùng\nSplit 60/20/20 · z-score', GREEN),
        ('4. Xây dựng đặc trưng', '+6 biến mới (34 chiều)\nMyPCA / MyLDA / L1', BLUE_TECH),
    ]
    pipe_bot = [
        ('8. Cảnh báo & Giám sát', 'Bắt Top k · Bayes [4]\nTheo dõi PSI Drift', RED_FRAUD),
        ('7. Lựa chọn ngưỡng', 'Cost(τ) c ∈ {2; 5; 10}\nτ*_val vs τ_F1 vs Bayes', AMBER),
        ('6. Đánh giá (Test 1 lần)', 'AP (chính), ROC, R@k\nBoot CI, DeLong, McNemar', GREEN),
        ('5. Huấn luyện mô hình', 'LR-GD, PLA/Pocket,\nMLP/BP, PCA Anomaly', CYAN),
    ]
    for i, (pt, pd_txt, col) in enumerate(pipe_top):
        px = 0.45 + i * 3.16
        add_rect(s, px, 1.22, 2.95, 0.88, fill=NAVY_CARD, border=col, border_pt=1.2, rounded=True)
        add_rect(s, px, 1.22, 0.065, 0.88, fill=col)
        add_textbox(s, px + 0.12, 1.27, 2.75, 0.78, [
            rich([(pt, True, False, col, 10.0)], space_after=2),
            rich([(pd_txt, False, False, TEXT_PRIMARY, 8.7)], space_after=0),
        ], valign=MSO_ANCHOR.MIDDLE, line_spacing=1.12, margin_lr=0.0, margin_tb=0.0)
        if i < 3:
            arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(px + 2.99), Inches(1.57), Inches(0.13), Inches(0.18))
            arr.fill.solid(); arr.fill.fore_color.rgb = CYAN; arr.line.fill.background()

    # Down arrow connecting step 4 -> step 5
    d_arr = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(11.30), Inches(2.14), Inches(0.18), Inches(0.16))
    d_arr.fill.solid(); d_arr.fill.fore_color.rgb = CYAN; d_arr.line.fill.background()

    for i, (pt, pd_txt, col) in enumerate(pipe_bot):
        px = 0.45 + i * 3.16
        add_rect(s, px, 2.34, 2.95, 0.88, fill=NAVY_CARD, border=col, border_pt=1.2, rounded=True)
        add_rect(s, px, 2.34, 0.065, 0.88, fill=col)
        add_textbox(s, px + 0.12, 2.39, 2.75, 0.78, [
            rich([(pt, True, False, col, 10.0)], space_after=2),
            rich([(pd_txt, False, False, TEXT_PRIMARY, 8.7)], space_after=0),
        ], valign=MSO_ANCHOR.MIDDLE, line_spacing=1.12, margin_lr=0.0, margin_tb=0.0)
        if i < 3:
            arr = s.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(px + 2.99), Inches(2.69), Inches(0.13), Inches(0.18))
            arr.fill.solid(); arr.fill.fore_color.rgb = AMBER; arr.line.fill.background()

    # 4 Method Columns below (Clearly distinguishing Supervised vs Unsupervised PCA)
    add_textbox(s, 0.45, 3.36, 12.43, 0.24, [
        rich([('KẾT NỐI 4 CHƯƠNG KIẾN THỨC & PHÂN BIỆT HỌC CÓ GIÁM SÁT VS PHÁT HIỆN BẤT THƯỜNG',
               True, False, WHITE, 9.8)], space_after=0)
    ], margin_lr=0.0, margin_tb=0.0)

    methods = [
        ('Logistic Regression + GD', 'CÓ GIÁM SÁT · TUYẾN TÍNH', 'Ch.1 · optim_linear.py', BLUE_TECH, [
            rich([('• Hàm mất mát: ', True, False, CYAN, 9.0), ('BCE trọng số lớp + L₂ (không phạt bias).', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
            rich([('• Bộ tối ưu tự cài: ', True, False, CYAN, 9.0), ('Batch GD, SGD, Mini-batch, Momentum, Nesterov NAG & Adam.', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
            rich([('• Vai trò: ', True, False, GREEN_BRIGHT, 9.0), ('Xác suất nền giải thích được; đạt AP_test = 0,7740.', False, False, GRAY_LIGHT, 8.8)], space_after=0),
        ]),
        ('Perceptron PLA & Pocket', 'CÓ GIÁM SÁT · BIÊN CỨNG', 'Ch.2 · perceptron.py', AMBER, [
            rich([('• Quy ước Đề: ', True, False, AMBER_BRIGHT, 9.0), ('x̃=(x,1), y∈{±1}, w̃₀=0, lỗi khi y·w̃ᵀx̃ ≤ 0.', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
            rich([('• PLA vs Pocket: ', True, False, AMBER_BRIGHT, 9.0), ('Pocket lưu w̃_best có E_in nhỏ nhất tránh bị lớp 99,8% kéo lệch.', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
            rich([('• Vai trò: ', True, False, GREEN_BRIGHT, 9.0), ('Kiểm chứng phi khả tách (LP) & giới hạn biên thẳng.', False, False, GRAY_LIGHT, 8.8)], space_after=0),
        ]),
        ('Mạng Neural MLP + BP', 'CÓ GIÁM SÁT · PHI TUYẾN', 'Ch.3 · mlp.py', GREEN, [
            rich([('• Kiến trúc: ', True, False, GREEN_BRIGHT, 9.0), ('34→64→32→1, ReLU/Tanh/Sigmoid, He/Xavier, Sigmoid ra.', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
            rich([('• Huấn luyện: ', True, False, GREEN_BRIGHT, 9.0), ('Lan truyền ngược BP1–BP4, mini-batch phân tầng, Adam/ES/L2/Drop.', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
            rich([('• Vai trò: ', True, False, CYAN, 9.0), ('Uốn biên phi tuyến giải bài toán kiểu XOR; AP_test = 0,8030.', False, False, GRAY_LIGHT, 8.8)], space_after=0),
        ]),
        ('PCA Phát hiện Bất thường', 'KHÔNG GIÁM SÁT · R4', 'Ch.4 · features.py & evaluate.py', RED_FRAUD, [
            rich([('• Huấn luyện 1 lớp: ', True, False, RED_BRIGHT, 9.0), ('MyPCA chỉ fit trên giao dịch HỢP LỆ Train (không cần nhãn gian lận).', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
            rich([('• 2 Thống kê: ', True, False, RED_BRIGHT, 9.0), ('SPE (Q) đo phần dư trực giao & Hotelling T² dọc trục chính.', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
            rich([('• Vai trò: ', True, False, AMBER_BRIGHT, 9.0), ('Bắt gian lận zero-day không nhãn (SPE đạt F1=0,7320, R@1%=77%).', False, False, GRAY_LIGHT, 8.8)], space_after=0),
        ]),
    ]
    for i, (mt, badge, ref_src, col, mlines) in enumerate(methods):
        mx = 0.45 + i * 3.16
        add_card(s, mx, 3.66, 2.95, 3.34, mt, accent_color=col, title_size=10.4)
        add_pill(s, mx + 0.12, 4.04, 2.71, 0.23, badge, fill=col,
                 text_color=NAVY_BG if col != BLUE_TECH else WHITE, font_size=8.0)
        add_textbox(s, mx + 0.12, 4.30, 2.71, 0.22, [
            rich([(ref_src, True, True, GRAY_MUTED, 8.2)], space_after=0)
        ], margin_lr=0.0, margin_tb=0.0)
        add_textbox(s, mx + 0.08, 4.56, 2.79, 2.34, mlines, line_spacing=1.16, margin_lr=0.02, margin_tb=0.0)

    add_notes(s, (
        "Slide 5: Trình bày sơ đồ 8 bước toàn trình của pipeline run_all.py và giới thiệu 4 phương pháp chính gắn với 4 chương học phần. "
        "Nhấn mạnh ranh giới phương pháp luận: 3 mô hình đầu (Logistic, PLA/Pocket, MLP) là học có giám sát dùng nhãn gian lận, "
        "còn PCA Anomaly (SPE & T²) là học không giám sát chỉ học phân phối giao dịch hợp lệ."
    ))


# =============================================================================
# SLIDE 6 – GRADIENT DESCENT VÀ LOGISTIC REGRESSION
# =============================================================================
def build_slide_6(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 6, 15, 'PHẦN 2 · CHƯƠNG 1: GRADIENT DESCENT',
                      'Gradient Descent & Hồi quy Logistic Trọng số Lớp',
                      'Phần 2 · Phương pháp', kicker_color=BLUE_TECH, kicker_text_color=WHITE)

    # Top Left: Sơ đồ quy trình cập nhật trọng số + Giải thích BCE trọng số lớp
    add_card(s, 0.45, 0.94, 6.22, 3.04, 'Quy trình Cập nhật Trọng số & BCE Trọng số Lớp (optim_linear.py)', accent_color=CYAN)

    # 4-box compact weight update diagram
    upd_steps = [
        ('1. Dự báo', 'z = X̃w̃\nŷ = σ(z)', BLUE_TECH),
        ('2. Sai số cân bằng', 'r = c ⊙ (ŷ − y)\nc₁ ≈ 249, c₀ ≈ 0,5', RED_FRAUD),
        ('3. Gradient + L₂', '∇J = (1/n)X̃ᵀr\n+ λ₂[wᵀ, 0]ᵀ', CYAN),
        ('4. Cập nhật w̃', 'GD / SGD / MB\nMom / NAG / Adam', GREEN),
    ]
    for i, (ut, ud, col) in enumerate(upd_steps):
        ux = 0.58 + i * 1.51
        add_rect(s, ux, 1.32, 1.39, 0.84, fill=NAVY_ELEV, border=col, border_pt=1.0, rounded=True)
        add_textbox(s, ux + 0.04, 1.35, 1.31, 0.78, [
            rich([(ut, True, False, col, 8.6)], space_after=1, align=PP_ALIGN.CENTER),
            rich([(ud, False, False, TEXT_PRIMARY, 7.8)], space_after=0, align=PP_ALIGN.CENTER),
        ], valign=MSO_ANCHOR.MIDDLE, line_spacing=1.08, margin_lr=0.0, margin_tb=0.0)
        if i < 3:
            a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(ux + 1.40), Inches(1.66), Inches(0.09), Inches(0.14))
            a.fill.solid(); a.fill.fore_color.rgb = CYAN; a.line.fill.background()

    add_textbox(s, 0.58, 2.24, 5.96, 1.68, [
        rich([('• Hàm mất mát BCE có trọng số + L₂ (không phạt bias b):', True, False, CYAN, 9.3)], space_after=2),
        rich([('  J(w̃) = −(1/n) ∑ c_{yᵢ}[yᵢ ln ŷᵢ + (1−yᵢ) ln(1−ŷᵢ)] + (λ₂/2)‖w‖₂²',
               True, False, WHITE, 9.2)], space_after=4),
        rich([('• Vì sao cần trọng số lớp c_c = n/(2n_c)? ', True, False, AMBER_BRIGHT, 9.3),
              ('Khi 99,8% mẫu là hợp lệ, BCE không trọng số sẽ bỏ qua 0,2% ca gian lận để giảm loss nhanh; c₁ ≈ 249 giúp cân bằng tổng đóng góp gradient hai lớp.',
               False, False, TEXT_PRIMARY, 8.8)], space_after=4),
        rich([('• Công thức cập nhật Momentum (Slide Ch.1): ', True, False, GREEN_BRIGHT, 9.2),
              ('v ← γv + η∇J(w̃);   w̃ ← w̃ − v   (γ = 0,9)', True, False, WHITE, 9.0)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.02, margin_tb=0.0)

    # Bottom Left: B3.1 + B3.2 + B3.3 Results Table
    add_card(s, 0.45, 4.08, 6.22, 2.94, 'Kết quả Thực nghiệm Tối ưu & Tốc độ học η (b31, b32, b33)', accent_color=GREEN)
    b3_rows = [
        ['Batch GD (B3.1, 15 ep)', '0,100', '15', '0,3416', '0,7747 (chậm nếu ít bước)'],
        ['Mini-batch B=2048 (B3.1)', '0,050', '1.260 (1,41s)', '0,1403', '0,6094 (mượt, ổn định)'],
        ['SGD B=1, 3 ep (B3.1)', '0,0001', '510.705', '0,1448', '0,4917 (nhiễu do c₁≈249)'],
        ['Batch GD 300b (B3.2)', '0,050', '105b → J≤0,25', '0,1785', '0,7108 (mốc đối chứng)'],
        ['Momentum / NAG (B3.2)', '0,050', '18b → J≤0,25', '0,1371 / 0,1368', '0,7732 (nhanh 5,8× ✓)'],
        ['Adam tự cài (B3.2→B3.4)', '0,050', '19b → J≤0,25', '0,1337', '0,7132 (300b) → 0,7671 (đầy đủ)'],
    ]
    add_styled_table(
        s, 0.56, 4.42, 6.00, 0.265,
        ['Phương pháp (29 gốc)', 'η', 'Số cập nhật', 'Loss Train', 'AP_val / Nhận xét'],
        b3_rows,
        col_widths=[1.68, 0.56, 1.05, 0.96, 1.75],
        font_size=7.6, header_size=7.8,
        highlight_rows={4: (GREEN_DARK_BG, GREEN_BRIGHT, True), 2: (RED_DARK_BG, RED_BRIGHT, False)}
    )
    add_textbox(s, 0.56, 6.42, 6.00, 0.56, [
        rich([('Tác động z-score (B3.3): ', True, False, CYAN, 8.8),
              ('Chưa chuẩn hóa → ', False, False, TEXT_PRIMARY, 8.7),
              ('κ_H = 7,27×10⁵', True, False, RED_BRIGHT, 8.8),
              (' (phân kỳ ngay ở η=0,01, AP=0,0016). Sau z-score → ', False, False, TEXT_PRIMARY, 8.7),
              ('κ_H = 5.177,9 (giảm 140×)', True, False, GREEN_BRIGHT, 8.8),
              (': η=0,01–0,1 tối ưu (0,7786/0,7638); η=1 dao động (0,7338); η=10 phân kỳ (0,6842).',
               False, False, GRAY_LIGHT, 8.6)], space_after=0)
    ], line_spacing=1.12, margin_lr=0.02, margin_tb=0.0)

    # Right Column: 2 Stacked Charts
    add_figure_card(
        s, 6.82, 0.94, 6.06, 2.98,
        'Hình 4.2: Tốc độ hội tụ Batch GD vs Momentum, Nesterov NAG & Adam',
        os.path.join(FIG_DIR, 'fig_b32_gd_momentum_adam.png'),
        accent_color=BLUE_TECH
    )
    add_figure_card(
        s, 6.82, 4.02, 6.06, 3.00,
        'Hình 4.3: Ảnh hưởng tốc độ học η & chuẩn hóa z-score (độ cong κ_H)',
        os.path.join(FIG_DIR, 'fig_b33_lr_zscore.png'),
        accent_color=RED_FRAUD
    )

    add_notes(s, (
        "Slide 6: Giải thích Logistic Regression + Weighted BCE + L2 (không phạt bias). Lưu ý đúng code optim_linear.py: "
        "MiniBatchGD dùng permutation ngẫu nhiên B=2048; SGD B=1 dao động vì c1≈249; Momentum và Nesterov NAG đạt loss<=0,25 sau "
        "18 bước (nhanh 5,8 lần Batch GD 105 bước). Chuẩn hóa z-score giảm số điều kiện Hessian 140 lần (7,27e5 -> 5.177,9)."
    ))


# =============================================================================
# SLIDE 7 – PERCEPTRON PLA VÀ POCKET
# =============================================================================
def build_slide_7(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 7, 15, 'PHẦN 2 · CHƯƠNG 2: PERCEPTRON',
                      'Thuật toán Perceptron (PLA), Pocket & Khả tách Tuyến tính',
                      'Phần 2 · Phương pháp', kicker_color=AMBER)

    # Top Left: Principle, Update Rule & PLA vs Pocket
    add_card(s, 0.45, 0.94, 5.95, 2.94, 'Nguyên lý, Quy ước & Phân biệt PLA vs Pocket (perceptron.py)', accent_color=AMBER)
    add_textbox(s, 0.57, 1.28, 5.71, 1.94, [
        rich([('• Quy ước Đề bài (B4.1): ', True, False, CYAN, 9.3),
              ('y ∈ {−1, +1} (+1 = gian lận), x̃ = (x, 1), khởi tạo w̃₀ = 0; sai khi ', False, False, TEXT_PRIMARY, 9.0),
              ('y · (w̃ᵀx̃) ≤ 0', True, False, WHITE, 9.1), (' (kể cả g = 0).', False, False, GRAY_LIGHT, 8.8)], space_after=3),
        rich([('• Quy tắc cập nhật: ', True, False, CYAN, 9.3),
              ('w̃ ← w̃ + η · yᵢ · x̃ᵢ', True, False, AMBER_BRIGHT, 9.2),
              ('  (bất biến theo η khi w̃₀=0: sai khác hướng chỉ ', False, False, TEXT_PRIMARY, 8.9),
              ('3,46×10⁻¹⁵', True, False, GREEN_BRIGHT, 9.0), (').', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
        rich([('• PLA vs Pocket: ', True, False, AMBER_BRIGHT, 9.3),
              ('PLA giữ w̃ cuối epoch → dễ bị 99,8% mẫu âm phá hỏng; Pocket đếm lỗi toàn tập sau mỗi bước và giữ ',
               False, False, TEXT_PRIMARY, 8.9),
              ('w̃_best có E_in min', True, False, GREEN_BRIGHT, 9.0), ('.', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
        rich([('• So sánh Logistic (Val 34 biến): ', True, False, BLUE_BRIGHT, 9.3),
              ('PLA 0,4367 < Pocket 0,6996 < Logistic 0,7526', True, False, WHITE, 9.1),
              (' vì J_P = 0 với mẫu đúng sát biên (không mở lề) & dữ liệu tách phi lồi kiểu ', False, False, GRAY_LIGHT, 8.8),
              ('XOR', True, False, RED_BRIGHT, 9.0), ('.', False, False, GRAY_LIGHT, 8.8)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.02, margin_tb=0.0)

    r_lp = d['b42_lp'].iloc[0]
    add_rect(s, 0.57, 3.28, 5.71, 0.48, fill=RED_DARK_BG, border=RED_FRAUD, rounded=True)
    add_textbox(s, 0.65, 3.30, 5.55, 0.44, [
        rich([('Kiểm tra LP (linprog HiGHS, n=' + fmt_int_vn(r_lp['n_checked']) + '): ', True, False, RED_BRIGHT, 8.4),
              ('separable = False (Infeasible)', True, False, WHITE, 8.4),
              (' ⇒ KHÔNG khả tách tuyến tính!', True, False, AMBER_BRIGHT, 8.4)], space_after=0)
    ], valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)

    # Bottom Left: 5-seed Error & Order Sensitivity Table
    add_card(s, 0.45, 3.98, 5.95, 3.04, 'Thực nghiệm 5 Seed: Số lỗi & Thứ tự duyệt (b43_perceptron_multiseed.csv)', accent_color=BLUE_TECH)
    df_ms = d['b43_ms']
    ms_rows = []
    for _, r in df_ms.iterrows():
        ms_rows.append([
            str(r['Thuat_toan']),
            str(r['Loi_train_TB_SD']).replace('.', ','),
            str(r['Loi_val_TB_SD']).replace('.', ','),
            str(r['AP_val_TB_SD']).replace('.', ','),
        ])
    add_styled_table(
        s, 0.57, 4.36, 5.71, 0.34,
        ['Thuật toán / Thiết lập', 'Lỗi Train', 'Lỗi Val', 'AP_val (TB ± SD)'],
        ms_rows,
        col_widths=[2.22, 1.12, 1.02, 1.35],
        font_size=8.0, header_size=8.1,
        highlight_rows={0: (RED_DARK_BG, RED_BRIGHT, False), 3: (GREEN_DARK_BG, GREEN_BRIGHT, True)}
    )
    add_textbox(s, 0.57, 6.26, 5.71, 0.68, [
        rich([('Nhận xét: ', True, False, CYAN, 8.9),
              ('Khi xáo trộn, PLA dao động rất mạnh theo mẫu âm gặp ở cuối epoch (AP_val SD = 0,2100; lỗi Train 236,8 ± 94,0). '
               'Pocket cắt độ lệch chuẩn 10,5× (AP_val = 0,7050 ± 0,0200; Val chỉ 25,4 ± 4,5 lỗi).',
               False, False, TEXT_PRIMARY, 8.5)], space_after=0)
    ], line_spacing=1.13, margin_lr=0.02, margin_tb=0.0)

    # Right Column: 2 Charts (PLA/Pocket errors + 2D Linear vs Nonlinear Separation)
    add_figure_card(
        s, 6.55, 0.94, 6.33, 2.94,
        'Hình 4.4: Diễn biến lỗi PLA (dao động 128–343) vs Pocket (best = 126)',
        os.path.join(FIG_DIR, 'fig_b43_pla_pocket_errors.png'),
        accent_color=AMBER
    )
    add_figure_card(
        s, 6.55, 3.98, 6.33, 3.04,
        'Hình 4.5: Minh họa phân chia 2 lớp trên (V17, V14) — Pocket vs Logistic vs MLP',
        os.path.join(FIG_DIR, 'fig_b44_decision_boundary_2d.png'),
        accent_color=CYAN
    )

    add_notes(s, (
        "Slide 7: Minh họa rõ PLA vs Pocket, LP Infeasible trên 5.342 mẫu (342 fraud + 5.000 legit), ảnh hưởng thứ tự duyệt & chuẩn hóa "
        "(bảng 5 seed b43), kiểm chứng bất biến eta (3,46e-15 khi w0=0), và hình biên quyết định 2D cho thấy cụm gian lận phân bố kiểu XOR "
        "khiến mọi bộ phân lớp tuyến tính đều bị giới hạn — dẫn sang MLP ở Slide 8."
    ))


# =============================================================================
# SLIDE 8 – MẠNG NEURAL NHIỀU LỚP MLP VÀ BACKPROPAGATION
# =============================================================================
def build_slide_8(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 8, 15, 'PHẦN 2 · CHƯƠNG 3: MẠNG NEURAL MLP',
                      'Kiến trúc MLP NumPy, Lan truyền thuận / ngược & Kiểm chứng Gradient',
                      'Phần 2 · Phương pháp', kicker_color=GREEN)

    # TOP: LARGE CLEAR MLP ARCHITECTURE DIAGRAM (Forward & Backprop Flow)
    add_card(s, 0.45, 0.94, 12.43, 2.66,
             'Sơ đồ Kiến trúc MLPNumPy (src/mlp.py · 34 → 64 → 32 → 1) — Luồng Lan truyền Thuận & Ngược BP1–BP4',
             accent_color=GREEN)

    # Forward Banner Arrow (Top)
    add_pill(s, 0.62, 1.32, 3.30, 0.22, '▶ LAN TRUYỀN THUẬN (Z = AW + 1b, A = f(Z))', fill=CYAN, text_color=NAVY_BG, font_size=7.9)
    add_pill(s, 8.88, 1.32, 3.82, 0.22, '◀ LAN TRUYỀN NGƯỢC BP1–BP4 (δ⁽ᴸ⁾ → δ⁽¹⁾)', fill=AMBER, text_color=NAVY_BG, font_size=7.9)

    arch_boxes = [
        ('Tầng Đầu vào', 'A⁽⁰⁾ = X ∈ ℝ^(B×34)', '34 đặc trưng z-score\nMini-batch phân tầng\n(luôn có 2 lớp/lô)', BLUE_TECH),
        ('Tầng Ẩn 1 (64)', 'W⁽¹⁾: 34×64, b⁽¹⁾', 'ReLU (thử Tanh/Sigmoid)\nKhởi tạo He: √(2/n_in)\n(Drop 0,2 trong ablation)', CYAN),
        ('Tầng Ẩn 2 (32)', 'W⁽²⁾: 64×32, b⁽²⁾', 'ReLU + He Init\nĐạo hàm f\'(Z)=1 (z>0)\nChống biến mất grad', CYAN),
        ('Tầng Đầu ra (1)', 'W⁽³⁾: 32×1, Sigmoid', 'ŷ = σ(Z⁽³⁾) ∈ (0,1)\nWeighted BCE (c₁≤50)\n+ L₂ (λ₂=10⁻⁴, trừ b)', RED_FRAUD),
        ('Tối ưu & Kiểm soát', 'Adam / Mom / SGD', 'Adam lr=10⁻³, Early Stop\nGradCheck ≤ 2,8×10⁻⁹\n(6-4-1 & 6-5-3-1)', GREEN),
    ]
    for i, (at, adim, ades, col) in enumerate(arch_boxes):
        ax = 0.62 + i * 2.48
        add_rect(s, ax, 1.62, 2.26, 1.84, fill=NAVY_ELEV, border=col, border_pt=1.3, rounded=True)
        add_rect(s, ax, 1.62, 2.26, 0.28, fill=col)
        t_col = WHITE if col in (BLUE_TECH, RED_FRAUD) else NAVY_BG
        add_textbox(s, ax + 0.04, 1.63, 2.18, 0.26, [
            rich([(at, True, False, t_col, 9.2)], space_after=0, align=PP_ALIGN.CENTER)
        ], valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)
        add_textbox(s, ax + 0.08, 1.94, 2.10, 1.46, [
            rich([(adim, True, False, CYAN if col != RED_FRAUD else RED_BRIGHT, 8.6, FONT_MONO)], space_after=4, align=PP_ALIGN.CENTER),
            rich([(ades, False, False, TEXT_PRIMARY, 8.2)], space_after=0, align=PP_ALIGN.CENTER),
        ], valign=MSO_ANCHOR.TOP, line_spacing=1.14, margin_lr=0.0, margin_tb=0.0)
        if i < 4:
            # Top forward arrow
            af = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(ax + 2.29), Inches(2.22), Inches(0.16), Inches(0.14))
            af.fill.solid(); af.fill.fore_color.rgb = CYAN; af.line.fill.background()
            # Bottom backward arrow (between layers 1..4)
            if i < 3:
                ab = s.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(ax + 2.29), Inches(2.74), Inches(0.16), Inches(0.14))
                ab.fill.solid(); ab.fill.fore_color.rgb = AMBER; ab.line.fill.background()

    # Bottom Left: Arch, Init, Vanishing Gradient & Grad Check summary
    add_card(s, 0.45, 3.70, 6.20, 3.32, 'Khảo sát Kích hoạt, Khởi tạo, Biến mất Gradient & GradCheck (B5.2–B5.3)', accent_color=CYAN)
    mlp_sum_rows = [
        ['[32] ReLU + He', '18', '0,7369', '1 tầng ẩn (ít tham số hơn)'],
        ['[64, 32] ReLU + He', '11', '0,7586', 'Cân bằng (Chọn cho Test B=1024)'],
        ['[64, 32] Tanh + Xavier', '12', '0,7532', '‖∇W₆‖/‖∇W₁‖ = 0,5× (ổn định)'],
        ['[64, 32] Sigmoid + Xavier', '7', '0,7770', '5 tầng sâu: biến mất 670,2×!'],
        ['[64, 32] ReLU + Zeros (0)', '6', '0,0010', 'Khóa chết hoàn toàn δ=0'],
        ['[64, 32] ReLU + Const (0,1)', '18', '0,7475', 'Đối xứng sụp bậc rank-1'],
    ]
    add_styled_table(
        s, 0.56, 4.04, 5.98, 0.255,
        ['Cấu hình trên Val (34 chiều)', 'Ep', 'AP_val', 'Phân tích cơ chế'],
        mlp_sum_rows,
        col_widths=[1.88, 0.42, 0.78, 2.90],
        font_size=7.6, header_size=7.8,
        highlight_rows={1: (GREEN_DARK_BG, GREEN_BRIGHT, True), 3: (AMBER_DARK_BG, AMBER_BRIGHT, False), 4: (RED_DARK_BG, RED_BRIGHT, False)}
    )
    add_textbox(s, 0.56, 5.98, 5.98, 0.98, [
        rich([('• Kiểm tra Gradient Sai phân trung tâm (B5.2): ', True, False, GREEN_BRIGHT, 8.7),
              ('10/10 tham số của ', False, False, TEXT_PRIMARY, 8.6),
              ('6-4-1 (Tanh)', True, False, WHITE, 8.6), (' & ', False, False, TEXT_PRIMARY, 8.6),
              ('6-5-3-1 (Sigmoid)', True, False, WHITE, 8.6),
              (' đạt sai số tương đối ', False, False, TEXT_PRIMARY, 8.6),
              ('2,29×10⁻¹² → 2,80×10⁻⁹ ≤ 10⁻⁶', True, False, GREEN_BRIGHT, 8.7), ('.', False, False, TEXT_PRIMARY, 8.6)], space_after=3),
        rich([('• Chính quy hóa (B5.4): ', True, False, CYAN, 8.7),
              ('Không L2/ES quá khớp (0,9099 vs 0,7364); L2=0,1 thiếu khớp (Loss 0,210); ', False, False, TEXT_PRIMARY, 8.5),
              ('L2=10⁻⁴ + Drop 0,2 + ES đạt 0,7746', True, False, GREEN_BRIGHT, 8.6), ('.', False, False, TEXT_PRIMARY, 8.5)], space_after=0),
    ], line_spacing=1.12, margin_lr=0.02, margin_tb=0.0)

    # Bottom Right: Learning Curve Figure
    add_figure_card(
        s, 6.80, 3.70, 6.08, 3.32,
        'Hình 5.1: Đường cong học (SGD vs Momentum vs Adam) & Chẩn đoán Overfit/Underfit',
        os.path.join(FIG_DIR, 'fig_b54_mlp_learning_curve.png'),
        accent_color=GREEN,
        caption='Momentum (0,7635) & Adam (0,7586) vượt Mini-batch SGD (0,7144); Early Stopping theo AP_val ngăn quá khớp.'
    )

    add_notes(s, (
        "Slide 8: Sơ đồ kiến trúc MLPNumPy lớn rõ ràng (34 -> 64 -> 32 -> 1), minh họa luồng lan truyền thuận và lan truyền ngược BP1-BP4. "
        "Nêu đúng hai điểm cấu hình trong code: trong b53/b54 thử batch_size=2048 và Dropout 0,2 (AP_val=0,7746), còn ở evaluate.py bản Test cuối dùng "
        "[34, 64, 32, 1], ReLU+He, Adam lr=1e-3, lam=1e-4, dropout=0,0, B=1024, patience=6, cw={0:1, 1:50}. "
        "Trình bày đủ GradCheck 10 tham số (<=2,8e-9) và thí nghiệm vanishing gradient 670,2x trên Sigmoid 5 tầng ẩn."
    ))


# =============================================================================
# SLIDE 9 – XÂY DỰNG ĐẶC TRƯNG VÀ GIẢM CHIỀU DỮ LIỆU
# =============================================================================
def build_slide_9(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 9, 15, 'PHẦN 2 · CHƯƠNG 4: ĐẶC TRƯNG & GIẢM CHIỀU',
                      'Xây dựng Đặc trưng Mới, PCA/LDA Tự cài & Chọn lọc Đặc trưng',
                      'Phần 2 · Phương pháp', kicker_color=CYAN)

    # Top Left: Table of 6 engineered features (strictly from b62_new_features.csv)
    add_card(s, 0.45, 0.94, 6.72, 3.06, 'Bảng 3.3: 6 Đặc trưng Mới (chỉ Fit trên Train, không rò rỉ tương lai)', accent_color=CYAN)
    df_nf = d['b62_nf']
    nf_formula = {
        'mahalanobis_legit': '√((V−μ₀)ᵀΣ₀⁻¹(V−μ₀))',
        'tx_density_600s': 'log(1 + count[t−600s, t))',
        'is_night': 'I[(Time mod 86400)/3600 < 6]',
        'hour_sin': 'sin(2π·(Time mod 86400)/86400)',
        'log_amount': 'log(1 + Amount)',
        'hour_cos': 'cos(2π·(Time mod 86400)/86400)',
    }
    nf_rows = []
    for _, r in df_nf.iterrows():
        nm = str(r['Dac_trung'])
        fb = str(r['Fisher_truoc']).replace('Max(V1–V28): ', 'V17: ').replace(' gốc:', ':').replace('.', ',')
        nf_rows.append([nm, nf_formula[nm], fb, fmt_vn(r['Fisher_sau'], 4)])
    add_styled_table(
        s, 0.56, 1.32, 6.50, 0.32,
        ['Đặc trưng mới', 'Công thức (fit trên Train)', 'Fisher trước', 'Fisher sau'],
        nf_rows,
        col_widths=[1.48, 2.74, 1.24, 1.04],
        font_size=7.9, header_size=8.1,
        highlight_rows={0: (GREEN_DARK_BG, GREEN_BRIGHT, True), 1: (BLUE_SOFT_BG, BLUE_BRIGHT, False)}
    )
    add_textbox(s, 0.56, 3.60, 6.50, 0.34, [
        rich([('Gốc V1–V28: ', True, False, CYAN, 8.6),
              ('Var giảm 3,3725 → 0,0924; |r| ngoài đường chéo 0,0293; mahalanobis_legit vượt 1,83× biến đơn V17!',
               False, False, GRAY_LIGHT, 8.5)], space_after=0)
    ], margin_lr=0.0, margin_tb=0.0)

    # Top Right: MyPCA & MyLDA & Feature Selection diagram/summary
    add_card(s, 7.32, 0.94, 5.56, 3.06, 'MyPCA, MyLDA Tự cài & Chọn lọc Đặc trưng (B6.3–B6.4)', accent_color=GREEN)
    add_textbox(s, 7.44, 1.32, 5.32, 2.60, [
        rich([('• MyPCA tự cài (cov chia n−1, 34 chiều): ', True, False, CYAN, 9.2),
              ('Khớp sklearn tới sai số trị riêng ', False, False, TEXT_PRIMARY, 8.9),
              ('1,52×10⁻¹⁴', True, False, GREEN_BRIGHT, 9.1), ('.', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
        rich([('• Thành phần chính: ', True, False, CYAN, 9.2),
              ('k=26 giữ 90,78% var (MSE Val=0,2221); k=29 giữ 95%. ', False, False, TEXT_PRIMARY, 8.9),
              ('PC1', True, False, WHITE, 8.9), (' = nhịp độ & giờ (tx_density +0,50; is_night −0,46); ', False, False, GRAY_LIGHT, 8.8),
              ('PC2', True, False, WHITE, 8.9), (' = rủi ro & biến ẩn (mahalanobis +0,62; V1 −0,37; V3 −0,34; V14 −0,24).', False, False, GRAY_LIGHT, 8.8)], space_after=4),
        rich([('• MyLDA 2 lớp (1D có giám sát): ', True, False, GREEN_BRIGHT, 9.2),
              ('w_LDA = S_W⁻¹(m₁−m₀) ép 34 → 1 trục vẫn giữ ', False, False, TEXT_PRIMARY, 8.9),
              ('AP_val = 0,7623', True, False, CYAN, 9.1), ('.', False, False, TEXT_PRIMARY, 8.9)], space_after=4),
        rich([('• Chọn lọc đặc trưng (chỉ trên Train): ', True, False, AMBER_BRIGHT, 9.2),
              ('Họ Lọc (', False, False, TEXT_PRIMARY, 8.9), ('Fisher-15', True, False, WHITE, 8.9),
              (') & Họ Nhúng (', False, False, TEXT_PRIMARY, 8.9), ('L₁-ISTA: 22 biến', True, False, WHITE, 8.9),
              (') cùng giữ ', False, False, TEXT_PRIMARY, 8.9),
              ('mahalanobis_legit, V14, V12', True, False, GREEN_BRIGHT, 8.9), ('.', False, False, TEXT_PRIMARY, 8.9)], space_after=0),
    ], line_spacing=1.14, margin_lr=0.02, margin_tb=0.0)

    # Bottom Left: 5 Feature Groups Comparison Table (B6.5)
    add_card(s, 0.45, 4.10, 5.95, 2.92, 'Bảng 3.6: Đánh giá 5 Nhóm Đặc trưng trên Val (AP TB ± SD)', accent_color=BLUE_TECH)
    df_cmp = d['b65_cmp']
    cmp_rows = []
    for _, r in df_cmp.iterrows():
        cmp_rows.append([
            str(r['Nhom_dac_trung']), str(int(r['So_chieu'])),
            str(r['AP_Logistic_val']).replace('.', ','),
            str(r['AP_MLP_val']).replace('.', ',')
        ])
    add_styled_table(
        s, 0.56, 4.46, 5.73, 0.34,
        ['Nhóm đặc trưng khảo sát', 'd', 'AP_val Logistic', 'AP_val MLP NumPy'],
        cmp_rows,
        col_widths=[1.95, 0.42, 1.68, 1.68],
        font_size=8.1, header_size=8.2,
        highlight_rows={2: (AMBER_DARK_BG, AMBER_BRIGHT, False), 4: (GREEN_DARK_BG, GREEN_BRIGHT, True)}
    )
    add_textbox(s, 0.56, 6.64, 5.73, 0.32, [
        rich([('PCA k=26 làm Logistic tụt (0,7518→0,6743); ', False, False, AMBER_BRIGHT, 8.5),
              ('Fisher-15 giúp MLP đạt đỉnh Val (0,7700) nhờ cắt 19 biến nhiễu.', True, False, GREEN_BRIGHT, 8.5)], space_after=0)
    ], margin_lr=0.0, margin_tb=0.0)

    # Bottom Right: Hughes & Learning Curve Chart
    add_figure_card(
        s, 6.55, 4.10, 6.33, 2.92,
        'Hình 3.4: Hiệu ứng số chiều Hughes (n=12.000) & Đường cong học Val',
        os.path.join(FIG_DIR, 'fig_b65_hughes_learning.png'),
        accent_color=RED_FRAUD,
        caption='Đỉnh Hughes tại d=10–15 (~0,73) rồi giảm khi thêm nhiễu; tăng mẫu Train 10%→100% nâng MLP lên 0,759.'
    )

    add_notes(s, (
        "Slide 9: Bám sát features.py: kiểm chứng V1-V28 trực giao, 6 đặc trưng mới (mahalanobis_legit Fisher=171,10; tx_density_600s 0,5133), "
        "MyPCA (chia n-1, khớp sklearn 1,52e-14, k=26 đạt 90,78%, MSE_val=0,2221), MyLDA 1D đạt AP_val=0,7623, chọn lọc Fisher-15 vs L1-ISTA (22 biến), "
        "và bảng B6.5 so sánh 5 nhóm đặc trưng cùng Hình 3.4 minh họa hiệu ứng Hughes."
    ))


# =============================================================================
# SLIDE 10 – THIẾT LẬP THỰC NGHIỆM VÀ KIỂM CHỨNG THUẬT TOÁN
# =============================================================================
def build_slide_10(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 10, 15, 'PHẦN 3 · THIẾT LẬP & KIỂM CHỨNG (B3.4, B5.2, B7)',
                      'Thiết lập Thực nghiệm, Kiểm chứng Gradient, sklearn & Tính tay B7',
                      'Phần 3 · Thực nghiệm', kicker_color=CYAN)

    # Left Column: Environment, What was Self-Implemented vs Library, Model Configs
    add_card(s, 0.45, 0.94, 5.55, 2.86, 'Môi trường & Phạm vi Tự cài 100% NumPy vs Thư viện', accent_color=CYAN)
    add_textbox(s, 0.56, 1.30, 5.33, 2.44, [
        rich([('• Môi trường: ', True, False, CYAN, 9.1),
              ('Python 3.15.2 · numpy 2.5.5 · pandas 3.1.1 · scipy 1.18.1 · sklearn 1.9.1 · SEED = 2037 · ', False, False, TEXT_PRIMARY, 8.8),
              ('run_all.py: 2.421s (~40,4 phút ≤ 60p)', True, False, GREEN_BRIGHT, 8.8), ('.', False, False, TEXT_PRIMARY, 8.8)], space_after=4),
        rich([('• TỰ CÀI ĐẶT 100% BẰNG NUMPY (Không autograd / mô hình sẵn):', True, False, GREEN_BRIGHT, 9.1)], space_after=2),
        rich([('  – Tối ưu tuyến tính (optim_linear.py): ', True, False, WHITE, 8.7), ('Weighted BCE + L₂, Batch/SGD/Mini-batch/Momentum/NAG/Adam, GradCheck.', False, False, GRAY_LIGHT, 8.6)], space_after=2),
        rich([('  – Perceptron (perceptron.py): ', True, False, WHITE, 8.7), ('PLA & Pocket (w̃₀=0, ±1, bất biến η).', False, False, GRAY_LIGHT, 8.6)], space_after=2),
        rich([('  – MLP (mlp.py): ', True, False, WHITE, 8.7), ('Forward lô, BP1–BP4, Mini-batch phân tầng, Dropout, GradCheck.', False, False, GRAY_LIGHT, 8.6)], space_after=2),
        rich([('  – Đặc trưng/Bất thường: ', True, False, WHITE, 8.7), ('MyPCA, MyLDA, L1-ISTA, Mahalanobis, SMOTE NumPy, DeLong/Boot.', False, False, GRAY_LIGHT, 8.6)], space_after=3),
        rich([('• Thư viện chỉ dùng: ', True, False, AMBER_BRIGHT, 8.9),
              ('linprog HiGHS (LP), metrics/calibration & đối chứng độc lập (sklearn).', False, False, GRAY_LIGHT, 8.6)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.02, margin_tb=0.0)

    # Bottom Left: Model Configuration + GradCheck + sklearn comparison
    add_card(s, 0.45, 3.90, 5.55, 3.12, 'Cấu hình Test (evaluate.py) · GradCheck & Đối chứng sklearn', accent_color=BLUE_TECH)
    cfg_rows = [
        ['Logistic (29 & 34)', 'AdamGD lr=0,05, λ₂=10⁻⁴, 1500 it, cw_bal', 'GradCheck: 3,43×10⁻¹¹ ✓'],
        ['PLA / Pocket', 'η=1,0, shuffle, PLA 15 ep / Pocket 300b', 'LP Infeasible · Bất biến η'],
        ['MLP [34,64,32,1]', 'ReLU+He, Adam 10⁻³, B=1024, p=6, c₁=50', 'GradCheck ≤ 2,80×10⁻⁹ ✓'],
        ['PCA Anomaly', 'MyPCA k=30 chỉ fit trên Train hợp lệ', '|Δλ| vs sklearn = 1,52×10⁻¹⁴'],
    ]
    add_styled_table(
        s, 0.56, 4.28, 5.33, 0.30,
        ['Mô hình', 'Cấu hình Test chính thức', 'Kiểm chứng kỹ thuật'],
        cfg_rows,
        col_widths=[1.35, 2.38, 1.60],
        font_size=7.6, header_size=7.8,
        highlight_rows={2: (GREEN_DARK_BG, GREEN_BRIGHT, True)}
    )
    add_textbox(s, 0.56, 5.92, 5.33, 1.04, [
        rich([('• Đối chứng sklearn Logistic (B3.4b): ', True, False, CYAN, 8.8),
              ('Ánh xạ C=1/(n·λ₂)=0,0587 → AdamGD ', False, False, TEXT_PRIMARY, 8.6),
              ('0,7671', True, False, WHITE, 8.7), (' vs sklearn L-BFGS ', False, False, TEXT_PRIMARY, 8.6),
              ('0,7686', True, False, WHITE, 8.7), (' (chênh ', False, False, TEXT_PRIMARY, 8.6),
              ('0,0016 ≤ 0,005', True, False, GREEN_BRIGHT, 8.7), (').', False, False, TEXT_PRIMARY, 8.6)], space_after=3),
        rich([('• Đối chứng sklearn MLPClassifier (B5.5): ', True, False, CYAN, 8.8),
              ('Cùng [34,64,32,1] không trọng số: MLPNumPy ', False, False, TEXT_PRIMARY, 8.6),
              ('0,7705', True, False, GREEN_BRIGHT, 8.7), (' vs sklearn ', False, False, TEXT_PRIMARY, 8.6),
              ('0,7537', True, False, WHITE, 8.7), (' (+0,0168 do mini-batch phân tầng, Xavier init & dừng sớm bám AP_val).', False, False, GRAY_LIGHT, 8.5)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.02, margin_tb=0.0)

    # Right Column: Hand Calculation Verification B7 (6 samples, SEED=2037)
    b7 = d['b7']
    b71a, b71b, b72, b73 = b7['b71a'], b7['b71b'], b7['b72'], b7['b73']
    add_card(s, 6.15, 0.94, 6.73, 6.08,
             'Kết quả Tính tay Đối chiếu Mã nguồn (Phụ lục A · B7 · SEED = 2037)',
             header_fill=TBL_HDR_BG, accent_color=GREEN)

    add_textbox(s, 6.27, 1.36, 6.49, 0.44, [
        rich([('6 mẫu xen kẽ (+,−,+,−,+,−) trên 2 biến Fisher max Train (', False, False, TEXT_PRIMARY, 8.8),
              ('V17, V14 z-score', True, False, CYAN, 8.8), ('): ', False, False, TEXT_PRIMARY, 8.8),
              (str(b7['idx']), True, False, WHITE, 8.5, FONT_MONO), ('  |  Sai khác ≤ 10⁻⁴', True, False, GREEN_BRIGHT, 8.8)], space_after=0)
    ], margin_lr=0.02, margin_tb=0.0)

    b7_cards = [
        ('B7.1(a) · 1 Bước GD Logistic (w̃₀=0, η=0,1)', BLUE_TECH, 1.84, [
            rich([(f"J(w̃⁽⁰⁾) = {fmt_vn(b71a['J0'], 4)}  |  ∇J = ({fmt_vn(b71a['grad0'][0], 4)}; {fmt_vn(b71a['grad0'][1], 4)}; 0,0000)ᵀ", False, False, TEXT_PRIMARY, 8.6)], space_after=2),
            rich([(f"w̃⁽¹⁾ = ({fmt_vn(b71a['w1'][0], 4)}; {fmt_vn(b71a['w1'][1], 4)}; 0,0000)ᵀ  ⇒  J(w̃⁽¹⁾) = {fmt_vn(b71a['J1'], 4)}  (Khớp 0,0000 ✓)", True, False, GREEN_BRIGHT, 8.7)], space_after=0),
        ]),
        ('B7.1(b) · 1 Epoch PLA 6 Mẫu (thứ tự 1→6, w̃₀=0)', AMBER, 2.86, [
            rich([('Bước cập nhật tại mẫu 1 (+1), mẫu 4 (−1), mẫu 6 (−1) vì y·g ≤ 0; bước 2, 3, 5 giữ nguyên.', False, False, TEXT_PRIMARY, 8.6)], space_after=2),
            rich([(f"w̃ cuối = ({fmt_vn(b71b['final_w'][0], 4)}; {fmt_vn(b71b['final_w'][1], 4)}; {fmt_vn(b71b['final_w'][2], 4)})ᵀ  |  Lỗi: {b71b['final_err']}/6  (Khớp 0,0000 ✓)", True, False, AMBER_BRIGHT, 8.6)], space_after=0),
        ]),
        ('B7.2 · MLP 2–2–1 Mẫu 1 (Sigmoid, η=0,5)', GREEN, 3.88, [
            rich([(f"z⁽¹⁾=({fmt_vn(b72['z1'][0], 4)}; {fmt_vn(b72['z1'][1], 4)}), a⁽¹⁾=({fmt_vn(b72['a1'][0], 4)}; {fmt_vn(b72['a1'][1], 4)}), ŷ={fmt_vn(b72['yhat'], 4)}, J⁽⁰⁾={fmt_vn(b72['J0'], 4)}", False, False, TEXT_PRIMARY, 8.5)], space_after=2),
            rich([(f"δ⁽²⁾={fmt_vn(b72['delta2'], 4)}, ∂J/∂W¹[0,0]={fmt_vn(b72['grad_W1'][0][0], 6)} (FD |diff|=1,15×10⁻¹⁰) ⇒ J⁽¹⁾={fmt_vn(b72['J1'], 4)} ✓", True, False, GREEN_BRIGHT, 8.6)], space_after=0),
        ]),
        ('B7.3 · PCA (chia n−1=5) & Fisher LDA 6×2', CYAN, 4.90, [
            rich([(f"PCA: λ₁={fmt_vn(b73['eigvals'][0], 4)} ({fmt_vn(b73['var_ratio'][0]*100, 2)}%), λ₂={fmt_vn(b73['eigvals'][1], 4)}; Chiếu M1: ({fmt_vn(b73['z_pca_1'][0], 4)}; {fmt_vn(b73['z_pca_1'][1], 4)})", False, False, TEXT_PRIMARY, 8.5)], space_after=2),
            rich([(f"LDA: det(S_W)={fmt_vn(b73['SW_det'], 2)}>0, w=({fmt_vn(b73['w_lda'][0], 4)}; {fmt_vn(b73['w_lda'][1], 4)})ᵀ ⇒ Chiếu: [10,53; 0,42; 3,99; 0,35; 9,52; −0,67] ✓", True, False, CYAN, 8.5)], space_after=0),
        ]),
    ]
    for bt, col, by, blines in b7_cards:
        add_rect(s, 6.27, by, 6.49, 0.92, fill=NAVY_ELEV, border=col, border_pt=0.9, rounded=True)
        add_rect(s, 6.27, by, 0.06, 0.92, fill=col)
        add_textbox(s, 6.39, by + 0.05, 6.30, 0.24, [rich([(bt, True, False, col, 9.4)], space_after=0)], margin_lr=0.0, margin_tb=0.0)
        add_textbox(s, 6.39, by + 0.30, 6.30, 0.58, blines, line_spacing=1.12, margin_lr=0.0, margin_tb=0.0)

    add_rect(s, 6.27, 5.92, 6.49, 0.96, fill=GREEN_DARK_BG, border=GREEN, rounded=True)
    add_textbox(s, 6.39, 5.98, 6.25, 0.84, [
        rich([('Kết luận kiểm chứng thuật toán:', True, False, GREEN_BRIGHT, 9.5)], space_after=2),
        rich([('Mọi bộ phận tự cài đặt bằng NumPy đều vượt qua 3 tầng kiểm chứng độc lập (Sai phân hữu hạn ≤ 10⁻⁹, đối chiếu thư viện sklearn, và tính tay từng bước B7 khớp ≤ 10⁻⁴).',
               False, False, TEXT_PRIMARY, 8.8)], space_after=0),
    ], valign=MSO_ANCHOR.MIDDLE, line_spacing=1.13, margin_lr=0.0, margin_tb=0.0)

    add_notes(s, (
        "Slide 10: Nêu rõ môi trường Python 3.15.2, liệt kê minh bạch các thành phần nhóm tự cài 100% bằng NumPy (không autograd) vs phần đối chứng thư viện. "
        "Trình bày chính xác cấu hình Test trong evaluate.py, kết quả GradCheck (3,43e-11 Logistic; <=2,8e-9 MLP), đối chứng sklearn (0,7671 vs 0,7686; "
        "0,7705 vs 0,7537) và toàn bộ 4 phần tính tay đối chiếu B7 trên 6 mẫu (SEED=2037) từ b7_hand_calc_detail.json."
    ))


# =============================================================================
# SLIDE 11 – ĐÁNH GIÁ HIỆU QUẢ CÁC MÔ HÌNH
# =============================================================================
def build_slide_11(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 11, 15, 'PHẦN 3 · ĐÁNH GIÁ TRÊN TẬP TEST (B9.1)',
                      'So sánh Hiệu quả Các Mô hình trên Tập Test (Mở 1 lần duy nhất)',
                      'Phần 3 · Kết quả', kicker_color=GREEN)

    # Top Leaderboard Table (from b91_test_summary.csv)
    df_sum = d['b91']
    sum_rows = []
    for _, r in df_sum.iterrows():
        sum_rows.append([
            str(r['Mo_hinh']),
            fmt_vn(r['AP_test'], 4),
            str(r['CI_95']).replace('.', ','),
            fmt_vn(r['ROC_AUC'], 4),
            fmt_vn(r['P_0.1%'], 4),
            fmt_vn(r['R_0.1%'], 4),
            fmt_vn(r['P_0.5%'], 4),
            fmt_vn(r['R_0.5%'], 4),
            fmt_vn(r['P_1%'], 4),
            fmt_vn(r['R_1%'], 4),
        ])
    add_styled_table(
        s, 0.45, 0.94, 12.43, 0.27,
        ['Mô hình trên Test (56.746 GD · 74 gian lận)', 'AP (Chính)', 'CI 95% (1.000 Boot)', 'ROC-AUC',
         'P@0,1%', 'R@0,1%', 'P@0,5%', 'R@0,5%', 'P@1%', 'R@1%'],
        sum_rows,
        col_widths=[2.82, 0.92, 2.08, 0.92, 0.94, 0.94, 0.94, 0.94, 0.96, 0.97],
        font_size=8.0, header_size=8.1,
        highlight_rows={
            0: (NAVY_DEEP, GRAY_MUTED, False),
            4: (BLUE_SOFT_BG, BLUE_BRIGHT, True),
            5: (GREEN_DARK_BG, GREEN_BRIGHT, True),
            6: (AMBER_DARK_BG, AMBER_BRIGHT, False),
            7: (RED_DARK_BG, RED_BRIGHT, False),
        }
    )

    # Bottom Left: Custom AP + 95% CI Forest Chart
    ap_chart_path = build_slide11_chart(df_sum)
    add_figure_card(
        s, 0.45, 3.48, 6.72, 3.54,
        'Biểu đồ So sánh AP Test kèm Khoảng tin cậy Bootstrap 95%',
        ap_chart_path,
        accent_color=GREEN
    )

    # Bottom Right: Objective Assessment & Paired Tests
    rp = d['b91_pt'].iloc[0]
    add_card(s, 7.32, 3.48, 5.56, 3.54, 'Nhận xét Thực nghiệm & Kiểm định Thống kê Ghép cặp', accent_color=CYAN)
    add_textbox(s, 7.44, 3.84, 5.32, 3.10, [
        rich([('1. Xếp hạng thực tế trên Test:', True, False, CYAN, 9.6)], space_after=2),
        rich([('• MLP NumPy [64, 32]', True, False, GREEN_BRIGHT, 9.4),
              (' dẫn đầu về điểm ước lượng AP = ', False, False, TEXT_PRIMARY, 9.1),
              ('0,8030', True, False, WHITE, 9.4), (' [0,7163; 0,8775], vượt ', False, False, TEXT_PRIMARY, 9.1),
              ('Logistic mới (0,7740)', True, False, BLUE_BRIGHT, 9.2),
              (' +0,0290 và vượt ', False, False, TEXT_PRIMARY, 9.1),
              ('Logistic gốc (0,7393)', True, False, TEXT_PRIMARY, 9.1), (' +0,0637.', False, False, TEXT_PRIMARY, 9.1)], space_after=4),
        rich([('• Tại ngưỡng cảnh báo ', False, False, TEXT_PRIMARY, 9.1), ('1% (~567 GD)', True, False, WHITE, 9.1),
              (': cả MLP và Logistic đều bắt ', False, False, TEXT_PRIMARY, 9.1), ('64/74 ca (Recall = 86,49%)', True, False, GREEN_BRIGHT, 9.1),
              ('; Pocket đạt 75,68%, PLA 74,32%, PCA SPE không giám sát đạt ', False, False, TEXT_PRIMARY, 9.1),
              ('77,03%', True, False, AMBER_BRIGHT, 9.1), ('.', False, False, TEXT_PRIMARY, 9.1)], space_after=6),
        rich([('2. Kiểm định ghép cặp MLP vs Logistic mới (b91_paired_test.csv):', True, False, AMBER_BRIGHT, 9.4)], space_after=2),
        rich([(f"• Paired Bootstrap ΔAP: +{fmt_vn(rp['delta_AP_mean'], 4)}, 95% CI [{fmt_vn(rp['CI_95_low'], 4)}; +{fmt_vn(rp['CI_95_high'], 4)}] (p = {fmt_vn(rp['p_bootstrap'], 4)})",
               False, False, TEXT_PRIMARY, 8.9)], space_after=2),
        rich([(f"• DeLong ΔAUC: {fmt_vn(rp['delta_AUC'], 4)} (p = {fmt_vn(rp['DeLong_p'], 4)})  |  McNemar: n₀₁={int(rp['McNemar_n01'])}, n₁₀={int(rp['McNemar_n10'])} (p = {fmt_vn(rp['McNemar_p'], 4)})",
               False, False, TEXT_PRIMARY, 8.9)], space_after=4),
        rich([('⇒ Kết luận khách quan: ', True, False, RED_BRIGHT, 9.1),
              ('MLP nhỉnh hơn về xu hướng nhưng chưa có ý nghĩa thống kê ở α=0,05 vì tập Test chỉ có 74 ca gian lận (CI giao nhau).',
               False, True, GRAY_LIGHT, 8.9)], space_after=0),
    ], line_spacing=1.14, margin_lr=0.02, margin_tb=0.0)

    add_notes(s, (
        "Slide 11: Bảng đầy đủ 8 mô hình trên tập Test (56.746 GD, 74 ca gian lận, mở duy nhất 1 lần). "
        "MLP dẫn đầu về AP điểm (0,8030), cả MLP và Logistic đạt R@1% = 86,49%. Tuy nhiên phải nhấn mạnh tính khách quan khoa học: "
        "3 kiểm định ghép cặp (Bootstrap p=0,2420, DeLong p=0,5715, McNemar p=0,0633) chứng tỏ sự vượt trội của MLP chưa đạt ngưỡng α=0,05."
    ))


# =============================================================================
# SLIDE 12 – PHÂN TÍCH PRECISION-RECALL VÀ ROC
# =============================================================================
def build_slide_12(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 12, 15, 'PHẦN 3 · YÊU CẦU R1: PR & ROC',
                      'Phân tích Đường cong Precision–Recall, ROC & Nghịch lý Dữ liệu Mất cân bằng',
                      'Phần 3 · Kết quả', kicker_color=BLUE_TECH, kicker_text_color=WHITE)

    # Top Large Dual Figure Card
    add_figure_card(
        s, 0.45, 0.94, 12.43, 3.34,
        'Hình 6.1: Đường cong Precision–Recall (trái) và ROC (phải) của toàn bộ mô hình trên Tập Test',
        os.path.join(FIG_DIR, 'fig_r1_pr_roc.png'),
        accent_color=CYAN
    )

    # Bottom Left: P & R at 0.1%, 0.5%, 1%
    add_card(s, 0.45, 4.38, 6.22, 2.64, 'So sánh Precision & Recall theo Ngân sách Cảnh báo (Top 0,1% · 0,5% · 1%)', accent_color=GREEN)
    pr_rows = [
        ['MLP [64, 32]', '0,8030', '0,9749', '89,29% / 67,57%', '22,26% / 85,14%', '11,29% / 86,49%'],
        ['Logistic (34 biến)', '0,7740', '0,9811', '91,07% / 68,92%', '22,26% / 85,14%', '11,29% / 86,49%'],
        ['Pocket (tự cài)', '0,7454', '0,8571', '91,07% / 68,92%', '19,79% / 75,68%', '9,88% / 75,68%'],
        ['PCA SPE (k=30)', '0,6733', '0,9194', '87,50% / 66,22%', '20,14% / 77,03%', '10,05% / 77,03%'],
        ['PCA T² (k=30)', '0,0271', '0,9438', '0,00% / 0,00%', '2,12% / 8,11%', '4,06% / 31,08%'],
    ]
    add_styled_table(
        s, 0.56, 4.74, 6.00, 0.27,
        ['Mô hình', 'AP', 'ROC-AUC', 'Top 0,1% (P / R)', 'Top 0,5% (P / R)', 'Top 1% (P / R)'],
        pr_rows,
        col_widths=[1.22, 0.62, 0.70, 1.15, 1.15, 1.16],
        font_size=7.5, header_size=7.6,
        highlight_rows={0: (GREEN_DARK_BG, GREEN_BRIGHT, True), 4: (RED_DARK_BG, RED_BRIGHT, True)}
    )
    add_textbox(s, 0.56, 6.56, 6.00, 0.38, [
        rich([('Tại 0,1% (~56 GD), Logistic & Pocket đạt Precision 91,07% (51/56 đúng); tại 0,5% (~283 GD), bắt 63/74 ca!',
               False, True, GRAY_LIGHT, 8.2)], space_after=0)
    ], margin_lr=0.0, margin_tb=0.0)

    # Bottom Right: Paradox Explanation
    add_card(s, 6.82, 4.38, 6.06, 2.64, 'Tại sao ROC-AUC rất cao nhưng AP lại rất thấp? (R1)', accent_color=RED_FRAUD)
    add_textbox(s, 6.94, 4.74, 5.82, 2.20, [
        rich([('• Bằng chứng trực diện trên dữ liệu nhóm:', True, False, RED_BRIGHT, 9.4)], space_after=2),
        rich([('  PCA T² (k=30) đạt ', False, False, TEXT_PRIMARY, 9.1),
              ('ROC-AUC = 0,9438', True, False, CYAN, 9.4),
              (' (cao hơn cả Pocket 0,8571, PLA 0,9308 & SPE 0,9194), nhưng ', False, False, TEXT_PRIMARY, 9.1),
              ('AP tụt còn 0,0271', True, False, RED_BRIGHT, 9.4),
              (' (P@1% chỉ 4,06%)!', False, False, TEXT_PRIMARY, 9.1)], space_after=5),
        rich([('• Nguyên nhân toán học từ công thức mẫu số:', True, False, AMBER_BRIGHT, 9.4)], space_after=2),
        rich([('  1) ', True, False, WHITE, 9.0), ('FPR = FP / N_hợp_lệ = FP / 56.672', True, False, CYAN, 9.0, FONT_MONO),
              (' — vì N_hợp_lệ quá lớn nên 500–1.500 cảnh báo nhầm chỉ đẩy FPR ≈ 0,9%–2,6%, làm đường ROC vẫn áp sát góc trên-trái.',
               False, False, TEXT_PRIMARY, 8.9)], space_after=3),
        rich([('  2) ', True, False, WHITE, 9.0), ('Precision = TP / (TP + FP)', True, False, RED_BRIGHT, 9.0, FONT_MONO),
              (' — chỉ có 74 ca thật ở tử số nên 500 FP lập tức bóp nát Precision xuống dưới 10% → kéo sập AP!',
               False, False, TEXT_PRIMARY, 8.9)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.02, margin_tb=0.0)

    add_notes(s, (
        "Slide 12 (R1): So sánh PR và ROC của mọi mô hình trên cùng Hình 6.1, bảng P/R tại 3 mức cảnh báo 0,1%, 0,5%, 1%, "
        "và giải thích nghịch lý ROC-AUC cao – AP thấp bằng bằng chứng thực nghiệm PCA T² (ROC-AUC=0,9438 nhưng AP=0,0271)."
    ))


# =============================================================================
# SLIDE 13 – LỰA CHỌN NGƯỠNG CẢNH BÁO THEO CHI PHÍ (TRỌNG TÂM NGHIỆP VỤ)
# =============================================================================
def build_slide_13(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 13, 15, 'PHẦN 3 · YÊU CẦU R2: NGƯỠNG THEO CHI PHÍ',
                      'Lựa chọn Ngưỡng Cảnh báo Theo Chi phí & Giá trị Ứng dụng Nghiệp vụ',
                      'Phần 3 · Nghiệp vụ', kicker_color=AMBER)

    # Top Centerpiece Cost Formula Banner
    add_rect(s, 0.45, 0.94, 12.43, 0.72, fill=NAVY_ELEV, border=AMBER, border_pt=1.3, rounded=True)
    add_rect(s, 0.45, 0.94, 0.08, 0.72, fill=AMBER)
    add_textbox(s, 0.62, 0.97, 12.16, 0.66, [
        rich([('HÀM CHI PHÍ BẤT ĐỐI XỨNG PHỤ THUỘC SỐ TIỀN:   ', True, False, AMBER_BRIGHT, 10.0),
              ('Chi phí(τ) = ∑_{ŷᵢ(τ)=0, yᵢ=1} Amountᵢ  +  c × (Số giao dịch bị cảnh báo ŷᵢ(τ)=1)',
               True, False, WHITE, 10.4)], space_after=2),
        rich([('Chọn ngưỡng τ* tối ưu trên tập ', False, False, GRAY_LIGHT, 9.1),
              ('Validation', True, False, CYAN, 9.1),
              (' (không rò rỉ), đánh giá trên ', False, False, GRAY_LIGHT, 9.1),
              ('Test', True, False, WHITE, 9.1),
              (' với 3 mức phí xác minh ', False, False, GRAY_LIGHT, 9.1),
              ('c ∈ {2; 5; 10} EUR', True, False, AMBER_BRIGHT, 9.1),
              (' và đối chiếu quy tắc Bayes cá thể hóa [4]: p_cal · Amountᵢ > c.', False, False, GREEN_BRIGHT, 9.1)], space_after=0),
    ], valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)

    # Left: Cost Curve Figure (R2)
    add_figure_card(
        s, 0.45, 1.76, 5.75, 3.30,
        'Hình 6.2: Đường chi phí MLP trên Val theo ngưỡng τ (c = 2, 5, 10 EUR)',
        os.path.join(FIG_DIR, 'fig_r2_cost_curve.png'),
        accent_color=AMBER
    )

    # Bottom Left: Sensitivity Analysis Box
    add_card(s, 0.45, 5.16, 5.75, 1.86, 'Phân tích Độ nhạy theo Phí xác minh c & Đối chiếu τ_F1', accent_color=CYAN)
    add_textbox(s, 0.56, 5.50, 5.53, 1.46, [
        rich([('• Dịch chuyển ngưỡng theo c: ', True, False, CYAN, 9.2),
              ('Khi phí điều tra rẻ (c=2€), τ*_val nới về ', False, False, TEXT_PRIMARY, 8.9),
              ('0,260', True, False, WHITE, 9.0), (' (270 CB, 63 TP); khi phí đắt (c=5 & 10€), τ*_val nhảy lên ', False, False, TEXT_PRIMARY, 8.9),
              ('0,961', True, False, AMBER_BRIGHT, 9.0), (' (còn 51 CB, cắt ~81% cảnh báo giả).', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
        rich([('• Khác với τ=0,5 & τ_F1=0,959: ', True, False, RED_BRIGHT, 9.2),
              ('τ_F1 tối ưu F1 (~52 CB) hoàn toàn mù với Amount; τ=0,5 (139 CB) gây tốn thêm 182€ ở kênh gọi đắt c=10€ (3.752,20 vs 3.570,48€).',
               False, False, TEXT_PRIMARY, 8.8)], space_after=3),
        rich([('• Đột phá Bayes [4]: ', True, False, GREEN_BRIGHT, 9.2),
              ('p_cal·Amount > c bỏ qua ca thăm dò 1€ khi c=5,10€ → thấp nhất toàn bảng!', True, False, GREEN_BRIGHT, 8.9)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.02, margin_tb=0.0)

    # Right: Full r2_cost_threshold.csv Table (12 rows across c=2, 5, 10)
    add_card(s, 6.35, 1.76, 6.53, 5.26, 'Bảng 6.3: Đối chiếu 4 Chiến lược Ngưỡng trên Test (r2_cost_threshold.csv)', accent_color=GREEN)
    df_r2 = d['r2']
    r2_rows = []
    hl_r2 = {}
    for idx, (_, r) in enumerate(df_r2.iterrows()):
        nm = str(r['Loai_nguong']).replace('tối ưu val', 'tối ưu Val').replace(' (mặc định)', '').replace('.', ',')
        r2_rows.append([
            f"{int(r['c'])} €",
            nm,
            str(r['tau']).replace('.', ','),
            str(int(r['So_canh_bao_test'])),
            f"{int(r['TP_test'])}/74",
            fmt_vn(r['Chi_phi_test_EUR'], 2) + ' €',
        ])
        if idx in (1, 7, 11):
            hl_r2[idx] = (GREEN_DARK_BG, GREEN_BRIGHT, True)
        elif idx in (4, 8):
            hl_r2[idx] = (BLUE_SOFT_BG, BLUE_BRIGHT, True)

    add_styled_table(
        s, 6.46, 2.16, 6.31, 0.30,
        ['Phí c', 'Chiến lược ngưỡng (từ Val)', 'τ', 'CB Test', 'TP bắt', 'Chi phí Test'],
        r2_rows,
        col_widths=[0.55, 2.58, 0.80, 0.68, 0.66, 1.04],
        font_size=7.8, header_size=8.0,
        highlight_rows=hl_r2,
        align_cols=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.RIGHT]
    )
    add_textbox(s, 6.46, 6.26, 6.31, 0.68, [
        rich([('Ghi chú minh bạch khoa học: ', True, False, AMBER_BRIGHT, 8.7),
              ('Ở c=2 & 5€, τ=0,5 đạt chi phí Test thấp hơn nhẹ so với τ*_val do chọn τ* hoàn toàn trên Val (57 ca) không nhìn Test và xác suất MLP chưa hiệu chỉnh. Ở c=10€, τ*_val thắng τ=0,5; và quy tắc ',
               False, False, GRAY_LIGHT, 8.3),
              ('Bayes [4] thắng tuyệt đối ở cả c=5€ (3.041,70€) & c=10€ (3.307,73€)', True, False, GREEN_BRIGHT, 8.4), ('.', False, False, GRAY_LIGHT, 8.3)], space_after=0)
    ], line_spacing=1.12, margin_lr=0.02, margin_tb=0.0)

    add_notes(s, (
        "Slide 13 (R2 – Trọng tâm nghiệp vụ): Trình bày đầy đủ công thức Chi phí(τ), đường chi phí theo τ (Hình 6.2), "
        "bảng đầy đủ 12 dòng từ r2_cost_threshold.csv cho c=2, 5, 10 EUR so sánh τ*_val, τ=0,5, τ_F1=0,959 và quy tắc Bayes [4] p_cal*Amount>c. "
        "Giải thích rõ độ nhạy của τ* theo c và minh bạch lý do chênh giữa Val và Test."
    ))


# =============================================================================
# SLIDE 14 – XỬ LÝ MẤT CÂN BẰNG, PHÁT HIỆN BẤT THƯỜNG VÀ PHÂN TÍCH LỖI
# =============================================================================
def build_slide_14(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 14, 15, 'PHẦN 3 · R3, R4 & PHÂN TÍCH LỖI (B9.2)',
                      'Mất cân bằng & Hiệu chỉnh [4], PCA Bất thường & 10 Mẫu Lỗi',
                      'Phần 3 · Chuyên sâu', kicker_color=RED_FRAUD, kicker_text_color=WHITE)

    # ZONE 1 (LEFT): R3 Imbalance, Calibration & Reliability Diagram
    add_card(s, 0.45, 0.94, 3.92, 6.08, '1. Mất cân bằng & Hiệu chỉnh [4] (R3)', accent_color=CYAN, title_size=10.2)
    add_rect(s, 0.54, 1.32, 3.74, 2.36, fill=WHITE, border=NAVY_BORDER, border_pt=0.6, rounded=True, radius=0.02)
    add_picture_fit(s, os.path.join(FIG_DIR, 'fig_r3_reliability.png'), 0.57, 1.35, 3.68, 2.30)

    df_r3 = d['r3']
    r3_short = {
        'BCE trọng số lớp (balanced)': 'BCE trọng số lớp',
        'Undersampling (β=0.05, chưa hiệu chỉnh)': 'Under (β=0,05) thô',
        'Undersampling (β=0.05, đã hiệu chỉnh [4])': 'Under + Bayes [4] ✓',
        'Oversampling ngẫu nhiên (×20)': 'Oversampling (×20)',
        'SMOTE tự cài NumPy (k=5, ×20)': 'SMOTE NumPy (×20)',
    }
    r3_rows = []
    for _, r in df_r3.iterrows():
        r3_rows.append([
            r3_short.get(str(r['Phuong_phap']), str(r['Phuong_phap'])),
            fmt_vn(r['AP_val'], 4),
            fmt_vn(r['Brier_score_val'], 6)
        ])
    add_styled_table(
        s, 0.54, 3.76, 3.74, 0.30,
        ['Phương pháp (Val)', 'AP_val', 'Brier ↓'],
        r3_rows,
        col_widths=[1.88, 0.82, 1.04],
        font_size=7.6, header_size=7.8,
        highlight_rows={0: (BLUE_SOFT_BG, BLUE_BRIGHT, False), 2: (GREEN_DARK_BG, GREEN_BRIGHT, True)}
    )
    add_textbox(s, 0.54, 5.66, 3.74, 1.28, [
        rich([('• Trọng số lớp: ', True, False, BLUE_BRIGHT, 8.6),
              ('AP_val tốt nhất (0,7650) nhưng phình xác suất (Brier=0,0365).', False, False, TEXT_PRIMARY, 8.4)], space_after=3),
        rich([('• Hiệu chỉnh Bayes [4] (β=0,05): ', True, False, GREEN_BRIGHT, 8.6),
              ('giữ nguyên AP=0,7281 & ', False, False, TEXT_PRIMARY, 8.4),
              ('giảm Brier 3,5× (→ 0,000562)', True, False, WHITE, 8.5),
              (', kéo đường tin cậy áp sát y=x!', False, False, TEXT_PRIMARY, 8.4)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.02, margin_tb=0.0)

    # ZONE 2 (MIDDLE): R4 PCA Anomaly (T² & SPE) + MLP Label Fraction
    add_card(s, 4.49, 0.94, 4.02, 6.08, '2. PCA Bất thường & Tỉ lệ Nhãn (R4)', accent_color=GREEN, title_size=10.2)
    add_rect(s, 4.58, 1.32, 3.84, 2.26, fill=WHITE, border=NAVY_BORDER, border_pt=0.6, rounded=True, radius=0.02)
    add_picture_fit(s, os.path.join(FIG_DIR, 'fig_r4_label_fraction.png'), 4.61, 1.35, 3.78, 2.20)

    r4_cmp_rows = [
        ['PCA SPE (k=30, KGS)', '0,6733', '77,03%', 'F1=0,7320 (79 CB)'],
        ['PCA T² (k=30, KGS)', '0,0271', '31,08%', 'F1=0,0590 (nhiễu)'],
        ['MLP [64,32] (100% nhãn)', '0,8030', '86,49%', 'Giám sát đầy đủ'],
        ['MLP 25% nhãn (86 ca)', '0,7863±0,022', '—', '≈99% đỉnh 100%!'],
        ['MLP 10% nhãn (34 ca)', '0,7657±0,025', '—', 'Suy giảm thiếu mẫu'],
    ]
    add_styled_table(
        s, 4.58, 3.66, 3.84, 0.30,
        ['Mô hình (Test)', 'AP', 'R@1%', 'Nhận xét'],
        r4_cmp_rows,
        col_widths=[1.46, 0.80, 0.56, 1.02],
        font_size=7.4, header_size=7.6,
        highlight_rows={0: (AMBER_DARK_BG, AMBER_BRIGHT, True), 1: (RED_DARK_BG, RED_BRIGHT, False), 2: (GREEN_DARK_BG, GREEN_BRIGHT, True), 3: (BLUE_SOFT_BG, BLUE_BRIGHT, True)}
    )
    add_textbox(s, 4.58, 5.56, 3.84, 1.38, [
        rich([('• PCA chỉ fit trên Hợp lệ Train (k=30): ', True, False, CYAN, 8.6),
              ('SPE đo phần dư trực giao → ', False, False, TEXT_PRIMARY, 8.4),
              ('56/74 ca (F1=0,7320)', True, False, GREEN_BRIGHT, 8.5),
              (' không cần nhãn! T² bị hợp lệ giá trị lớn gây nhiễu.', False, False, TEXT_PRIMARY, 8.4)], space_after=3),
        rich([('• Tỉ lệ nhãn MLP (5 seed): ', True, False, AMBER_BRIGHT, 8.6),
              ('25% nhãn giữ ~99% đỉnh (0,7863 vs 0,7928) → tiết kiệm 75% công gắn nhãn.', False, False, TEXT_PRIMARY, 8.4)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.02, margin_tb=0.0)

    # ZONE 3 (RIGHT): 10 Error Samples Analysis (b92_error_10_samples.csv)
    add_card(s, 8.63, 0.94, 4.25, 6.08, '3. Phân tích 10 Mẫu Sai MLP (B9.2)', accent_color=RED_FRAUD, title_size=10.2)
    df_err = d['err10']
    err_rows = []
    hl_err = {}
    for idx, (_, r) in enumerate(df_err.iterrows()):
        tag = 'FP' if 'FP' in str(r['Loai_loi']) else 'FN'
        amt_val = float(r['Amount'])
        amt_str = f"{amt_val:,.1f}".replace(',', '_').replace('.', ',').replace('_', '.')
        err_rows.append([
            f"{tag}{idx+1 if tag=='FP' else idx-4}",
            fmt_vn(r['Hour'], 1) + 'h',
            amt_str,
            fmt_vn(r['V17'], 2),
            fmt_vn(r['V14'], 2),
            fmt_vn(r['mahalanobis_legit'], 1),
            fmt_vn(r['p_mlp'], 4),
        ])
        hl_err[idx] = (AMBER_DARK_BG, AMBER_BRIGHT, False) if tag == 'FP' else (RED_DARK_BG, RED_BRIGHT, False)

    add_styled_table(
        s, 8.72, 1.32, 4.07, 0.27,
        ['Mẫu', 'Giờ', 'Amt €', 'V17', 'V14', 'Mahal', 'p_MLP'],
        err_rows,
        col_widths=[0.44, 0.50, 0.68, 0.56, 0.56, 0.59, 0.74],
        font_size=7.3, header_size=7.4,
        highlight_rows=hl_err
    )

    add_rect(s, 8.72, 4.44, 4.07, 1.18, fill=AMBER_DARK_BG, border=AMBER, rounded=True)
    add_textbox(s, 8.80, 4.48, 3.91, 1.10, [
        rich([('Nhóm 5 ca Báo nhầm (FP · p_MLP = 0,952–0,970)', True, False, AMBER_BRIGHT, 8.8)], space_after=2),
        rich([('• Đều là giao dịch hợp lệ dị thường có ', False, False, TEXT_PRIMARY, 8.3),
              ('Mahalanobis ∈ [15,3; 23,3]', True, False, WHITE, 8.3),
              (' (gấp 3,3–5× TB 4,60) và trục V14/V17 âm sâu (−4,28 đến −7,36) giống hệt mẫu gian lận.', False, False, TEXT_PRIMARY, 8.3)], space_after=0),
    ], line_spacing=1.12, margin_lr=0.0, margin_tb=0.0)

    add_rect(s, 8.72, 5.70, 4.07, 1.22, fill=RED_DARK_BG, border=RED_FRAUD, rounded=True)
    add_textbox(s, 8.80, 5.74, 3.91, 1.14, [
        rich([('Nhóm 5 ca Bỏ sót (FN · p_MLP = 0,001–0,026)', True, False, RED_BRIGHT, 8.8)], space_after=2),
        rich([('• 4/5 ca ngụy trang trong lõi hợp lệ (', False, False, TEXT_PRIMARY, 8.3),
              ('Mahal 4,5–6,4', True, False, WHITE, 8.3),
              ('; V17/V12 dương như ca 1.097€ lúc 18,9h); 1 ca V17=+2,85 kéo tụt điểm. ', False, False, TEXT_PRIMARY, 8.3),
              ('PSI p_mlp=0,0565 ổn định; tx_density trôi 1,49.', True, False, CYAN, 8.2)], space_after=0),
    ], line_spacing=1.12, margin_lr=0.0, margin_tb=0.0)

    add_notes(s, (
        "Slide 14: Trình bày 3 phân vùng rõ ràng: (1) R3 so sánh 5 phương pháp mất cân bằng + Reliability Diagram + Brier (0,0365 -> 0,000562 nhờ Dal Pozzolo [4]); "
        "(2) R4 so sánh PCA SPE (F1=0,7320, R@1%=77,03%) & T² (AP=0,0271) với MLP (0,8030) + đường nhu cầu nhãn (25% nhãn giữ ~99% đỉnh); "
        "(3) Bảng đủ 10 mẫu lỗi Test (5 FP, 5 FN) từ b92_error_10_samples.csv kèm nguyên nhân và PSI drift."
    ))


# =============================================================================
# SLIDE 15 – KẾT LUẬN, HẠN CHẾ VÀ ĐỊNH HƯỚNG PHÁT TRIỂN
# =============================================================================
def build_slide_15(prs, d):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(s, 15, 15, 'PHẦN 4 · KẾT LUẬN & ĐỊNH HƯỚNG',
                      'Giải đáp 4 Câu hỏi Nghiên cứu, Hạn chế & Định hướng Phát triển',
                      'Phần 4 · Kết luận', kicker_color=GREEN)

    # 2x2 Grid for the 4 Mandatory Research Questions
    q_cards = [
        ('1. Khả tách tuyến tính & Tác động tới PLA / Pocket?', BLUE_TECH, 0.45, 0.94, [
            rich([('• Trả lời: ', True, False, RED_BRIGHT, 9.2),
                  ('Tập Train KHÔNG khả tách tuyến tính ', True, False, WHITE, 9.2),
                  ('(LP HiGHS Infeasible trên 5.342 mẫu; cụm gian lận dạng phi lồi XOR).', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
            rich([('• Hệ quả: ', True, False, CYAN, 9.2),
                  ('PLA không hội tụ, dao động mạnh (lỗi Train 236,8±94,0; AP_val 0,5953±0,2100). Pocket lưu w̃_best cắt SD 10,5× (AP_val 0,7050±0,0200; Test 0,7454).',
                   False, False, TEXT_PRIMARY, 8.9)], space_after=0),
        ]),
        ('2. MLP có vượt Logistic về AP có ý nghĩa thống kê?', GREEN, 6.76, 0.94, [
            rich([('• Kết quả Test: ', True, False, GREEN_BRIGHT, 9.2),
                  ('MLP [64,32] đạt 0,8030 [0,7163; 0,8775] > Logistic mới 0,7740 (+0,0290).', False, False, WHITE, 9.0)], space_after=3),
            rich([('• Kiểm định ghép cặp: ', True, False, AMBER_BRIGHT, 9.2),
                  ('Bootstrap ΔAP = +0,0279 [−0,0134; +0,0850] (p=0,2420); DeLong p=0,5715; McNemar p=0,0633 ⇒ ',
                   False, False, TEXT_PRIMARY, 8.9),
                  ('CHƯA có ý nghĩa ở α=0,05 do Test chỉ có 74 ca.', True, False, AMBER_BRIGHT, 8.9)], space_after=0),
        ]),
        ('3. Ngưỡng tối ưu theo chi phí khác ngưỡng F1-max thế nào?', AMBER, 0.45, 2.74, [
            rich([('• Khác biệt cơ chế: ', True, False, AMBER_BRIGHT, 9.2),
                  ('τ_F1 = 0,959 cố định (~52 CB) bỏ qua Amount (tốn 3.164–3.580€).', False, False, TEXT_PRIMARY, 8.9)], space_after=3),
            rich([('• Ngưỡng R2 & Bayes [4]: ', True, False, GREEN_BRIGHT, 9.2),
                  ('τ* dịch nhạy theo c: c=2€→0,260 (270 CB), c=5–10€→0,961 (51 CB, tiết kiệm 182€ vs τ=0,5 ở c=10€); quy tắc Bayes p_cal·Amount>c thấp nhất ở c=5€ (3.041,70€) & 10€ (3.307,73€).',
                   False, False, TEXT_PRIMARY, 8.8)], space_after=0),
        ]),
        ('4. V1–V28 đã là PC, PCA lần 2 & LDA còn giá trị gì?', CYAN, 6.76, 2.74, [
            rich([('• PCA lần 2 (34 biến): ', True, False, CYAN, 9.2),
                  ('Không nén mạnh (k=26 giữ 90,78%) & làm giảm AP Logistic (0,7518→0,6743); nhưng ', False, False, TEXT_PRIMARY, 8.9),
                  ('PCA SPE (k=30) bắt bất thường không nhãn đạt F1=0,7320 (R@1%=77,03%)!', True, False, GREEN_BRIGHT, 8.9)], space_after=3),
            rich([('• LDA 1D có giám sát: ', True, False, BLUE_BRIGHT, 9.2),
                  ('Nén 34 → 1 trục vẫn bảo toàn AP_val = 0,7623 để sàng lọc nhanh.', False, False, TEXT_PRIMARY, 8.9)], space_after=0),
        ]),
    ]
    for qt, col, qx, qy, qlines in q_cards:
        add_card(s, qx, qy, 6.12, 1.70, qt, accent_color=col, title_size=10.0)
        add_textbox(s, qx + 0.09, qy + 0.36, 5.94, 1.28, qlines, line_spacing=1.13, margin_lr=0.02, margin_tb=0.0)

    # Bottom 3 Cards: Highlights | Limitations | Practical Application & Future + Thank you strip
    add_card(s, 0.45, 4.56, 3.96, 1.94, 'Kết quả Nổi bật nhất', accent_color=GREEN, title_size=10.0)
    add_textbox(s, 0.55, 4.92, 3.76, 1.52, [
        rich([('• Tự cài 100% NumPy: ', True, False, GREEN_BRIGHT, 8.9), ('GradCheck ≤ 2,8×10⁻⁹; B7 tính tay khớp ≤ 10⁻⁴; MyPCA khớp 1,52×10⁻¹⁴.', False, False, TEXT_PRIMARY, 8.6)], space_after=3),
        rich([('• Hiệu năng & Nghiệp vụ: ', True, False, CYAN, 8.9), ('MLP đạt AP_test = 0,8030, R@0,5% = 85,14%; Bayes [4] tối ưu chi phí; 25% nhãn giữ ~99% đỉnh.', False, False, TEXT_PRIMARY, 8.6)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.0, margin_tb=0.0)

    add_card(s, 4.55, 4.56, 4.10, 1.94, 'Hạn chế Dữ liệu & Mô hình', accent_color=RED_FRAUD, title_size=10.0)
    add_textbox(s, 4.65, 4.92, 3.90, 1.52, [
        rich([('• Thiếu mã chủ thẻ & merchant [4.2g]: ', True, False, RED_BRIGHT, 8.8), ('Không tạo được đặc trưng RFM theo khách hàng → bỏ sót 4 ca FN trong lõi bình thường.', False, False, TEXT_PRIMARY, 8.5)], space_after=3),
        rich([('• Rò rỉ tiềm ẩn & thời lượng ngắn: ', True, False, AMBER_BRIGHT, 8.8), ('V1–V28 đã PCA trên cả 48h; dữ liệu 2 ngày (74 ca Test) làm CI rộng & tx_density trôi PSI=1,49.', False, False, TEXT_PRIMARY, 8.5)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.0, margin_tb=0.0)

    add_card(s, 8.79, 4.56, 4.09, 1.94, 'Ứng dụng & Hướng Phát triển', accent_color=BLUE_TECH, title_size=10.0)
    add_textbox(s, 8.89, 4.92, 3.89, 1.52, [
        rich([('• Triển khai 3 tầng tại ngân hàng: ', True, False, CYAN, 8.8), ('(1) MLP xếp hạng + Logistic giải trình; (2) Hiệu chỉnh Bayes [4] + luật p_cal·Amt>c; (3) PCA SPE lọc zero-day & chọn nhãn 25%.', False, False, TEXT_PRIMARY, 8.5)], space_after=3),
        rich([('• Hướng mở rộng: ', True, False, GREEN_BRIGHT, 8.8), ('Bổ sung RFM dài ngày theo chủ thẻ, chuẩn hóa mật độ theo khung giờ tuần & cảnh báo PSI tự động.', False, False, TEXT_PRIMARY, 8.5)], space_after=0),
    ], line_spacing=1.13, margin_lr=0.0, margin_tb=0.0)

    # Thank you + Reproducibility strip
    add_rect(s, 0.45, 6.58, 12.43, 0.44, fill=NAVY_ELEV, border=CYAN, border_pt=1.0, rounded=True)
    add_textbox(s, 0.58, 6.61, 12.17, 0.38, [
        rich([
            ('TRÂN TRỌNG CẢM ƠN THẦY/CÔ VÀ HỘI ĐỒNG ĐÃ LẮNG NGHE!   |   ', True, False, WHITE, 9.8),
            ('Tái lập toàn trình: ', False, False, GRAY_LIGHT, 9.2),
            ('python run_all.py --seed 2037', True, False, GREEN_BRIGHT, 9.2, FONT_MONO),
            ('  (2.421s ≤ 60p)', False, False, CYAN, 9.2),
        ], space_after=0, align=PP_ALIGN.CENTER)
    ], valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)

    add_notes(s, (
        "Slide 15 – Kết luận: Trả lời trực diện cả 4 câu hỏi nghiên cứu bắt buộc dựa trên số liệu thật của Nhóm 11, "
        "tổng hợp kết quả nổi bật nhất, nêu thẳng hạn chế (thiếu mã chủ thẻ RFM, V1-V28 PCA toàn cục, chuỗi 48h ngắn), "
        "đề xuất kiến trúc ứng dụng thực tế 3 tầng và cảm ơn hội đồng."
    ))


def main():
    d = load_data()
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    builders = [
        build_slide_1, build_slide_2, build_slide_3, build_slide_4, build_slide_5,
        build_slide_6, build_slide_7, build_slide_8, build_slide_9, build_slide_10,
        build_slide_11, build_slide_12, build_slide_13, build_slide_14, build_slide_15,
    ]
    for fn in builders:
        fn(prs, d)

    out_pptx = os.path.join(REPORT_DIR, 'HMNC_BCCD_N11_De1_Slide.pptx')
    prs.save(out_pptx)
    print(f'✓ Đã tạo bộ slide ({len(prs.slides)} trang chiếu): {out_pptx}')


if __name__ == '__main__':
    main()
