"""Build Slide_Smart_Garden_IoT.pptx matching Slide BigData (1).pptx HUST theme."""
import os
from copy import deepcopy
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
TEMPLATE_PATH = os.path.join(BASE_DIR, "Slide BigData (1).pptx")
OUT_PATH = os.path.join(BASE_DIR, "Slide_Smart_Garden_IoT.pptx")
REPORT_IMG_DIR = os.path.join(BASE_DIR, "bao_cao_latex", "images")
ASSET_DIR = os.path.join(BASE_DIR, "slides_assets")

# Color palette matching Slide BigData (1).pptx
C_RED = RGBColor(0xC0, 0x00, 0x00)
C_CRIMSON = RGBColor(0xB7, 0x1C, 0x1C)
C_DARK_RED = RGBColor(0x99, 0x1B, 0x1B)
C_NAVY = RGBColor(0x1E, 0x3A, 0x5F)
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)
C_TEAL_ALT = RGBColor(0x26, 0x74, 0x6B)
C_BLUE = RGBColor(0x22, 0x68, 0x9B)
C_DARK_TEXT = RGBColor(0x18, 0x2B, 0x3D)
C_BODY = RGBColor(0x33, 0x33, 0x33)
C_MUTED = RGBColor(0x47, 0x55, 0x69)
C_SLATE_SUB = RGBColor(0x56, 0x6B, 0x7B)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_CARD_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_DIVIDER = RGBColor(0xD8, 0xE2, 0xE9)
C_PILL_BG = RGBColor(0xFD, 0xEC, 0xEC)
C_TAKE_BG = RGBColor(0xFF, 0xF1, 0xF2)
C_TAKE_BORDER = RGBColor(0xFE, 0xCD, 0xD3)
C_TAKE_TEXT = RGBColor(0x88, 0x13, 0x37)
C_SLATE_BOX_BG = RGBColor(0xF1, 0xF5, 0xF9)
C_SLATE_BOX_BORDER = RGBColor(0x94, 0xA3, 0xB8)
C_SLATE_BOX_TEXT = RGBColor(0x33, 0x41, 0x55)
C_EMERALD_BG = RGBColor(0xEC, 0xFD, 0xF5)
C_EMERALD_BORDER = RGBColor(0x10, 0xB9, 0x81)
C_EMERALD_TEXT = RGBColor(0x06, 0x5F, 0x46)
C_BADGE_BG = RGBColor(0xE2, 0xE8, 0xF0)


def strip_placeholders(slide):
    for ph in list(slide.placeholders):
        sp = ph._element
        sp.getparent().remove(sp)


def set_run_font(run, name="Segoe UI", size_pt=14, bold=False, italic=False, color=C_BODY):
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_textbox(slide, left, top, width, height, text="", font_name="Segoe UI",
                size_pt=14, bold=False, italic=False, color=C_BODY,
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, word_wrap=True):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = word_wrap
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        set_run_font(r, font_name, size_pt, bold, italic, color)
    return tb


def add_rect(slide, left, top, width, height, shape_type=MSO_SHAPE.RECTANGLE,
             fill_color=None, line_color=None, line_pt=1.0, radius=None):
    sh = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if fill_color is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_color
    else:
        sh.fill.background()
    if line_color is not None:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    if radius is not None and len(sh.adjustments) > 0:
        sh.adjustments[0] = radius
    sh.shadow.inherit = False
    return sh


def add_slide_number(slide, num_str):
    add_textbox(
        slide, 11.80, 7.05, 1.05, 0.35,
        text=str(num_str), font_name="Segoe UI", size_pt=12,
        bold=False, color=C_WHITE, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE
    )


def add_picture_fit(slide, img_path, box_left, box_top, box_w, box_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    img_ratio = iw / ih
    box_ratio = box_w / box_h
    if img_ratio > box_ratio:
        w = box_w
        h = box_w / img_ratio
    else:
        h = box_h
        w = box_h * img_ratio
    left = box_left + (box_w - w) / 2
    top = box_top + (box_h - h) / 2
    slide.shapes.add_picture(img_path, Inches(left), Inches(top), Inches(w), Inches(h))


def add_comparison_header(slide, pill_text, title_text, slide_num, pill_w=1.45):
    pill = add_rect(
        slide, 0.50, 0.16, pill_w, 0.27,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
        fill_color=C_PILL_BG, line_color=C_CRIMSON, line_pt=0.85, radius=0.45
    )
    tf = pill.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = pill_text
    set_run_font(r, "Segoe UI", 9.5, True, False, C_CRIMSON)

    add_textbox(
        slide, 0.50, 0.44, 12.33, 0.48,
        text=title_text, font_name="Segoe UI", size_pt=26,
        bold=True, color=C_CRIMSON
    )
    add_rect(slide, 0.50, 0.94, 12.33, 0.02, fill_color=C_DIVIDER, line_color=None)
    add_slide_number(slide, slide_num)


def add_two_content_header(slide, title_text, subtitle_text, slide_num):
    add_textbox(
        slide, 0.55, 0.28, 12.23, 0.58,
        text=title_text, font_name="Segoe UI", size_pt=27,
        bold=True, color=C_RED
    )
    add_rect(slide, 0.55, 0.92, 1.80, 0.05, fill_color=C_RED, line_color=None)
    add_textbox(
        slide, 0.55, 1.04, 12.20, 0.36,
        text=subtitle_text, font_name="Segoe UI", size_pt=14,
        bold=False, italic=True, color=C_MUTED
    )
    add_slide_number(slide, slide_num)


def add_takeaway_strip(slide, label, body_text, left=0.50, top=5.90, width=9.45, height=0.62):
    strip = add_rect(
        slide, left, top, width, height,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
        fill_color=C_TAKE_BG, line_color=C_TAKE_BORDER, line_pt=1.0, radius=0.14
    )
    tf = strip.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.16)
    tf.margin_right = Inches(0.16)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r1 = p.add_run()
    r1.text = label + " "
    set_run_font(r1, "Segoe UI", 13.5, True, False, C_TAKE_TEXT)
    r2 = p.add_run()
    r2.text = body_text
    set_run_font(r2, "Segoe UI", 13.5, False, False, C_TAKE_TEXT)


def add_rich_bullets(slide, left, top, width, height, items, lead_color, size_pt=14.0, space_after_pt=8):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for idx, (lead, rest) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        p.line_spacing = 1.15
        r1 = p.add_run()
        r1.text = f"• {lead}: "
        set_run_font(r1, "Segoe UI", size_pt, True, False, lead_color)
        r2 = p.add_run()
        r2.text = rest
        set_run_font(r2, "Segoe UI", size_pt, False, False, C_BODY)
    return tb


def add_card_shell(slide, left, top, width, height, header_h, header_color, title, subtitle=""):
    add_rect(
        slide, left, top, width, height,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
        fill_color=C_CARD_BG, line_color=C_BORDER, line_pt=1.25, radius=0.05
    )
    hdr = add_rect(
        slide, left, top, width, header_h,
        shape_type=MSO_SHAPE.ROUND_2_SAME_RECTANGLE,
        fill_color=header_color, line_color=None, radius=0.14
    )
    tf = hdr.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.16)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.LEFT
    r0 = p0.add_run()
    r0.text = title
    set_run_font(r0, "Segoe UI", 15.0 if subtitle else 13.5, True, False, C_WHITE)
    if subtitle:
        p1 = tf.add_paragraph()
        p1.alignment = PP_ALIGN.LEFT
        r1 = p1.add_run()
        r1.text = subtitle
        set_run_font(r1, "Segoe UI", 11.5, False, False, C_WHITE)


def update_cell_text(cell, text, font_name="Lato", size_pt=18, bold=False, color=C_WHITE):
    tf = cell.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    # Clear extra paragraphs
    while len(tf.paragraphs) > 1:
        p_el = tf.paragraphs[-1]._p
        p_el.getparent().remove(p_el)
    p = tf.paragraphs[0]
    p.clear()
    r = p.add_run()
    r.text = text
    set_run_font(r, font_name, size_pt, bold, False, color)


def edit_kept_slide_2(slide):
    # Title -> Nhóm thực hiện
    sh_title = slide.shapes[0]
    tf = sh_title.text_frame
    while len(tf.paragraphs) > 1:
        tf.paragraphs[-1]._p.getparent().remove(tf.paragraphs[-1]._p)
    p = tf.paragraphs[0]
    p.clear()
    r = p.add_run()
    r.text = "Nhóm thực hiện"
    set_run_font(r, "Lato", 40, True, False, C_WHITE)

    tbl_shape = slide.shapes[1]
    tbl_shape.left = Inches(4.14)
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(3.20)
    tbl.columns[1].width = Inches(1.85)
    # Remove 5th row (index 4)
    tbl._tbl.remove(tbl.rows[4]._tr)
    members = [
        ("Nguyễn Minh Giang", "20235318"),
        ("Nguyễn Huy Cường", "20235285"),
        ("Vũ Đức Dương", "20235313"),
        ("Nguyễn Ngọc Sơn", "20235416"),
    ]
    for idx, (name, mssv) in enumerate(members):
        c0, c1 = tbl.rows[idx].cells[0], tbl.rows[idx].cells[1]
        c0.margin_left = c0.margin_right = Inches(0.06)
        c1.margin_left = c1.margin_right = Inches(0.06)
        update_cell_text(c0, name, "Lato", 20, False, C_WHITE)
        update_cell_text(c1, mssv, "Lato", 20, False, C_WHITE)
        c1.text_frame.word_wrap = False


def edit_kept_slide_3(slide):
    # Update slide number placeholder
    for sh in slide.shapes:
        if sh.is_placeholder and "Slide Number" in sh.name:
            sh.text_frame.paragraphs[0].text = "3"
        elif sh.has_table:
            tbl = sh.table
            tbl._tbl.remove(tbl.rows[4]._tr)
            tasks = [
                ("Nguyễn Minh Giang", "Kiến trúc tổng thể, Backend FastAPI/SQLite, Cloudflare Tunnel, Flutter App & Gemini"),
                ("Nguyễn Huy Cường", "Sơ đồ đấu nối, lắp ráp phần cứng ESP32, nguồn 5V–5A, Relay & hiệu chuẩn cảm biến"),
                ("Vũ Đức Dương", "Firmware ESP32 (2 OLED I2C, Captive Portal Flash NVS, AUTO Hysteresis, WSS)"),
                ("Nguyễn Ngọc Sơn", "Web Dashboard (HTML/Tailwind/Chart.js), kịch bản kiểm thử & biên tập báo cáo"),
            ]
            for idx, (name, role) in enumerate(tasks):
                update_cell_text(tbl.rows[idx].cells[0], name, "Segoe UI", 16, True, C_DARK_TEXT)
                update_cell_text(tbl.rows[idx].cells[1], role, "Segoe UI", 15, False, C_BODY)


def edit_kept_slide_4(slide):
    # Keep Picture 3 (HUST logo), edit two textboxes + slide number
    text_boxes = []
    for sh in slide.shapes:
        if sh.is_placeholder and "Slide Number" in sh.name:
            sh.text_frame.paragraphs[0].text = "4"
        elif sh.has_text_frame:
            text_boxes.append(sh)

    # text_boxes[0]: main title, text_boxes[1]: GVHD / Mã lớp
    if len(text_boxes) >= 2:
        t0 = text_boxes[0]
        t0.left, t0.top, t0.width, t0.height = Inches(0.42), Inches(1.85), Inches(12.15), Inches(2.05)
        tf = t0.text_frame
        tf.word_wrap = True
        while len(tf.paragraphs) > 1:
            tf.paragraphs[-1]._p.getparent().remove(tf.paragraphs[-1]._p)
        p0 = tf.paragraphs[0]
        p0.clear()
        p0.space_after = Pt(8)
        r0 = p0.add_run()
        r0.text = "HỆ THỐNG VƯỜN THÔNG MINH IoT"
        set_run_font(r0, "Lato", 42, True, False, C_RED)
        p1 = tf.add_paragraph()
        r1 = p1.add_run()
        r1.text = "ĐIỀU KHIỂN ĐA NỀN TẢNG & TRỢ LÝ ẢO GEMINI"
        set_run_font(r1, "Lato", 36, True, False, C_RED)

        t1 = text_boxes[1]
        t1.left, t1.top, t1.width, t1.height = Inches(0.42), Inches(4.20), Inches(9.00), Inches(1.10)
        tf1 = t1.text_frame
        tf1.word_wrap = True
        while len(tf1.paragraphs) > 1:
            tf1.paragraphs[-1]._p.getparent().remove(tf1.paragraphs[-1]._p)
        pa = tf1.paragraphs[0]
        pa.clear()
        pa.space_after = Pt(4)
        ra = pa.add_run()
        ra.text = "GVHD: Lê Bá Vui"
        set_run_font(ra, "Lato", 26, False, False, C_RED)
        pb = tf1.add_paragraph()
        rb = pb.add_run()
        rb.text = "Mã lớp: 172929  •  IoT Ứng Dụng — 2026.1"
        set_run_font(rb, "Lato", 25, False, False, C_RED)


def edit_kept_slide_demo(slide):
    # Originally Slide 33 (Title Slide red background)
    sh = slide.shapes[0]
    sh.left, sh.top, sh.width, sh.height = Inches(0.80), Inches(1.12), Inches(11.73), Inches(0.74)
    tf = sh.text_frame
    while len(tf.paragraphs) > 1:
        tf.paragraphs[-1]._p.getparent().remove(tf.paragraphs[-1]._p)
    p = tf.paragraphs[0]
    p.clear()
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "DEMO SẢN PHẨM & VIDEO TỔNG HỢP"
    set_run_font(r, "Lato", 38, True, False, C_WHITE)

    add_textbox(
        slide, 1.00, 1.88, 11.33, 0.40,
        text="Trình tự 5 kịch bản thực nghiệm trên mô hình phần cứng, Web, Google Home, Gemini & chế độ AUTO",
        font_name="Lato", size_pt=16.5, bold=False, color=RGBColor(0xFE, 0xE2, 0xE2),
        align=PP_ALIGN.CENTER
    )

    row1 = [
        ("01 · Captive Portal Wi-Fi [00:02]", "Kết nối AP SmartGarden_Setup, quét Wi-Fi, lưu Flash NVS & tự reboot."),
        ("02 · Web Dashboard [00:42]", "Bật/tắt Đèn LED, Quạt, Bơm realtime từ https://iot.mlem.food."),
        ("03 · Google Home Cloud [01:06]", "OAuth 2.0 đồng bộ 5 thiết bị vườn hai chiều Google Home ↔ Web."),
    ]
    for idx, (head, desc) in enumerate(row1):
        ax = 0.88 + idx * 3.92
        box = add_rect(
            slide, ax, 2.48, 3.72, 1.32,
            shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
            fill_color=RGBColor(0x8B, 0x00, 0x00),
            line_color=RGBColor(0xFC, 0xA5, 0xA5), line_pt=1.0, radius=0.10
        )
        btf = box.text_frame
        btf.word_wrap = True
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        btf.margin_left = Inches(0.16)
        btf.margin_right = Inches(0.14)
        p0 = btf.paragraphs[0]
        p0.space_after = Pt(4)
        r0 = p0.add_run()
        r0.text = head
        set_run_font(r0, "Segoe UI", 14.5, True, False, C_WHITE)
        p1 = btf.add_paragraph()
        r1 = p1.add_run()
        r1.text = desc
        set_run_font(r1, "Segoe UI", 12.0, False, False, RGBColor(0xFE, 0xE2, 0xE2))

    row2 = [
        ("04 · Giọng nói tiếng Việt Gemini [01:41]", "Khẩu lệnh đơn (\"Bật/Tắt đèn vườn\", \"Bật quạt\", \"Bật máy bơm\") & lệnh gộp (\"Tắt quạt và tắt máy bơm\") qua @Google Home."),
        ("05 · Chế độ Tự động AUTO (Hysteresis) [02:39]", "Bơm tự bật/ngắt theo độ ẩm đất; quạt bật khi vượt 32,0°C (đạt 34,1°C), giữ chạy qua vùng trễ rồi tự ngắt ở 28,9°C."),
    ]
    for idx, (head, desc) in enumerate(row2):
        ax = 0.88 + idx * 5.88
        box = add_rect(
            slide, ax, 3.98, 5.68, 1.32,
            shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
            fill_color=RGBColor(0x8B, 0x00, 0x00),
            line_color=RGBColor(0xFC, 0xA5, 0xA5), line_pt=1.0, radius=0.10
        )
        btf = box.text_frame
        btf.word_wrap = True
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        btf.margin_left = Inches(0.18)
        btf.margin_right = Inches(0.16)
        p0 = btf.paragraphs[0]
        p0.space_after = Pt(4)
        r0 = p0.add_run()
        r0.text = head
        set_run_font(r0, "Segoe UI", 15.0, True, False, C_WHITE)
        p1 = btf.add_paragraph()
        r1 = p1.add_run()
        r1.text = desc
        set_run_font(r1, "Segoe UI", 12.2, False, False, RGBColor(0xFE, 0xE2, 0xE2))

    # Bottom clickable Video Tổng hợp bar (high contrast light pill on dark red bg)
    vbar = add_rect(
        slide, 0.88, 5.52, 11.56, 0.68,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
        fill_color=RGBColor(0xFF, 0xFB, 0xEB),
        line_color=RGBColor(0xFD, 0xE0, 0x47), line_pt=1.5, radius=0.18
    )
    vtf = vbar.text_frame
    vtf.word_wrap = True
    vtf.vertical_anchor = MSO_ANCHOR.MIDDLE
    vtf.margin_left = Inches(0.18)
    vtf.margin_right = Inches(0.18)
    vp = vtf.paragraphs[0]
    vp.alignment = PP_ALIGN.CENTER
    vr1 = vp.add_run()
    vr1.text = "VIDEO TỔNG HỢP (04:14 — Google Drive):  "
    set_run_font(vr1, "Segoe UI", 13.0, True, False, C_DARK_RED)
    vr2 = vp.add_run()
    vr2.text = "https://drive.google.com/file/d/1dYXX2Y5RJci6RJ1LEdVXNBKWOyvWyAYt/view?usp=drive_link"
    set_run_font(vr2, "Segoe UI", 12.2, True, False, C_BLUE)
    vr2.hyperlink.address = "https://drive.google.com/file/d/1dYXX2Y5RJci6RJ1LEdVXNBKWOyvWyAYt/view?usp=drive_link"


def edit_kept_slide_thanks(slide):
    for sh in slide.shapes:
        if sh.is_placeholder and "Slide Number" in sh.name:
            sh.text_frame.paragraphs[0].text = "15"
    add_textbox(
        slide, 2.50, 3.85, 8.33, 0.60,
        text="Cảm ơn thầy và các bạn đã lắng nghe!",
        font_name="Lato", size_pt=22, bold=False, color=C_MUTED,
        align=PP_ALIGN.CENTER
    )


def build_slide_5(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[2])  # Section Header
    strip_placeholders(slide)
    add_textbox(
        slide, 0.45, 0.14, 10.50, 0.52,
        text="Bài toán & Mục tiêu hệ thống", font_name="Segoe UI",
        size_pt=26, bold=True, color=C_RED
    )
    add_textbox(
        slide, 0.47, 1.04, 11.40, 0.40,
        text="Mục tiêu: Tự động hóa chăm sóc cây trồng, giám sát – điều khiển mọi nơi và bảo vệ phần cứng an toàn.",
        font_name="Segoe UI", size_pt=16, bold=False, color=C_DARK_TEXT
    )
    # Dividers
    add_rect(slide, 0.47, 1.60, 11.95, 0.015, fill_color=C_DIVIDER)
    add_rect(slide, 0.47, 3.42, 11.95, 0.015, fill_color=C_DIVIDER)
    add_rect(slide, 0.47, 5.30, 11.95, 0.015, fill_color=C_DIVIDER)
    add_rect(slide, 6.42, 1.90, 0.015, 3.15, fill_color=C_DIVIDER)

    pillars = [
        (0.49, 1.98, "01", C_BLUE, "Tự chủ tại biên (Edge Autonomy)",
         "Đọc DHT11 & ẩm đất mỗi 2 giây; chạy AUTO Hysteresis độc lập ngay cả khi mất mạng."),
        (6.69, 1.98, "02", C_BLUE, "Cấu hình Wi-Fi không nạp lại code",
         "Lưu Wi-Fi vào Flash NVS; tự phát Captive Portal SmartGarden_Setup khi đổi mạng."),
        (0.49, 3.72, "03", C_BLUE, "Điều khiển thời gian thực đa nền tảng",
         "Đồng bộ hai chiều < 500ms giữa ESP32, Web Dashboard (iot.mlem.food) & Flutter App."),
        (6.69, 3.72, "04", C_TEAL_ALT, "Trợ lý ảo giọng nói Gemini",
         "Tích hợp Google Smart Home Cloud-to-cloud, điều khiển tiếng Việt rảnh tay 5 thiết bị."),
    ]
    for px, py, num, col, title, desc in pillars:
        add_rect(slide, px, py + 0.06, 0.06, 1.15, fill_color=col)
        add_textbox(slide, px + 0.18, py, 0.55, 0.42, num, "Segoe UI", 19, True, False, col)
        add_textbox(slide, px + 0.82, py, 4.95, 0.44, title, "Segoe UI", 19, True, False, C_DARK_TEXT)
        add_textbox(slide, px + 0.82, py + 0.50, 4.90, 0.78, desc, "Segoe UI", 14.5, False, False, C_SLATE_SUB)

    tb_out = slide.shapes.add_textbox(Inches(0.47), Inches(5.55), Inches(11.60), Inches(0.55))
    tf = tb_out.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r1 = p.add_run()
    r1.text = "HƯỚNG TRÌNH BÀY: "
    set_run_font(r1, "Segoe UI", 15.5, True, False, C_RED)
    r2 = p.add_run()
    r2.text = "Giới thiệu ngắn gọn kiến trúc — phần cứng — phần mềm và Demo sản phẩm trực tiếp."
    set_run_font(r2, "Segoe UI", 15.5, True, False, C_DARK_TEXT)
    add_slide_number(slide, 5)


def build_slide_6(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[7])  # 2_Comparison
    strip_placeholders(slide)
    add_comparison_header(slide, "KIẾN TRÚC", "Kiến trúc tổng thể hệ thống (4 tầng)", 6, pill_w=1.25)
    add_rect(
        slide, 0.50, 1.06, 12.33, 5.52,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
        fill_color=C_WHITE, line_color=C_DIVIDER, line_pt=1.0, radius=0.03
    )
    add_picture_fit(slide, os.path.join(ASSET_DIR, "diag_01_kien_truc_4_tang.png"), 0.68, 1.16, 11.97, 5.32)


def build_slide_7(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[7])
    strip_placeholders(slide)
    add_comparison_header(slide, "PHẦN CỨNG", "Thiết kế phần cứng & Sơ đồ đấu nối ESP32", 7, pill_w=1.35)
    add_rect(
        slide, 0.45, 1.08, 7.80, 5.42,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
        fill_color=C_WHITE, line_color=C_DIVIDER, line_pt=1.0, radius=0.03
    )
    add_picture_fit(
        slide, os.path.join(REPORT_IMG_DIR, "fig_3_1_so_do_dau_noi_phan_cung.png"),
        0.55, 1.16, 7.60, 5.26
    )
    add_textbox(
        slide, 8.48, 1.08, 4.35, 0.36,
        text="Điểm nhấn thiết kế mạch", font_name="Segoe UI", size_pt=16, bold=True, color=C_CRIMSON
    )
    bullets = [
        ("ESP32 NodeMCU-32S (38-pin)", "Lõi kép 240MHz, Wi-Fi 2.4GHz, Flash NVS."),
        ("Cảm biến", "DHT11 (GPIO 4) & Ẩm đất Analog ADC1 (GPIO 34, không xung đột Wi-Fi, lọc trung bình 8 mẫu)."),
        ("2 màn OLED 0.96\" (0x3C)", "Chạy song song 2 bus I2C phần cứng độc lập (Wire P21/22 & Wire1 P16/17)."),
        ("Relay 4CH & Tải 5V", "IN1 Bơm (P26), IN2 Quạt (P27), cụm 2 LED quang hợp (P25, trở 220Ω)."),
        ("Nguồn tách tải an toàn", "Nguồn tổ ong S-25-5 (5V–5A) chung GND + diode 1N4007, chống reset ESP32 khi đóng tải."),
    ]
    add_rich_bullets(slide, 8.48, 1.50, 4.35, 4.95, bullets, C_CRIMSON, size_pt=13.5, space_after_pt=9)


def build_slide_8(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[7])
    strip_placeholders(slide)
    add_comparison_header(slide, "SẢN PHẨM THỰC TẾ", "Mô hình phần cứng thực tế & Hiển thị 2 màn hình OLED", 8, pill_w=1.85)

    add_card_shell(
        slide, 0.50, 1.08, 5.95, 4.65, 0.44, C_RED,
        "Mô hình phần cứng thực tế (ESP32, Relay, Bơm/Quạt/LED)"
    )
    add_picture_fit(
        slide, os.path.join(REPORT_IMG_DIR, "fig_3_2_mo_hinh_phan_cung_thuc_te.png"),
        0.64, 1.60, 5.67, 4.02
    )

    add_card_shell(
        slide, 6.85, 1.08, 5.98, 4.65, 0.44, C_NAVY,
        "Hiển thị song song 2 màn hình OLED 0.96\" (I2C độc lập)"
    )
    add_picture_fit(
        slide, os.path.join(REPORT_IMG_DIR, "fig_3_3_hien_thi_hai_man_hinh_oled.png"),
        6.99, 1.60, 5.70, 4.02
    )

    add_takeaway_strip(
        slide, "Hiển thị tại chỗ:",
        "OLED #1 (Nhiệt độ, Ẩm KK, Ẩm đất + thanh tiến trình); OLED #2 (AUTO/MANUAL, trạng thái Bơm/Quạt/LED)."
    )


def build_slide_9(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[10])  # 2_Two Content
    strip_placeholders(slide)
    add_two_content_header(
        slide,
        "Firmware ESP32: AUTO Hysteresis & Wi-Fi linh hoạt",
        "Vòng lặp non-blocking millis() chu kỳ 2 giây — Vận hành an toàn ngay cả khi mất Internet",
        9
    )

    # Card 1
    add_card_shell(
        slide, 0.55, 1.56, 3.63, 4.15, 0.78, C_RED,
        "1. Wi-Fi NVS & Captive Portal", "Không cần nạp lại code"
    )
    add_rich_bullets(slide, 0.72, 2.48, 3.30, 3.10, [
        ("Lưu Flash NVS", "Ghi bền vững ssid/pass bằng Preferences.h."),
        ("Tự phát Captive Portal", "Chưa có hoặc mất Wi-Fi > 60s: quét 2.4GHz & phát SmartGarden_Setup (192.168.4.1)."),
        ("Tự khởi động lại", "Lưu mạng mới xong tự reboot & kết nối."),
    ], C_DARK_RED, size_pt=13.5, space_after_pt=10)

    # Arrow 1
    arr1 = add_rect(slide, 4.22, 3.35, 0.36, 0.44, MSO_SHAPE.ROUNDED_RECTANGLE, C_BADGE_BG, None, radius=0.25)
    p = arr1.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run_font(p.add_run(), "Segoe UI", 16, True, False, C_SLATE_BOX_TEXT)
    p.runs[0].text = "→"

    # Card 2
    add_card_shell(
        slide, 4.62, 1.56, 4.05, 4.15, 0.78, C_NAVY,
        "2. Điều khiển AUTO Hysteresis", "Chống đóng/ngắt Relay liên tục"
    )
    add_rich_bullets(slide, 4.78, 2.48, 3.73, 3.10, [
        ("Bơm nước (IN1)", "Bật khi ẩm đất < 35%, tắt khi ≥ 65% (vùng trễ 30%)."),
        ("Quạt tản nhiệt (IN2)", "Bật khi nhiệt > 32.0°C, tắt khi ≤ 29.0°C (vùng trễ 3°C)."),
        ("Edge Autonomy", "Tiếp tục bảo vệ cây cục bộ kể cả khi Offline."),
    ], C_NAVY, size_pt=13.5, space_after_pt=10)

    # Arrow 2
    arr2 = add_rect(slide, 8.71, 3.35, 0.36, 0.44, MSO_SHAPE.ROUNDED_RECTANGLE, C_BADGE_BG, None, radius=0.25)
    p = arr2.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run_font(p.add_run(), "Segoe UI", 16, True, False, C_SLATE_BOX_TEXT)
    p.runs[0].text = "→"

    # Card 3
    add_card_shell(
        slide, 9.11, 1.56, 3.67, 4.15, 0.78, C_TEAL,
        "3. An toàn & WebSocket SSL", "Watchdog bơm + Tự phục hồi"
    )
    b1 = add_rect(slide, 9.28, 2.52, 3.33, 1.38, MSO_SHAPE.ROUNDED_RECTANGLE, C_SLATE_BOX_BG, C_SLATE_BOX_BORDER, 1.2, 0.08)
    tf1 = b1.text_frame
    tf1.word_wrap = True
    tf1.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf1.margin_left = tf1.margin_right = Inches(0.12)
    p0 = tf1.paragraphs[0]
    p0.space_after = Pt(4)
    r0 = p0.add_run()
    r0.text = "Bảo vệ quá thời gian bơm"
    set_run_font(r0, "Segoe UI", 13.5, True, False, C_SLATE_BOX_TEXT)
    p1 = tf1.add_paragraph()
    r1 = p1.add_run()
    r1.text = "Giới hạn Firmware tối đa 15s/đợt (AUTO) và 30s/đợt (MANUAL)."
    set_run_font(r1, "Segoe UI", 12.5, False, False, C_SLATE_BOX_TEXT)

    b2 = add_rect(slide, 9.28, 4.08, 3.33, 1.42, MSO_SHAPE.ROUNDED_RECTANGLE, C_EMERALD_BG, C_EMERALD_BORDER, 1.2, 0.08)
    tf2 = b2.text_frame
    tf2.word_wrap = True
    tf2.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf2.margin_left = tf2.margin_right = Inches(0.12)
    p0 = tf2.paragraphs[0]
    p0.space_after = Pt(4)
    r0 = p0.add_run()
    r0.text = "Kết nối wss://iot.mlem.food"
    set_run_font(r0, "Segoe UI", 13.5, True, False, C_EMERALD_TEXT)
    p1 = tf2.add_paragraph()
    r1 = p1.add_run()
    r1.text = "Heartbeat 15s, tự reconnect 5s, nhận gói config đồng bộ ngay."
    set_run_font(r1, "Segoe UI", 12.5, False, False, C_EMERALD_TEXT)

    add_takeaway_strip(
        slide, "Điểm nổi bật:",
        "Cơ chế bảo vệ bơm 2 lớp (ESP32 + Server) và đổi Wi-Fi linh hoạt ngay tại hiện trường.",
        left=0.55, top=5.90, width=9.40, height=0.62
    )


def build_slide_10(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[10])
    strip_placeholders(slide)
    add_two_content_header(
        slide,
        "Backend FastAPI, Cloudflare Tunnel & Web Dashboard",
        "Đồng bộ WebSocket song công (Full-Duplex) và công bố an toàn tại https://iot.mlem.food",
        10
    )

    add_card_shell(
        slide, 0.55, 1.56, 5.35, 4.16, 0.78, C_NAVY,
        "Backend FastAPI (:8910) & Hạ tầng", "ConnectionHub · SQLite · Cloudflare Tunnel"
    )
    add_rich_bullets(slide, 0.72, 2.46, 5.02, 3.18, [
        ("WebSocket tập trung", "/ws/esp32 (xác thực DEVICE_TOKEN) và /ws/client broadcast realtime."),
        ("SQLite (smart_garden.db)", "Lưu device_state, sensor_logs (mỗi 10s), command_logs đa nguồn."),
        ("Cloudflare Tunnel", "Ánh xạ iot.mlem.food → localhost:8910, tự động TLS/WSS không mở port router."),
        ("Tiện ích đi kèm", "Hẹn giờ tắt bơm dự phòng (asyncio.Task), phân phối /download/apk."),
    ], C_NAVY, size_pt=13.5, space_after_pt=8)

    add_card_shell(
        slide, 6.15, 1.56, 6.63, 4.16, 0.44, C_RED,
        "Giao diện Web Dashboard thời gian thực (https://iot.mlem.food)"
    )
    add_picture_fit(
        slide, os.path.join(REPORT_IMG_DIR, "fig_4_3_giao_dien_web_dashboard.png"),
        6.27, 2.08, 6.39, 3.54
    )

    add_takeaway_strip(
        slide, "Đa nền tảng tức thì:",
        "Theo dõi cảm biến, biểu đồ Chart.js, đổi ngưỡng AUTO và tải file APK trực tiếp từ trình duyệt.",
        left=0.55, top=5.90, width=9.40, height=0.62
    )


def build_slide_11(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[7])
    strip_placeholders(slide)
    add_comparison_header(
        slide, "TRUYỀN THÔNG & AI",
        "Luồng Realtime & Tích hợp Gemini (Google Home Cloud-to-cloud)", 11, pill_w=2.05
    )
    add_rect(
        slide, 0.50, 1.06, 12.33, 5.52,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
        fill_color=C_WHITE, line_color=C_DIVIDER, line_pt=1.0, radius=0.03
    )
    add_picture_fit(
        slide, os.path.join(ASSET_DIR, "diag_02_luong_du_lieu_va_gemini.png"),
        0.68, 1.16, 11.97, 5.32
    )


def build_slide_12(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[7])
    strip_placeholders(slide)
    add_comparison_header(
        slide, "MOBILE & VOICE AI",
        "Ứng dụng Android Flutter & Điều khiển giọng nói Gemini", 12, pill_w=1.85
    )

    add_card_shell(
        slide, 0.50, 1.08, 5.20, 4.65, 0.44, C_NAVY,
        "App Android Flutter (Điều khiển & Gemini / Cài đặt)"
    )
    add_picture_fit(
        slide, os.path.join(REPORT_IMG_DIR, "fig_5_2_giao_dien_app_dieu_khien.png"),
        0.64, 1.60, 2.38, 4.02
    )
    add_picture_fit(
        slide, os.path.join(REPORT_IMG_DIR, "fig_5_3_giao_dien_app_gemini_va_cai_dat.png"),
        3.18, 1.60, 2.38, 4.02
    )

    add_card_shell(
        slide, 5.95, 1.08, 6.88, 4.65, 0.44, C_RED,
        "Google Home (5 thiết bị) & Giọng nói tiếng Việt Gemini"
    )
    add_picture_fit(
        slide, os.path.join(REPORT_IMG_DIR, "fig_5_4_demo_dieu_khien_giong_noi_gemini.png"),
        6.09, 1.60, 6.60, 4.02
    )

    add_takeaway_strip(
        slide, "Điều khiển rảnh tay:",
        "Nói \"Bật/Tắt đèn vườn\", \"Bật máy bơm\", \"Tắt quạt và tắt máy bơm\" → Gemini thực thi & đồng bộ tức thì."
    )


def build_slide_13(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[7])
    strip_placeholders(slide)
    add_comparison_header(
        slide, "KIỂM THỬ & ĐÁNH GIÁ",
        "Kết quả thực nghiệm & Đánh giá hiệu năng", 13, pill_w=2.05
    )

    add_rect(
        slide, 0.50, 1.08, 7.25, 4.68,
        shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
        fill_color=C_WHITE, line_color=C_DIVIDER, line_pt=1.0, radius=0.03
    )
    add_picture_fit(
        slide, os.path.join(REPORT_IMG_DIR, "fig_6_1_bieu_do_thuc_nghiem_hysteresis.png"),
        0.62, 1.18, 7.01, 4.48
    )

    kpis = [
        (C_TEAL, "10 / 10 Kịch bản kiểm thử Đạt",
         "Cảm biến, 2 OLED, Captive Portal, AUTO, Web/App, Gemini, Failover."),
        (C_RED, "Độ trễ điều khiển ~200–500 ms",
         "Đồng bộ lệnh Web / App / Gemini → Relay ESP32 qua WebSocket SSL."),
        (C_NAVY, "Chu kỳ 2s · Lưu lịch sử 10s",
         "Lấy mẫu cảm biến không chặn (millis()), tối ưu dung lượng SQLite."),
        (C_BLUE, "Ổn định nguồn & Tự nối lại 3–5s",
         "Không brownout khi đóng bơm/quạt; duy trì AUTO khi mất Internet."),
    ]
    for idx, (col, title, desc) in enumerate(kpis):
        ky = 1.08 + idx * 1.20
        add_rect(
            slide, 7.95, ky, 4.88, 1.06,
            shape_type=MSO_SHAPE.ROUNDED_RECTANGLE,
            fill_color=C_CARD_BG, line_color=C_BORDER, line_pt=1.1, radius=0.08
        )
        add_rect(slide, 7.95, ky + 0.14, 0.08, 0.78, fill_color=col)
        add_textbox(slide, 8.15, ky + 0.10, 4.55, 0.34, title, "Segoe UI", 14.5, True, False, col)
        add_textbox(slide, 8.15, ky + 0.46, 4.55, 0.52, desc, "Segoe UI", 12.0, False, False, C_BODY)

    add_takeaway_strip(
        slide, "Hướng mở rộng:",
        "Bổ sung cooldown giữa các đợt bơm, cảm biến mực nước, ẩm đất điện dung, ánh sáng BH1750 & nguồn mặt trời."
    )


def main():
    prs = Presentation(TEMPLATE_PATH)
    # Capture rIds of kept slides (0-based: 0, 1, 2, 3, 32, 33)
    sldIdLst = prs.slides._sldIdLst
    all_sldIds = list(sldIdLst)
    keep_indices = {0, 1, 2, 3, 32, 33}

    # Edit kept slides before deleting/reordering
    edit_kept_slide_2(prs.slides[1])
    edit_kept_slide_3(prs.slides[2])
    edit_kept_slide_4(prs.slides[3])
    edit_kept_slide_demo(prs.slides[32])
    edit_kept_slide_thanks(prs.slides[33])

    kept_front = [all_sldIds[i] for i in (0, 1, 2, 3)]
    kept_back = [all_sldIds[i] for i in (32, 33)]

    # Delete unwanted template slides (4..31)
    for idx in range(31, 3, -1):
        sldId = all_sldIds[idx]
        rId = sldId.rId
        sldIdLst.remove(sldId)
        prs.part.drop_rel(rId)

    # Append 9 new content slides (Slides 5..13)
    build_slide_5(prs)
    build_slide_6(prs)
    build_slide_7(prs)
    build_slide_8(prs)
    build_slide_9(prs)
    build_slide_10(prs)
    build_slide_11(prs)
    build_slide_12(prs)
    build_slide_13(prs)

    # Reorder: kept_front (1..4) + newly appended (5..13) + kept_back (14..15)
    current_ids = list(sldIdLst)
    new_ids = [s for s in current_ids if s not in kept_front and s not in kept_back]
    desired_order = kept_front + new_ids + kept_back
    for s in list(sldIdLst):
        sldIdLst.remove(s)
    for s in desired_order:
        sldIdLst.append(s)

    prs.save(OUT_PATH)
    print(f"Saved {OUT_PATH} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
