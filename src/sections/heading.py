"""Heading sections at three levels."""

from docx.document import Document

from src.page_setup import set_single_line_spacing
from src.styles import add_styled_run, style_heading1_run, style_heading2_run, style_heading3_run

_CHINESE_NUMS = "一二三四五六七八九十"


class HeadingCounter:
    def __init__(self) -> None:
        self.h1 = 0
        self.h2 = 0
        self.h3 = 0

    def next_h1(self) -> str:
        self.h1 += 1
        self.h2 = 0
        self.h3 = 0
        idx = self.h1 - 1
        if idx < len(_CHINESE_NUMS):
            return f"{_CHINESE_NUMS[idx]}、"
        return f"{self.h1}、"

    def next_h2(self) -> str:
        self.h2 += 1
        self.h3 = 0
        return f"（{_CHINESE_NUMS[self.h2 - 1] if self.h2 <= len(_CHINESE_NUMS) else self.h2}）"

    def next_h3(self) -> str:
        self.h3 += 1
        return f"{self.h3}."


def add_heading1(document: Document, counter: HeadingCounter, text: str) -> None:
    p = document.add_paragraph()
    set_single_line_spacing(p)
    prefix = counter.next_h1()
    add_styled_run(p, f"{prefix}{text}", style_heading1_run)


def add_heading2(document: Document, counter: HeadingCounter, text: str) -> None:
    p = document.add_paragraph()
    set_single_line_spacing(p)
    prefix = counter.next_h2()
    add_styled_run(p, f"{prefix}{text}", style_heading2_run)


def add_heading3(document: Document, counter: HeadingCounter, text: str) -> None:
    p = document.add_paragraph()
    set_single_line_spacing(p)
    prefix = counter.next_h3()
    add_styled_run(p, f"{prefix}{text}", style_heading3_run)
