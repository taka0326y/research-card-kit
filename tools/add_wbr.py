#!/usr/bin/env python3
"""BudouX で日本語の文節の切れ目に <wbr> を入れる（何度実行しても同じ結果になります）。

使い方:
    pip install budoux beautifulsoup4
    python3 tools/add_wbr.py example.html            # そのファイルを上書き
    python3 tools/add_wbr.py in.html out.html        # 別ファイルに出力

CSS の word-break: keep-all と組み合わせると、単語の途中で改行されなくなります。
<pre>・<code>・<script>・<style>・<svg>・<title>・バッジ（class="badge"）の中は触りません。
"""
import html
import re
import sys

import budoux
from bs4 import BeautifulSoup, Comment

SKIP = {"pre", "code", "script", "style", "svg", "title"}
CJK = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
# 行の先頭に来てはいけない文字（この前には <wbr> を入れない）
NO_HEAD = "、。，．）」』】〕！？：；,.)]}・ー…"


def main(src_path, dst_path):
    src = open(src_path, encoding="utf-8").read()
    src = src.replace("<wbr>", "")  # 入れ直すので、前の結果を消す
    parser = budoux.load_default_japanese_parser()
    soup = BeautifulSoup(src, "html.parser")
    for node in list(soup.find_all(string=True)):
        if isinstance(node, Comment):
            continue
        if any(p.name in SKIP for p in node.parents if p.name):
            continue
        if any("badge" in (p.get("class") or []) for p in node.parents if p.name):
            continue  # バッジ（丸いラベル）は折り返さない
        text = str(node)
        if not CJK.search(text):
            continue
        chunks = parser.parse(text)
        joined = "<wbr>".join(html.escape(c, quote=False) for c in chunks)
        # 太字・リンクなどの境目は <wbr> が入らないので、直前が要素なら足す
        prev = node.previous_sibling
        if (prev is not None and getattr(prev, "name", None) not in (None, "br")
                and text[:1] not in NO_HEAD and not text[:1].isspace()):
            joined = "<wbr>" + joined
        if joined == html.escape(text, quote=False):
            continue
        node.replace_with(BeautifulSoup(joined, "html.parser"))
    out = str(soup).replace("<wbr/>", "<wbr>").replace("</wbr>", "")
    out = re.sub(r"(<wbr>)+", "<wbr>", out)
    open(dst_path, "w", encoding="utf-8").write(out)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[-1])
