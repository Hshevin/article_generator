"""Footnote management using Word OOXML footnotes."""

from __future__ import annotations

from docx.document import Document
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.oxml import serialize_part_xml
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.text.paragraph import Paragraph

from src.constants import CIRCLED_NUMBERS


def _create_separator_footnotes_element():
    footnotes = OxmlElement("w:footnotes")
    for fn_type, fn_id in (("separator", "-1"), ("continuationSeparator", "0")):
        footnote = OxmlElement("w:footnote")
        footnote.set(qn("w:type"), fn_type)
        footnote.set(qn("w:id"), fn_id)
        footnote.append(OxmlElement("w:p"))
        footnotes.append(footnote)
    return footnotes


def _get_or_create_footnotes_part(document: Document) -> Part:
    part = document.part
    reltype = RT.FOOTNOTES
    existing = part.rels.get(reltype)
    if existing is not None:
        return part.related_parts[existing.rId]

    footnotes_element = _create_separator_footnotes_element()
    blob = serialize_part_xml(footnotes_element)
    partname = PackURI("/word/footnotes.xml")
    content_type = (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"
    )
    footnotes_part = Part(partname, content_type, blob, part.package)
    part.relate_to(footnotes_part, reltype)
    return footnotes_part


def _footnotes_root(part: Part):
    return parse_xml(part.blob)


def _save_footnotes_root(part: Part, root) -> None:
    part._blob = serialize_part_xml(root)


def _set_footnote_run_font(run_element) -> None:
    r_pr = OxmlElement("w:rPr")
    r_fonts = OxmlElement("w:rFonts")
    r_fonts.set(qn("w:eastAsia"), "仿宋")
    r_fonts.set(qn("w:ascii"), "仿宋")
    r_fonts.set(qn("w:hAnsi"), "仿宋")
    r_pr.append(r_fonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "21")
    r_pr.append(sz)
    run_element.insert(0, r_pr)


class FootnoteManager:
    """Create and track footnotes for the document."""

    def __init__(self, document: Document) -> None:
        self.document = document
        self._footnotes_part = _get_or_create_footnotes_part(document)
        self._next_id = 1
        self._page_footnote_count = 0

    def mark_new_page(self) -> None:
        self._page_footnote_count = 0

    def _circled_marker(self) -> str:
        if self._page_footnote_count < len(CIRCLED_NUMBERS):
            return CIRCLED_NUMBERS[self._page_footnote_count]
        return f"({self._page_footnote_count + 1})"

    def add_footnote(self, paragraph: Paragraph, text: str) -> int:
        footnote_id = self._next_id
        self._next_id += 1
        marker = self._circled_marker()
        self._page_footnote_count += 1

        ref_run = paragraph.add_run()
        footnote_ref = OxmlElement("w:footnoteReference")
        footnote_ref.set(qn("w:id"), str(footnote_id))
        ref_run._r.append(footnote_ref)

        footnote = OxmlElement("w:footnote")
        footnote.set(qn("w:id"), str(footnote_id))
        fn_para = OxmlElement("w:p")
        fn_run = OxmlElement("w:r")
        fn_text = OxmlElement("w:t")
        fn_text.text = f"{marker}{text}"
        fn_run.append(fn_text)
        _set_footnote_run_font(fn_run)
        fn_para.append(fn_run)
        footnote.append(fn_para)

        root = _footnotes_root(self._footnotes_part)
        root.append(footnote)
        _save_footnotes_root(self._footnotes_part, root)

        return footnote_id

    def add_footnote_reference_marker(
        self, paragraph: Paragraph, footnote_text: str
    ) -> None:
        self.add_footnote(paragraph, footnote_text)
