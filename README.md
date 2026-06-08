# 期末论文 Word 生成器

模板驱动的 Python 工具：在 YAML 中编写论文内容，一键生成符合课程格式要求的 Word（`.docx`）文档。

本工具将**内容与排版分离**——正文、摘要、脚注、参考文献写在 YAML 里；字体、标题层级、页边距、脚注样式由 Python 模板代码统一控制。后续写其他课程论文时，只需复制 `src/` 与 `generate.py`，新建 YAML 内容文件即可复用。

---

## 快速开始

### 1. 安装依赖

```bash
# 使用项目虚拟环境
.venv/bin/python -m pip install -r requirements.txt

# 若官方 PyPI 网络不稳定，可使用清华镜像
.venv/bin/python -m pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

### 2. 填写配置

编辑 [`config.yaml`](config.yaml)：

```yaml
author_name: "张三"
student_id: "2021000000"
output_dir: "output"
output_filename: "{student_id}-{author_name}.docx"
```

### 3. 编辑论文内容

编辑 [`content/paper.yaml`](content/paper.yaml)（字段说明见下文）。

### 4. 生成 Word

```bash
# 生成 docx
.venv/bin/python generate.py

# 仅统计字数，不生成文件
.venv/bin/python generate.py --count

# 指定自定义路径
.venv/bin/python generate.py --content content/my_paper.yaml --output output/test.docx
```

### 5. 提交

在 Word 中检查排版 → **另存为 PDF** → 按「学号-姓名」命名 → 发送至助教邮箱。

---

## 项目结构

```text
Mao/
├── config.yaml              # 作者信息与输出设置（与内容无关）
├── content/
│   └── paper.yaml           # 论文内容（题目、正文、脚注、参考文献）
├── generate.py              # CLI 入口
├── requirements.txt         # Python 依赖
├── output/                  # 生成的 docx（gitignore）
└── src/
    ├── constants.py         # 字体、字号、页边距常量
    ├── page_setup.py        # A4 页面设置
    ├── styles.py            # 字符/段落样式工厂
    ├── footnotes.py         # 页下注（OOXML 脚注）
    ├── builder.py           # 读取 YAML，调度各模块组装文档
    └── sections/
        ├── title_block.py   # 题目、副标题、姓名（学号）
        ├── abstract_block.py# 摘要、关键词
        ├── heading.py       # 一 / （一） / 1. 三级标题
        ├── body.py          # 正文段落
        └── references.py    # 文末参考文献
```

### 生成流程

```mermaid
flowchart TD
    configYaml[config.yaml] --> generatePy[generate.py]
    paperYaml[content/paper.yaml] --> generatePy
    generatePy --> builder[src/builder.py]
    builder --> titleBlock[title_block]
    builder --> abstractBlock[abstract_block]
    builder --> headings[heading]
    builder --> bodyParas[body]
    builder --> footnoteMgr[footnotes]
    builder --> refsBlock[references]
    titleBlock --> docxOut[output/*.docx]
    abstractBlock --> docxOut
    headings --> docxOut
    bodyParas --> docxOut
    footnoteMgr --> docxOut
    refsBlock --> docxOut
```

---

## 配置文件：`config.yaml`

与论文**内容无关**，仅控制作者信息与输出路径。

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `author_name` | 字符串 | 否 | 作者姓名。为空时，Word 中显示占位符「姓名（学号）」 |
| `student_id` | 字符串 | 否 | 学号。为空时同上 |
| `output_dir` | 字符串 | 否 | 输出目录，默认 `output` |
| `output_filename` | 字符串 | 否 | 输出文件名，支持占位符 `{student_id}`、`{author_name}`。默认 `{student_id}-{author_name}.docx` |

**示例：**

```yaml
author_name: "李四"
student_id: "2022001234"
output_dir: "output"
output_filename: "{student_id}-{author_name}.docx"
# 生成结果：output/2022001234-李四.docx
```

---

## 内容文件：`content/paper.yaml`

论文的**唯一内容源**。所有正文、引用均在此文件中维护。

### 顶层字段总览

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `title` | 字符串 | 是 | 论文主标题（建议 ≤20 字） |
| `subtitle` | 字符串 | 否 | 副标题。非空时渲染为「主标题——副标题」 |
| `abstract` | 字符串 | 是 | 中文摘要，**不超过 300 字**（生成前自动校验） |
| `keywords` | 字符串列表 | 是 | 中文关键词，**3—5 个**（生成前自动校验） |
| `sections` | 对象列表 | 是 | 论文章节序列（标题 + 正文，按顺序排列） |
| `footnotes` | 对象列表 | 否 | 页下注内容库（供正文 `cites` 引用） |
| `references` | 对象列表 | 否 | 文末参考文献（按出现顺序排列） |

---

### `title` / `subtitle`

```yaml
title: 新时代青年价值观形成的社会结构性因素分析
subtitle: ""   # 留空则不显示副标题
```

| 渲染效果 | 格式 |
|----------|------|
| 主标题 | 黑体四号，居中 |
| 副标题 | 与主标题同一行，以「——」连接 |
| 下一行 | `姓名（学号）`，居中，宋体小四 |

---

### `abstract`

```yaml
abstract: >
  新时代以来，青年价值观呈现主体性增强、多元并存与网络影响加深等新特征。
  本文基于马克思主义青年观……
```

- 纯文本字符串，写在一行或使用 YAML 多行块（`>` 或 `|`）均可
- 字数统计为 Python `len()` 字符数（含标点），课程要求 ≤300 字
- Word 中输出「摘要：」标签 + 摘要正文

---

### `keywords`

```yaml
keywords:
  - 青年价值观
  - 社会结构
  - 新时代
  - 价值观培育
  - 网络媒介
```

- 必须是 YAML 列表（`-` 开头）
- 数量必须在 3—5 个之间，否则生成时报错
- Word 中用中文分号「；」连接显示

---

### `sections`

论文的**主体结构**，按数组顺序依次渲染。每个元素是一个带 `type` 字段的对象。

#### 支持的 `type` 值

| type | 说明 | Word 格式 | 必填字段 | 可选字段 |
|------|------|-----------|----------|----------|
| `heading1` | 一级标题 | 宋体四号，前缀「一、」「二、」… | `text` | — |
| `heading2` | 二级标题 | 宋体小四，前缀「（一）」「（二）」… | `text` | — |
| `heading3` | 三级标题 | 宋体小四，前缀「1.」「2.」… | `text` | — |
| `paragraph` | 正文段落 | 宋体小四，单倍行距 | `text` | `cites` |
| `page_break` | 分页符 | 强制换页 | — | — |

> **编号规则：** 标题编号由 Python 自动生成，`text` 中**不要**手动写「一、」「（一）」等前缀，只写标题文字本身。

#### 示例：完整章节结构

```yaml
sections:
  - type: heading1
    text: 引言

  - type: paragraph
    text: 这里是引言第一段正文……
    cites: [1]          # 引用第 1 条 footnotes

  - type: paragraph
    text: 这里是引言第二段，无脚注。

  - type: heading1
    text: 理论基础与分析框架

  - type: heading2
    text: 马克思主义青年观的基本意涵

  - type: paragraph
    text: 正文内容……
    cites: [2, 3]       # 同一段落可引用多条脚注

  - type: heading3
    text: 进一步分析

  - type: paragraph
    text: 三级标题下的正文……

  - type: page_break    # 可选：强制分页，并重置页内脚注计数器
```

#### `paragraph.text` 写作注意

- 使用中文引号「」而非英文引号 `"`，避免 YAML 解析错误
- 若正文含英文双引号 `"`，请用单引号包裹整个 YAML 字符串，或使用 `|` 块标量：

```yaml
- type: paragraph
  text: |
    青年价值观并非孤立个体「自由选择」的结果，
    而是在特定社会结构中被形塑的。
```

#### `paragraph.cites`

- 整数列表，表示引用 `footnotes` 数组中的条目（**从 1 开始计数**，不是 0）
- `cites: [1]` → 引用 `footnotes` 第 1 条
- `cites: [2, 3]` → 同一段落末尾依次插入两条页下注
- 可省略；省略时表示该段无脚注

**`cites` 与 `footnotes` 的对应关系：**

```yaml
sections:
  - type: paragraph
    text: ……青年是国家的未来……
    cites: [1]           # ← 引用 footnotes[0]

footnotes:
  - text: 本书编写组.毛泽东思想和……  # ← 这是第 1 条（索引 cites: [1]）
  - text: 习近平.论党的青年工作……     # ← 这是第 2 条（索引 cites: [2]）
```

---

### `footnotes`

页下注内容库。正文通过 `cites` 引用，生成时自动插入 Word 原生脚注（页脚区域，仿宋五号）。

```yaml
footnotes:
  - text: 本书编写组.毛泽东思想和中国特色社会主义理论体系概论[M].北京：高等教育出版社，2023：45—48。
  - text: 习近平.论党的青年工作[M].北京：中央文献出版社，2022：1—5。
  - text: 习近平.在同各界优秀青年代表座谈时的讲话[N].人民日报，2013-05-05（01）。
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `text` | 字符串 | 是 | 脚注全文，按课程要求格式书写（含文献类型标识 [M]、[J] 等） |

**说明：**

- 脚注编号在 Word 正文中显示为上标数字（1、2、3…）
- 脚注正文以带圈序号（①②③…）为前缀，字体仿宋五号
- `footnotes` 列表顺序与 `cites` 编号对应，但**不必**与 `references` 顺序相同
- 页下注用于正文中的即时引用；`references` 用于文末完整书目

---

### `references`

文末「参考文献」列表，按**在正文中引用的顺序**排列（非按字母排序）。

```yaml
references:
  - type: M
    author: 本书编写组
    title: 毛泽东思想和中国特色社会主义理论体系概论
    place: 北京
    publisher: 高等教育出版社
    year: "2023"
    pages: 45—48

  - type: J
    author: 刘精明
    title: 城乡差异、城市分层与流动
    journal: 社会学研究
    year: "2021"
    issue: （3）
    pages: 45—67

  - type: N
    author: 习近平
    title: 在同各界优秀青年代表座谈时的讲话
    newspaper: 人民日报
    date: "2013-05-05"
    edition: "01"

  - type: EB/OL
    author: 国家统计局
    title: 2024年国民经济和社会发展统计公报
    source: http://www.stats.gov.cn
    access_date: "2025-02-28"
```

#### 支持的文献类型

##### `type: M`（专著/教材）

| 字段 | 必填 | 说明 |
|------|------|------|
| `author` | 是 | 主要责任者 |
| `title` | 是 | 文献题名 |
| `place` | 是 | 出版地 |
| `publisher` | 是 | 出版者 |
| `year` | 是 | 出版年 |
| `pages` | 否 | 起止页码，如 `45—48` |
| `version` | 否 | 版本，如 `5版` |

渲染示例：
`[1] 本书编写组.毛泽东思想和中国特色社会主义理论体系概论[M].北京：高等教育出版社，2023：45—48。`

##### `type: J`（期刊文章）

| 字段 | 必填 | 说明 |
|------|------|------|
| `author` | 是 | 主要责任者 |
| `title` | 是 | 文献题名 |
| `journal` | 是 | 刊名 |
| `year` | 是 | 出版年 |
| `issue` | 是 | 期号，如 `（3）` |
| `pages` | 是 | 起止页码 |

渲染示例：
`[2] 刘精明.城乡差异、城市分层与流动[J].社会学研究，2021，（3）：45—67。`

##### `type: N`（报纸文章）

| 字段 | 必填 | 说明 |
|------|------|------|
| `author` | 是 | 主要责任者 |
| `title` | 是 | 文献题名 |
| `newspaper` | 是 | 报纸名 |
| `date` | 是 | 出版日期，如 `2013-05-05` |
| `edition` | 否 | 版次，如 `01` |

渲染示例：
`[3] 习近平.在同各界优秀青年代表座谈时的讲话[N].人民日报，2013-05-05（01）。`

##### `type: EB/OL`（电子文献/网络资源）

| 字段 | 必填 | 说明 |
|------|------|------|
| `author` | 是 | 主要责任者 |
| `title` | 是 | 电子文献题名 |
| `source` | 是 | 文献出处或 URL |
| `access_date` | 是 | 访问/发表日期 |

渲染示例：
`[4] 国家统计局.2024年国民经济和社会发展统计公报[EB/OL].http://www.stats.gov.cn，2025-02-28。`

> 课程格式还支持论文集析出文献（`A/C`）、译著（`M` + 译者）等类型，当前模板已实现 `M`、`J`、`N`、`EB/OL` 四种。如需扩展，修改 [`src/sections/references.py`](src/sections/references.py) 中的 `_format_reference()` 函数。

---

## 完整 YAML 最小示例

```yaml
title: 示例论文题目
subtitle: ""
abstract: 本文摘要内容，不超过300字……
keywords:
  - 关键词一
  - 关键词二
  - 关键词三

sections:
  - type: heading1
    text: 引言
  - type: paragraph
    text: 正文第一段。
    cites: [1]
  - type: heading1
    text: 结语
  - type: paragraph
    text: 总结全文……

footnotes:
  - text: 作者.文献题名[M].北京：出版社，2024：1—10。

references:
  - type: M
    author: 作者
    title: 文献题名
    place: 北京
    publisher: 出版社
    year: "2024"
    pages: 1—10
```

---

## CLI 参数说明

```
.venv/bin/python generate.py [选项]

选项：
  --config PATH    配置文件路径（默认 config.yaml）
  --content PATH   内容文件路径（默认 content/paper.yaml）
  --output PATH    输出 docx 路径（指定后忽略 config 中的 output_filename）
  --count          仅统计摘要字数、关键词数量、正文汉字数，不生成文件
```

**正文字数统计规则：** 仅统计 `sections` 中 `type: paragraph` 的 `text` 字段，使用 Unicode 中日韩统一表意文字范围（`\u4e00-\u9fff`），不含标点。

---

## Word 输出格式规范

依据课程要求（详见 [`《毛泽东思想与中国特色社会主义理论体系概论》.md`](《毛泽东思想与中国特色社会主义理论体系概论》.md)）：

| 元素 | 字体 | 字号 | 其他 |
|------|------|------|------|
| 主标题 | 黑体 | 四号（14pt） | 居中 |
| 姓名（学号） | 宋体 | 小四（12pt） | 居中 |
| 摘要 / 关键词 | 宋体 | 小四 | 单倍行距 |
| 一级标题 | 宋体 | 四号 | 自动编号「一、」 |
| 二/三级标题 | 宋体 | 小四 | 自动编号 |
| 正文 | 宋体 | 小四 | 单倍行距 |
| 页下注 | 仿宋 | 五号（10.5pt） | Word 脚注区 |
| 参考文献 | 宋体 | 小四 | 文末 |
| 页面 | A4 | — | 边距约 2.5/2.8 cm，逼近 36字×35行 |

排版常量集中在 [`src/constants.py`](src/constants.py)，修改此文件即可全局调整字体与页边距。

---

## 复用本模板写新论文

1. **复制项目**（或仅复制 `src/`、`generate.py`、`requirements.txt`）
2. **新建内容文件** `content/新论文.yaml`，按上述字段规范填写
3. **修改 `config.yaml`** 中的作者信息
4. **运行**：
   ```bash
   .venv/bin/python generate.py --content content/新论文.yaml
   ```

### 扩展指南

| 需求 | 修改位置 |
|------|----------|
| 调整字体/字号/页边距 | `src/constants.py` |
| 新增标题层级或修改编号样式 | `src/sections/heading.py` |
| 新增参考文献类型（如析出文献 `A/C`） | `src/sections/references.py` → `_format_reference()` |
| 新增 section 类型（如表格、图片） | 在 `src/sections/` 新建模块，并在 `src/builder.py` 中添加分支 |
| 修改摘要/关键词校验规则 | `src/sections/abstract_block.py` |
| 调整脚注样式 | `src/footnotes.py` |

### 在代码中直接调用（不经过 CLI）

```python
from pathlib import Path
from src.builder import build_document, load_yaml

config = load_yaml(Path("config.yaml"))
content = load_yaml(Path("content/paper.yaml"))
document = build_document(config, content)
document.save("output/my_paper.docx")
```

---

## 已知限制

1. **PDF 导出**：模板只生成 `.docx`，PDF 需在 Word / WPS 中手动「另存为 PDF」
2. **页下注每页重编**：Word 脚注默认全文连续编号；模板在脚注文本前加带圈序号（①②③），但正文引用仍为上标阿拉伯数字
3. **36×35 网格**：通过页边距与行距逼近，无法在 python-docx 中像素级精确还原稿纸网格
4. **中文字体**：代码指定字体名为「黑体」「宋体」「仿宋」；macOS 若缺少对应字体，Word 会替换为系统 fallback 字体，请在生成后目视确认

---

## 依赖

| 包 | 用途 |
|----|------|
| `python-docx` | 生成与格式化 Word 文档 |
| `PyYAML` | 解析 YAML 内容文件 |

---

## 常见问题

**Q：YAML 解析报错 `expected <block end>`**

A：正文 `text` 中包含了未转义的英文双引号 `"`。改用中文引号「」，或用 `|` 块标量包裹整段文字。

**Q：`摘要超过300字` 报错**

A：缩短 `abstract` 字段内容至 300 字以内。

**Q：`关键词应为3—5个` 报错**

A：调整 `keywords` 列表长度。

**Q：脚注没有显示**

A：确认 `cites` 编号与 `footnotes` 列表位置对应（从 1 开始），且 `footnotes[n].text` 非空。

**Q：如何写一篇新论文而不影响当前论文**

A：复制 `content/paper.yaml` 为新文件（如 `content/paper2.yaml`），用 `--content` 参数指定即可。
