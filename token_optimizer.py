#!/usr/bin/env python3
"""Reduce the number of tokens in text before you send it to Claude.

Claude reads text in tokens. Less text means fewer tokens, faster answers
and lower cost. This tool removes waste that Claude does not need:

- extra spaces at the end of lines
- too many empty lines
- HTML comments (optional)
- repeated lines (optional, good for logs)

Run it on a prompt, a document or a context file. Then send the result
to Claude. The meaning of the text stays the same.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


def estimate_tokens(text: str) -> int:
    """Estimate the number of Claude tokens in text.

    Claude uses about one token for every four characters of English text.
    The real count can be a little different.
    """
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


def remove_html_comments(text: str) -> str:
    """Remove <!-- ... --> blocks."""
    return COMMENT_RE.sub("", text)


def collapse_whitespace(text: str) -> str:
    """Trim spaces at line ends and collapse many empty lines to one."""
    out: list[str] = []
    blank_run = 0
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line == "":
            blank_run += 1
            if blank_run > 1:
                continue
        else:
            blank_run = 0
        out.append(line)
    return "\n".join(out).strip()


def dedupe_lines(text: str) -> str:
    """Remove repeated lines. Keep the first one and add a count."""
    counts: dict[str, int] = {}
    order: list[str] = []
    for line in text.splitlines():
        key = line.rstrip()
        if not key:
            continue
        if key not in counts:
            counts[key] = 0
            order.append(key)
        counts[key] += 1

    out: list[str] = []
    for key in order:
        if counts[key] > 1:
            out.append(f"{key}  (x{counts[key]})")
        else:
            out.append(key)
    return "\n".join(out)


def optimize(
    text: str,
    *,
    strip_comments: bool = True,
    fix_whitespace: bool = True,
    dedupe: bool = False,
) -> str:
    """Return a shorter version of text with the same meaning."""
    if strip_comments:
        text = remove_html_comments(text)
    if fix_whitespace:
        text = collapse_whitespace(text)
    if dedupe:
        text = dedupe_lines(text)
        if fix_whitespace:
            text = collapse_whitespace(text)
    return text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Reduce the number of tokens in text for Claude."
    )
    parser.add_argument("-i", "--input", help="Input file. Default: standard input.")
    parser.add_argument("-o", "--output", help="Output file. Default: standard output.")
    parser.add_argument(
        "--dedupe",
        action="store_true",
        help="Remove repeated lines and add a count. Good for logs.",
    )
    parser.add_argument(
        "--keep-html-comments",
        action="store_true",
        help="Do not remove HTML comments.",
    )
    parser.add_argument(
        "--no-whitespace",
        action="store_true",
        help="Do not trim spaces or collapse empty lines.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Do not print token statistics.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.input:
        text = Path(args.input).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    result = optimize(
        text,
        strip_comments=not args.keep_html_comments,
        fix_whitespace=not args.no_whitespace,
        dedupe=args.dedupe,
    )

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(result + ("\n" if result else ""), encoding="utf-8")
    else:
        sys.stdout.write(result + ("\n" if result else ""))

    if not args.quiet:
        before = estimate_tokens(text)
        after = estimate_tokens(result)
        saved = before - after
        pct = (saved / before * 100) if before else 0.0
        print(
            f"tokens: ~{before} -> ~{after} (saved ~{saved}, {pct:.1f}%)",
            file=sys.stderr,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
