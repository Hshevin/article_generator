"""Character and paragraph style helpers."""

from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph
from docx.text.run import Run

from src.constants import (
    FONT_FANGSONG,
    FONT_HEITI,
    FONT_SONG,
    SIZE_SIHAO,
    SIZE_WU,
    SIZE_XIAOSI,
)
from src.page_setup import set_single_line_spacing


def _set_east_asia_font(run: Run, font_name: str) -> None:
    run.font.name = font_name
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.get_or_add_rFonts()
    r_fonts.set(qn("w:eastAsia"), font_name)


def apply_font(run: Run, font_name: str, size: Pt, bold: bool = False) -> None:
    _set_east_asia_font(run, font_name)
    run.font.size = size
    run.font.bold = bold


def style_title_run(run: Run) -> None:
    apply_font(run, FONT_HEITI, SIZE_SIHAO, bold=True)


def style_heading1_run(run: Run) -> None:
    apply_font(run, FONT_SONG, SIZE_SIHAO, bold=False)


def style_heading2_run(run: Run) -> None:
    apply_font(run, FONT_SONG, SIZE_XIAOSI, bold=False)


def style_heading3_run(run: Run) -> None:
    apply_font(run, FONT_SONG, SIZE_XIAOSI, bold=False)


def style_body_run(run: Run) -> None:
    apply_font(run, FONT_SONG, SIZE_XIAOSI, bold=False)


def style_footnote_run(run: Run) -> None:
    apply_font(run, FONT_FANGSONG, SIZE_WU, bold=False)


def style_body_paragraph(paragraph: Paragraph) -> None:
    set_single_line_spacing(paragraph)


def add_styled_run(paragraph: Paragraph, text: str, style_fn) -> Run:
    run = paragraph.add_run(text)
    style_fn(run)
    return run
