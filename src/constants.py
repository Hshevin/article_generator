"""Typography and layout constants for the course paper format."""

from docx.shared import Cm, Pt

# Chinese font names (East Asia)
FONT_HEITI = "黑体"
FONT_SONG = "宋体"
FONT_FANGSONG = "仿宋"

# Font sizes
SIZE_SIHAO = Pt(14)      # 四号
SIZE_XIAOSI = Pt(12)     # 小四
SIZE_WU = Pt(10.5)       # 五号

# Page margins approximating 36 chars x 35 lines at 小四 single spacing
MARGIN_TOP = Cm(2.5)
MARGIN_BOTTOM = Cm(2.5)
MARGIN_LEFT = Cm(2.8)
MARGIN_RIGHT = Cm(2.8)

# Circled number markers for footnotes (per-page style simulation in text)
CIRCLED_NUMBERS = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"
