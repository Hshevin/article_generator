"""Body paragraph rendering with optional footnote citations."""

from docx.document import Document
from docx.text.paragraph import Paragraph

from src.footnotes import FootnoteManager
from src.page_setup import set_single_line_spacing
from src.styles import add_styled_run, style_body_run


def add_body_paragraph(
    document: Document,
    text: str,
    footnote_manager: FootnoteManager | None = None,
    footnote_texts: list[str] | None = None,
) -> Paragraph:
    p = document.add_paragraph()
    set_single_line_spacing(p)
    add_styled_run(p, text, style_body_run)

    if footnote_manager and footnote_texts:
        for fn_text in footnote_texts:
            footnote_manager.add_footnote_reference_marker(p, fn_text)

    return p
