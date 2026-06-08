"""Title block: main title, subtitle, author line."""

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.document import Document

from src.page_setup import set_single_line_spacing
from src.styles import add_styled_run, style_body_run, style_title_run


def add_title_block(
    document: Document,
    title: str,
    subtitle: str | None,
    author_name: str,
    student_id: str,
) -> None:
    """Add paper title section."""
    p_title = document.add_paragraph()
    set_single_line_spacing(p_title)
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_text = title
    if subtitle:
        title_text = f"{title}——{subtitle}"
    add_styled_run(p_title, title_text, style_title_run)

    # Author line
    p_author = document.add_paragraph()
    set_single_line_spacing(p_author)
    p_author.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if author_name and student_id:
        author_line = f"{author_name}（{student_id}）"
    else:
        author_line = "姓名（学号）"
    add_styled_run(p_author, author_line, style_body_run)

    document.add_paragraph()
