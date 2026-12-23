"""
omml_helper.py – Tiện ích Word (A4, TNR 13pt, công thức OMML chuẩn, bảng, hình, mã nguồn)
Đề 1 – Nhóm 11 | SEED = 2037
"""

import os
import re
from lxml import etree
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

XSL_PATH = r'C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL'
_MML_XSLT = etree.XSLT(etree.parse(XSL_PATH)) if os.path.isfile(XSL_PATH) else None

NAVY = RGBColor(0x1B, 0x36, 0x5D)
DARK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x4B, 0x55, 0x63)

_TAG_RE = re.compile(r'(<(?:b|i|code|sub|sup)>|</(?:b|i|code|sub|sup)>)')


def setup_document() -> Document:
    """Khởi tạo Document chuẩn A4, lề 2/2/3/2 cm, Times New Roman 13 pt, giãn dòng 1.3."""
    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.PORTRAIT
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.0)
    sec.footer_distance = Cm(1.0)
    sec.header_distance = Cm(1.0)

    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(13)
    normal.font.color.rgb = DARK
    normal._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    pf = normal.paragraph_format
    pf.line_spacing = 1.3
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for lvl, sz, sb, sa in [
        ('Heading 1', 15, 10, 6),
        ('Heading 2', 13.5, 10, 4),
        ('Heading 3', 13, 7, 3),
    ]:
        st = doc.styles[lvl]
        st.font.name = 'Times New Roman'
        st.font.size = Pt(sz)
        st.font.bold = True
        st.font.color.rgb = NAVY
        st._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)
        st.paragraph_format.line_spacing = 1.25
        st.paragraph_format.keep_with_next = True

    for toc_name, left_cm in [('TOC 1', 0.0), ('TOC 2', 0.5), ('TOC 3', 1.0)]:
        if toc_name in doc.styles:
            ts = doc.styles[toc_name]
            ts.font.name = 'Times New Roman'
            ts.font.size = Pt(10.8)
            ts._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
            ts.paragraph_format.space_before = Pt(0)
            ts.paragraph_format.space_after = Pt(0.5)
            ts.paragraph_format.line_spacing = 1.10
            ts.paragraph_format.left_indent = Cm(left_cm)
    return doc


def new_section(doc: Document, fmt: str = 'decimal', restart_at: int = None,
                suppress_footer: bool = False):
    """Tạo section mới (ngắt trang sạch, không liên kết header/footer cũ)."""
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    sec.orientation = WD_ORIENT.PORTRAIT
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.0)
    sec.footer_distance = Cm(1.0)
    sec.header_distance = Cm(1.0)
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False

    pg_num = OxmlElement('w:pgNumType')
    pg_num.set(qn('w:fmt'), fmt)
    if restart_at is not None:
        pg_num.set(qn('w:start'), str(restart_at))
    sec._sectPr.append(pg_num)

    if suppress_footer:
        return sec

    ftr = sec.footer
    p = ftr.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    fld = parse_xml(
        f'<w:fldSimple {nsdecls("w")} w:instr="PAGE">'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/>'
        '<w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>'
    )
    p._p.append(fld)
    return sec


def add_toc_field(doc: Document):
    """Chèn trường TOC chuẩn Word để Word COM tự cập nhật số trang thực."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    run = p.add_run()
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin" w:dirty="true"/>' % nsdecls('w'))
    instr = parse_xml(r'<w:instrText %s xml:space="preserve"> TOC \o "1-3" \h \z \u </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fldChar1)
    run._r.append(instr)
    run._r.append(fldChar2)
    r_placeholder = p.add_run('Mục lục sẽ tự động cập nhật số trang khi mở hoặc xuất PDF.')
    r_placeholder.font.name = 'Times New Roman'
    r_placeholder.font.size = Pt(11)
    r_placeholder.font.italic = True
    r_placeholder.font.color.rgb = MUTED
    r_end = p.add_run()
    r_end._r.append(fldChar3)


def _append_rich_runs(paragraph, text: str, font_size: float = 13.0,
                      base_color: RGBColor = DARK, base_bold: bool = False,
                      base_italic: bool = False):
    """Phân tích thẻ <b>, <i>, <code>, <sub>, <sup> an toàn, không xung đột dấu '_'."""
    tokens = _TAG_RE.split(text)
    bold = base_bold
    italic = base_italic
    code = False
    sub = False
    sup = False
    for tok in tokens:
        if not tok:
            continue
        if tok == '<b>':
            bold = True
        elif tok == '</b>':
            bold = base_bold
        elif tok == '<i>':
            italic = True
        elif tok == '</i>':
            italic = base_italic
        elif tok == '<code>':
            code = True
        elif tok == '</code>':
            code = False
        elif tok == '<sub>':
            sub = True
        elif tok == '</sub>':
            sub = False
        elif tok == '<sup>':
            sup = True
        elif tok == '</sup>':
            sup = False
        else:
            r = paragraph.add_run(tok)
            r.bold = bold
            r.italic = italic
            r.font.size = Pt(font_size - 1.5 if code else font_size)
            r.font.name = 'Consolas' if code else 'Times New Roman'
            r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Consolas' if code else 'Times New Roman')
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A) if code else base_color
            if sub:
                r.font.subscript = True
            if sup:
                r.font.superscript = True


def add_p(doc, text: str, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size: float = 13.0,
          space_after: float = 4.0, indent: float = 0.0, bold: bool = False,
          italic: bool = False, color: RGBColor = DARK, keep_with_next: bool = False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = 1.3
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if indent > 0:
        pf.first_line_indent = Cm(indent)
    pf.keep_with_next = keep_with_next
    _append_rich_runs(p, text, font_size=size, base_color=color,
                      base_bold=bold, base_italic=italic)
    return p


def add_bullet(doc, text: str, level: int = 0, size: float = 13.0, space_after: float = 4.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.3
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.left_indent = Cm(0.75 + 0.5 * level)
    pf.first_line_indent = Cm(-0.35)
    bullet_char = '•  ' if level == 0 else '–  '
    r0 = p.add_run(bullet_char)
    r0.font.name = 'Times New Roman'
    r0.font.size = Pt(size)
    r0.font.bold = True
    r0.font.color.rgb = NAVY
    _append_rich_runs(p, text, font_size=size)
    return p


def add_chapter_heading(doc, title: str, page_break: bool = True):
    h = doc.add_heading(title, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h.paragraph_format.page_break_before = page_break
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" '
        'w:space="4" w:color="1B365D"/></w:pBdr>'
    )
    h._p.get_or_add_pPr().append(pBdr)
    return h


def add_h2(doc, title: str):
    return doc.add_heading(title, level=2)


def add_h3(doc, title: str):
    return doc.add_heading(title, level=3)


def _set_cell_borders_none(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/>'
        '<w:bottom w:val="none"/><w:right w:val="none"/></w:tcBorders>'
    )
    tcPr.append(borders)


def _set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:cantSplit'))


def _set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:tblHeader'))


def mml_to_omml_xml(mml_inner: str, block: bool = True) -> str:
    """Chuyển MathML sang Word OMML qua MML2OMML.XSL."""
    disp = ' display="block"' if block else ''
    full_mml = f'<math xmlns="http://www.w3.org/1998/Math/MathML"{disp}>{mml_inner}</math>'
    omml_root = _MML_XSLT(etree.fromstring(full_mml)).getroot()
    return etree.tostring(omml_root, encoding='unicode')


def add_omml_equation(doc, mml_inner: str, eq_num: str = None, annotation: str = None):
    """
    Chèn công thức Word OMML chính thức (căn giữa trong khung 14,3 cm)
    kèm số thứ tự bên phải (1,7 cm) và đoạn chú thích tham số bên dưới.
    """
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_row_cant_split(tbl.rows[0])

    c0, c1 = tbl.rows[0].cells[0], tbl.rows[0].cells[1]
    c0.width = Cm(14.3)
    c1.width = Cm(1.7)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    _set_cell_borders_none(c0)
    _set_cell_borders_none(c1)

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(3)
    p0.paragraph_format.space_after = Pt(3)
    p0.paragraph_format.line_spacing = 1.15
    if annotation:
        p0.paragraph_format.keep_with_next = True

    if _MML_XSLT is not None:
        omml_str = mml_to_omml_xml(mml_inner, block=True)
        p0._p.append(parse_xml(omml_str))
    else:
        p0.add_run(re.sub(r'<[^>]+>', '', mml_inner))

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(3)
    p1.paragraph_format.space_after = Pt(3)
    if annotation:
        p1.paragraph_format.keep_with_next = True
    if eq_num:
        rn = p1.add_run(f'({eq_num})')
        rn.font.name = 'Times New Roman'
        rn.font.size = Pt(12.5)
        rn.font.color.rgb = DARK

    if annotation:
        pa = doc.add_paragraph()
        pa.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pa.paragraph_format.space_before = Pt(1)
        pa.paragraph_format.space_after = Pt(6)
        pa.paragraph_format.line_spacing = 1.25
        pa.paragraph_format.left_indent = Cm(0.4)
        _append_rich_runs(pa, annotation, font_size=12.0, base_color=MUTED)
    return tbl


def add_figure(doc, img_path: str, caption: str, width_cm: float = 15.0):
    """Chèn ảnh kèm chú thích (Hình X: ...), không bị ngắt tách khỏi chú thích."""
    if not os.path.isfile(img_path):
        add_p(doc, f'[Thiếu ảnh: {img_path}]', italic=True)
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(3)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Cm(min(width_cm, 15.6)))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.line_spacing = 1.15
    _append_rich_runs(p_cap, caption, font_size=11.5, base_italic=True, base_color=MUTED)


def add_styled_table(doc, headers: list, rows: list, caption: str = None,
                     col_widths_cm: list = None, font_size: float = 10.5,
                     align_cols: list = None):
    """Tạo bảng đẹp (header lặp trang, dòng không cắt đôi, zebra striping)."""
    if caption:
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_cap.paragraph_format.space_before = Pt(4)
        p_cap.paragraph_format.space_after = Pt(2)
        p_cap.paragraph_format.keep_with_next = True
        _append_rich_runs(p_cap, caption, font_size=12.0, base_color=NAVY)

    n_cols = len(headers)
    tbl = doc.add_table(rows=1 + len(rows), cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    tblPr = tbl._tbl.tblPr
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        '<w:left w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '</w:tblBorders>'
    )
    tblPr.append(tblBorders)

    def _style_cell(cell, text, bg_hex, bold=False, color=DARK,
                    align=WD_ALIGN_PARAGRAPH.LEFT, width_cm=None, keep_next=False):
        if width_cm is not None:
            cell.width = Cm(width_cm)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        tcPr = cell._tc.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex}"/>')
        tcPr.append(shd)
        tcMar = parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            '<w:top w:w="50" w:type="dxa"/><w:bottom w:w="50" w:type="dxa"/>'
            '<w:left w:w="75" w:type="dxa"/><w:right w:w="75" w:type="dxa"/>'
            '</w:tcMar>'
        )
        tcPr.append(tcMar)
        p = cell.paragraphs[0]
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.12
        p.paragraph_format.keep_with_next = keep_next
        _append_rich_runs(p, str(text), font_size=font_size, base_color=color, base_bold=bold)

    _set_row_header(tbl.rows[0])
    _set_row_cant_split(tbl.rows[0])
    for j, h in enumerate(headers):
        w = col_widths_cm[j] if col_widths_cm else None
        al = align_cols[j] if align_cols else WD_ALIGN_PARAGRAPH.CENTER
        _style_cell(tbl.rows[0].cells[j], h, '1B365D', bold=True,
                    color=RGBColor(0xFF, 0xFF, 0xFF), align=al, width_cm=w,
                    keep_next=(len(rows) > 0))

    for i, r in enumerate(rows):
        row_obj = tbl.rows[i + 1]
        _set_row_cant_split(row_obj)
        bg = 'F8FAFC' if i % 2 == 1 else 'FFFFFF'
        for j, val in enumerate(r):
            w = col_widths_cm[j] if col_widths_cm else None
            if align_cols:
                al = align_cols[j]
            else:
                s_val = str(val).strip()
                is_num = bool(re.match(r'^[-+±0-9.,\[\];%eE× ]+$', s_val)) and any(c.isdigit() for c in s_val)
                al = WD_ALIGN_PARAGRAPH.RIGHT if (j > 0 and is_num) else WD_ALIGN_PARAGRAPH.LEFT
            _style_cell(row_obj.cells[j], val, bg, bold=False, color=DARK, align=al, width_cm=w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2)
    sp.paragraph_format.line_spacing = 1.0
    r_sp = sp.add_run('')
    r_sp.font.size = Pt(3)
    return tbl


def add_code_block(doc, title: str, code_lines: list, font_size: float = 8.5, trailing_space: bool = True):
    """Khối mã ngắn gọn trong báo cáo (≤ 15 dòng ở thân bài), giữ liền trang."""
    if title:
        add_p(doc, f'<b>{title}</b>', size=11.5, color=NAVY, space_after=2, keep_with_next=True)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_row_cant_split(tbl.rows[0])
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(16.0)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>'))
    tcPr.append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        '<w:left w:val="single" w:sz="18" w:space="0" w:color="1B365D"/>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '</w:tcBorders>'
    ))
    tcPr.append(parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        '<w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
        '<w:left w:w="120" w:type="dxa"/><w:right w:w="100" w:type="dxa"/>'
        '</w:tcMar>'
    ))
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.12
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run('\n'.join(code_lines))
    r.font.name = 'Consolas'
    r.font.size = Pt(font_size)
    r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Consolas')
    r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    if trailing_space:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(2)
        sp.paragraph_format.line_spacing = 1.0
        sp.add_run('').font.size = Pt(3)
    return tbl


def fmt_vn(val, decimals: int = 4) -> str:
    """Định dạng số dùng dấu phẩy thập phân chuẩn tiếng Việt cho văn bản báo cáo."""
    if val is None:
        return '—'
    try:
        f = float(val)
        if f != f:
            return '—'
        s = f'{f:.{decimals}f}'
        return s.replace('.', ',')
    except (ValueError, TypeError):
        return str(val).replace('.', ',') if isinstance(val, str) else str(val)
