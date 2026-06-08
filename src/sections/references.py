"""References section at document end."""

from docx.document import Document

from src.page_setup import set_single_line_spacing
from src.styles import add_styled_run, style_body_run


def _format_reference(index: int, ref: dict) -> str:
    ref_type = ref.get("type", "M")
    author = ref.get("author", "")
    title = ref.get("title", "")

    if ref_type == "M":
        version = ref.get("version", "")
        place = ref.get("place", "")
        publisher = ref.get("publisher", "")
        year = ref.get("year", "")
        pages = ref.get("pages", "")
        ver = f".{version}" if version else ""
        page_part = f"：{pages}" if pages else ""
        return (
            f"[{index}] {author}.{title}[M]{ver}.{place}：{publisher}，{year}{page_part}。"
        )
    if ref_type == "J":
        journal = ref.get("journal", "")
        year = ref.get("year", "")
        issue = ref.get("issue", "")
        pages = ref.get("pages", "")
        return (
            f"[{index}] {author}.{title}[J].{journal}，{year}，{issue}：{pages}。"
        )
    if ref_type == "N":
        newspaper = ref.get("newspaper", "")
        date = ref.get("date", "")
        edition = ref.get("edition", "")
        edition_part = f"（{edition}）" if edition else ""
        return f"[{index}] {author}.{title}[N].{newspaper}，{date}{edition_part}。"
    if ref_type == "EB/OL":
        source = ref.get("source", "")
        access_date = ref.get("access_date", "")
        return f"[{index}] {author}.{title}[EB/OL].{source}，{access_date}。"
    return f"[{index}] {author}.{title}。"


def add_references(document: Document, references: list[dict]) -> None:
    document.add_paragraph()
    p_label = document.add_paragraph()
    set_single_line_spacing(p_label)
    add_styled_run(p_label, "参考文献：", style_body_run)

    for i, ref in enumerate(references, start=1):
        p = document.add_paragraph()
        set_single_line_spacing(p)
        add_styled_run(p, _format_reference(i, ref), style_body_run)
