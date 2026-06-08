#!/usr/bin/env python3
"""CLI entry point for generating course paper Word documents."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.builder import build_from_files, collect_body_text, count_chinese_chars, load_yaml


def main() -> int:
    parser = argparse.ArgumentParser(description="生成期末论文 Word 文档")
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="配置文件路径（默认 config.yaml）",
    )
    parser.add_argument(
        "--content",
        default="content/paper.yaml",
        help="论文内容 YAML 路径（默认 content/paper.yaml）",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="输出 docx 路径（默认从 config 读取）",
    )
    parser.add_argument(
        "--count",
        action="store_true",
        help="仅统计正文字数，不生成文档",
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    config_path = root / args.config
    content_path = root / args.content

    if not config_path.exists():
        print(f"错误：配置文件不存在 {config_path}", file=sys.stderr)
        return 1
    if not content_path.exists():
        print(f"错误：内容文件不存在 {content_path}", file=sys.stderr)
        return 1

    config = load_yaml(config_path)
    content = load_yaml(content_path)

    body_text = collect_body_text(content)
    char_count = count_chinese_chars(body_text)
    abstract_len = len(content.get("abstract", ""))

    print(f"摘要字数：{abstract_len}（要求 ≤300）")
    print(f"关键词数量：{len(content.get('keywords', []))}（要求 3—5）")
    print(f"正文字数（汉字）：{char_count}（目标约 6000）")

    if args.count:
        return 0

    if not config.get("author_name") or not config.get("student_id"):
        print("提示：config.yaml 中学号/姓名未填写，将使用占位符「姓名（学号）」")

    output_dir = root / config.get("output_dir", "output")
    output_dir.mkdir(parents=True, exist_ok=True)

    if args.output:
        output_path = Path(args.output)
        if not output_path.is_absolute():
            output_path = root / output_path
    else:
        author = config.get("author_name") or "paper"
        sid = config.get("student_id") or "draft"
        filename = config.get("output_filename") or f"{sid}-{author}.docx"
        if "{student_id}" in filename or "{author_name}" in filename:
            filename = filename.format(
                student_id=sid,
                author_name=author,
            )
        output_path = output_dir / filename

    document = build_from_files(config_path, content_path)
    document.save(str(output_path))
    print(f"已生成：{output_path}")
    print("请在 Word 中检查排版后另存为 PDF，按「学号-姓名」命名提交。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
