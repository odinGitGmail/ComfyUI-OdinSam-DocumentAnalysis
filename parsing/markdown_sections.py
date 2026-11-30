"""按 ### / #### 成对规则解析 Markdown 分段。"""

from __future__ import annotations

import re
from typing import NamedTuple

_MAX_SECTIONS = 16

# ### / #### 与文字之间须有空格；允许仅标记行（空标题/空内容）
_H3 = re.compile(r"^###(?!#)(?:\s+(.*))?$")
_H4 = re.compile(r"^####(?:\s+(.*))?$")


class Section(NamedTuple):
    title: str
    content: str


def parse_markdown_sections(text: str, *, max_sections: int = _MAX_SECTIONS) -> list[Section]:
    """解析 Markdown 文本为标题-内容组。

    规则：
    - 每个 ``###`` 行的下一行必须是 ``####``，否则报错。
    - ``###`` / ``####`` 与文字之间允许空格。
    - 标题去空白后为空 → 忽略该组。
    - 标题重复 → 报错。
    - 有效组超过 max_sections → 报错。
    - 孤立 ``####`` → 报错。
    """
    lines = text.splitlines()
    sections: list[Section] = []
    seen: set[str] = set()
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        h3 = _H3.match(line)
        if h3 is not None:
            title = (h3.group(1) or "").strip()
            if i + 1 >= n:
                raise ValueError(
                    f"第 {i + 1} 行「###」之后缺少下一行；下一行必须是「#### 内容」"
                )
            h4 = _H4.match(lines[i + 1])
            if h4 is None:
                raise ValueError(
                    f"第 {i + 1} 行「###」的下一行必须是「#### 内容」，"
                    f"实际为: {lines[i + 1]!r}"
                )
            content = (h4.group(1) or "").strip()
            if title:
                if title in seen:
                    raise ValueError(f"标题不能重复: {title}")
                seen.add(title)
                sections.append(Section(title=title, content=content))
                if len(sections) > max_sections:
                    raise ValueError(f"Markdown 分段最多支持 {max_sections} 组")
            i += 2
            continue

        if _H4.match(line) is not None:
            raise ValueError(
                f"第 {i + 1} 行出现孤立的「####」；每个「####」前一行必须是对应的「###」"
            )
        i += 1

    return sections
