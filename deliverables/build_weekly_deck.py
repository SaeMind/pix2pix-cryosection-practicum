#!/usr/bin/env python3
"""Build the Nov 13 practicum weekly deck (images plus report progress) as a .pptx.

Usage:
    python build_weekly_deck.py --images ./presentation_images --out ./Practicum_Weekly_Update_Nov13.pptx

Expected image files in --images (PNG or JPG, any size; aspect ratio is kept):
    panel_fold5.png, panel_fold3.png, panel_fold1.png, panel_fold2.png, panel_fold4.png,
    val_curves_5folds.png, average_row.png
A missing file is replaced by a labeled placeholder frame and a warning is printed.
"""
import argparse
import os
import sys
import tempfile

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

NAVY = "0F1B2D"
PAPER = "F4F1EA"
INK = "14213A"
MUTE = "5B6B7F"
TEAL = "1F7A8C"
TEAL_LT = "8ADBD4"
ORANGE = "C2551A"
CARD = "E9E4D6"
FONT = "Inter"
FOOT = "NextBrain 2D Pix2Pix | Nov 13, 2026 meeting"

MISSING = []


def rgb(h):
    return RGBColor.from_string(h)


def set_bg(slide, hex_color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(hex_color)


def add_text(slide, x, y, w, h, paragraphs, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT):
    """paragraphs: list of dicts {text, size, bold, color, space_after}"""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, p in enumerate(paragraphs):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        run = para.add_run()
        run.text = p["text"]
        run.font.name = FONT
        run.font.size = Pt(p.get("size", 14))
        run.font.bold = p.get("bold", False)
        run.font.color.rgb = rgb(p.get("color", INK))
        para.space_after = Pt(p.get("space_after", 0))
    return box


def add_rect(slide, x, y, w, h, fill_hex, rounded=False):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill_hex)
    shape.line.fill.background()
    if rounded:
        shape.adjustments[0] = 0.06
    shape.shadow.inherit = False
    return shape


def footer(slide, n, dark=False):
    color = TEAL_LT if dark else MUTE
    add_text(slide, 0.7, 7.0, 9, 0.3, [{"text": FOOT, "size": 10, "color": color}])
    add_text(slide, 12.0, 7.0, 0.63, 0.3, [{"text": "%02d" % n, "size": 10, "color": color}],
             align=PP_ALIGN.RIGHT)


def placeholder_image(name, size=(2400, 1000)):
    img = Image.new("RGB", size, (20, 28, 44))
    d = ImageDraw.Draw(img)
    for gx in range(0, size[0], 200):
        d.line([(gx, 0), (gx, size[1])], fill=(40, 52, 74), width=2)
    for gy in range(0, size[1], 200):
        d.line([(0, gy), (size[0], gy)], fill=(40, 52, 74), width=2)
    d.rectangle([4, 4, size[0] - 5, size[1] - 5], outline=(194, 85, 26), width=8)
    d.text((80, size[1] // 2 - 40), "PLACEHOLDER: " + name, fill=(244, 241, 234))
    path = os.path.join(tempfile.gettempdir(), "ph_" + name)
    img.save(path)
    return path


def resolve_image(folder, name):
    for candidate in (name, os.path.splitext(name)[0] + ".jpg", os.path.splitext(name)[0] + ".jpeg"):
        p = os.path.join(folder, candidate)
        if os.path.isfile(p):
            return p
    MISSING.append(name)
    return placeholder_image(name if name.endswith(".png") else name + ".png")


def add_picture_fit(slide, path, x, y, w, h, alt):
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px, py = x + (w - pw) / 2.0, y + (h - ph) / 2.0
    pic = slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(pw), Inches(ph))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def cover(prs):
    s = blank(prs)
    set_bg(s, NAVY)
    add_text(s, 0.9, 2.2, 11.5, 0.4, [{"text": "PRACTICUM WEEKLY MEETING | FRI NOV 13, 2026",
                                        "size": 13, "bold": True, "color": TEAL_LT}])
    add_text(s, 0.9, 2.8, 11.2, 1.7, [{"text": "NextBrain 2D Pix2Pix: prediction panels and report progress",
                                        "size": 40, "bold": True, "color": PAPER}])
    add_text(s, 0.9, 4.7, 10.5, 0.9, [{
        "text": "Contrast-windowed panels for all five folds, validation curves, the five-fold average row, "
                "and where both reports stand",
        "size": 18, "color": "B7C2D3"}])
    s.notes_slide.notes_text_frame.text = (
        "Opening: this week's visuals are the contrast-windowed panels the mentors asked for on Nov 6, plus the status "
        "of both report drafts. Retrospective evaluation; descriptive only; no clinical-validation claim.")
    return s


def panel_slide(prs, n, folder, fname, title, subtitle, notes):
    s = blank(prs)
    set_bg(s, NAVY)
    add_text(s, 0.7, 0.45, 11.9, 0.6, [{"text": title, "size": 26, "bold": True, "color": PAPER}])
    add_text(s, 0.7, 1.05, 11.9, 0.4, [{"text": subtitle, "size": 14, "color": TEAL_LT}])
    path = resolve_image(folder, fname)
    add_picture_fit(s, path, 0.7, 1.6, 11.93, 4.35,
                    "Prediction panels: columns MRI, Pix2Pix, lookup, target, error; rows at 25, 50 and 75 percent of the test set")
    add_text(s, 0.7, 6.1, 11.9, 0.8, [{
        "text": "Columns: MRI, Pix2Pix, Lookup, Target, Error. Rows: slices at 25%, 50% and 75% of the test set "
                "(fixed positions, not chosen by score). Display window only; metrics are computed on unwindowed "
                "images. Lookup = non-ML gray-level pixel-value matching from the training set.",
        "size": 11, "color": "B7C2D3"}])
    footer(s, n, dark=True)
    s.notes_slide.notes_text_frame.text = notes
    return s


def figure_slide(prs, n, folder, fname, title, caption, alt, notes):
    s = blank(prs)
    set_bg(s, PAPER)
    add_text(s, 0.7, 0.45, 11.9, 0.6, [{"text": title, "size": 26, "bold": True, "color": INK}])
    path = resolve_image(folder, fname)
    add_picture_fit(s, path, 0.7, 1.3, 11.93, 4.7, alt)
    add_text(s, 0.7, 6.15, 11.9, 0.7, [{"text": caption, "size": 11, "color": MUTE}])
    footer(s, n, dark=False)
    s.notes_slide.notes_text_frame.text = notes
    return s


def progress_card(s, x, y, w, label, big, sub, drafted, total):
    add_rect(s, x, y, w, 2.25, CARD, rounded=True)
    add_text(s, x + 0.3, y + 0.2, w - 0.6, 0.3, [{"text": label, "size": 12, "bold": True, "color": TEAL}])
    add_text(s, x + 0.3, y + 0.55, w - 0.6, 0.8, [{"text": big, "size": 38, "bold": True, "color": ORANGE}])
    add_text(s, x + 0.3, y + 1.3, w - 0.6, 0.4, [{"text": sub, "size": 12, "color": INK}])
    bar_w = w - 0.6
    add_rect(s, x + 0.3, y + 1.85, bar_w, 0.16, "CFC8B6")
    if total:
        add_rect(s, x + 0.3, y + 1.85, bar_w * drafted / float(total), 0.16, TEAL)


def report_progress(prs, n):
    s = blank(prs)
    set_bg(s, PAPER)
    add_text(s, 0.7, 0.45, 11.9, 0.6, [{"text": "Report progress: both drafts exist, every section is outlined",
                                         "size": 26, "bold": True, "color": INK}])
    w, gap, x0, y0 = 3.75, 0.34, 0.7, 1.45
    progress_card(s, x0, y0, w, "MANUSCRIPT", "9 of 13", "sections drafted; 4 outlined", 9, 13)
    progress_card(s, x0 + w + gap, y0, w, "PRACTICUM REPORT", "9 of 12", "sections drafted; 3 outlined", 9, 12)
    progress_card(s, x0 + 2 * (w + gap), y0, w, "NOV 6 ACTION ITEMS", "4 of 4", "done: average row, windowing, legend, drafts", 4, 4)
    add_text(s, 0.7, 3.95, 5.8, 0.3, [{"text": "Drafted", "size": 14, "bold": True, "color": TEAL}])
    add_text(s, 0.7, 4.3, 5.7, 2.4, [
        {"text": "Manuscript: abstract, data, methods, evaluation protocol, results (first tables), limitations, "
                 "reproducibility, deviations log, mentor action items", "size": 12, "color": INK, "space_after": 8},
        {"text": "Practicum report: summary, objectives, work completed, methods summary, results summary, "
                 "integrity, challenges, data and code, mentor action items", "size": 12, "color": INK}])
    add_text(s, 6.9, 3.95, 5.7, 0.3, [{"text": "Still to draft", "size": 14, "bold": True, "color": ORANGE}])
    add_text(s, 6.9, 4.3, 5.7, 2.4, [
        {"text": "Manuscript: introduction beyond the opening paragraph; related work (4 of 25 or more references "
                 "verified so far); discussion; future work", "size": 12, "color": INK, "space_after": 8},
        {"text": "Practicum report: remaining work, learning outcomes, acknowledgments", "size": 12, "color": INK}])
    footer(s, n, dark=False)
    s.notes_slide.notes_text_frame.text = (
        "Both reports exist as editable drafts with every section outlined. Counts are sections with text written, "
        "not word counts. The reference list is the largest remaining gap. The Nov 6 action items are complete.")
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", default="./presentation_images")
    ap.add_argument("--out", default="./Practicum_Weekly_Update_Nov13.pptx")
    a = ap.parse_args()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    cover(prs)
    base = ("Panels for the held-out donor of each fold; ")
    panel_slide(prs, 2, a.images, "panel_fold5.png", "Prediction panels: fold 5 (EX9-19)",
                "The confirmatory fold: the held-out donor for the pre-registered result",
                "Fold 5 is the only pre-registered result. Rows are fixed-position slices (25%, 50%, 75%), not chosen by "
                "score. The window is display only: 1st to 99th percentile of the target inside the tissue mask, shared "
                "across the Pix2Pix, Lookup and Target columns of each row; the MRI column is windowed separately.")
    panel_slide(prs, 3, a.images, "panel_fold3.png", "Prediction panels: fold 3 (P58-16)",
                "The one fold where the lookup has the lower L1",
                "Fold 3 is the only fold where Pix2Pix has a higher L1 than the lookup. Same slice rule and display "
                "window as fold 5.")
    panel_slide(prs, 4, a.images, "panel_fold1.png", "Prediction panels: fold 1 (P57-16)",
                "No difference detected from the lookup in L1",
                "Same slice rule and display window as fold 5.")
    panel_slide(prs, 5, a.images, "panel_fold2.png", "Prediction panels: fold 2 (P41-16)",
                "Pix2Pix has the lower L1 in this fold",
                "Same slice rule and display window as fold 5.")
    panel_slide(prs, 6, a.images, "panel_fold4.png", "Prediction panels: fold 4 (P85-18)",
                "Pix2Pix has the lower L1 in this fold",
                "Same slice rule and display window as fold 5. The fold 4 test set contains 38 flagged records in "
                "block P85-18/28; the table basis is stated on the average-row slide.")
    figure_slide(prs, 7, a.images, "val_curves_5folds.png", "Validation L1 reaches its minimum before epoch 60 in every fold",
                 "Validation L1 by epoch for each fold; star = best-validation epoch (53, 3, 3, 4 and 17 for folds 1 to 5). "
                 "Fold 5 resumed at epoch 26. Validation slices come from the training donors, not the test donor.",
                 "Validation L1 curves for the five folds with best-validation epochs marked",
                 "Best epochs are 53, 3, 3, 4 and 17. No fold sets a new best in its last 20 epochs. Validation only; "
                 "test images are not used here.")
    figure_slide(prs, 8, a.images, "average_row.png", "Five-fold average row",
                 "Unweighted mean over the 5 donors (L1 / SSIM / PSNR). Fold 4 excludes its 38 flagged test records and fold 5 "
                 "uses the whole test set, as each fold's governing protocol document states. Descriptive; only fold 5 is "
                 "confirmatory.",
                 "Table of Pix2Pix, lookup and mean-image L1, SSIM and PSNR per fold and the five-donor mean",
                 "Mentor action item 1 from Nov 6. Last week's pooled paired difference (-0.0126) used the whole test set for "
                 "every fold; on the protocol-governed basis the donor-mean paired difference is -0.0118, 95% CI "
                 "[-0.0347, +0.0055]. Both bases are disclosed in BASIS_NOTE.md; the interval includes zero on all bases.")
    report_progress(prs, 9)

    prs.save(a.out)
    print("Saved", a.out)
    if MISSING:
        print("WARNING: placeholder frames used for missing images:", ", ".join(MISSING), file=sys.stderr)


if __name__ == "__main__":
    main()
