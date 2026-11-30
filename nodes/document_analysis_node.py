"""文档解析节点：上传文本，按格式输出 string（txt 单口 / markdown 多口）。"""

from __future__ import annotations

import os

from ..kit_bridge import embed_kit_config
from ..parsing.file_io import read_utf8_document, resolve_input_file
from ..parsing.markdown_sections import parse_markdown_sections

_MAX_SECTIONS = 16
_FMT_TXT = "txt"
_FMT_MD = "markdown"
_FORMATS = [_FMT_TXT, _FMT_MD]

_SECTION_NAMES = tuple(f"section_{i}" for i in range(1, _MAX_SECTIONS + 1))

_MD_RULES_TEXT = (
    "Markdown 解析规则：\n"
    "1. 每一行「### 标题」的下一行必须是「#### 内容」，否则报错\n"
    "2. ### / #### 与文字之间要有空格\n"
    "3. 标题去空白后为空 → 忽略该组\n"
    "4. 标题重复 → 报错（标题不能重复）\n"
    "5. 最多 16 组；输出口显示名 = 标题\n"
    "示例：\n"
    "### Prompt\n"
    "#### a cat on a sofa\n"
    "### Negative\n"
    "#### blurry, low quality"
)

# KIT 仅增强控件标签/分区；输出口由本包 web JS 管理，不与 KIT countSync 抢口
_KIT_CONFIG = {
    "version": 1,
    "labels": {
        "format": "格式",
        "file_path": "文件",
        "md_rules": "MD规则",
    },
    "sections": [
        {
            "id": "source",
            "title": "文档",
            "widgets": ["format", "file_path", "md_rules"],
            "inputs": [],
            "defaultCollapsed": False,
        }
    ],
    "visibility": [
        {
            "watch": "format",
            "equals": ["markdown"],
            "showWidgets": ["md_rules"],
        }
    ],
}


class DocumentAnalysis:
    """文档解析：txt → 1×STRING；markdown → 最多 16×STRING（口名=标题）。"""

    CATEGORY = "OdinSam/DocumentAnalysis"
    RETURN_TYPES = tuple(["STRING"] * _MAX_SECTIONS)
    RETURN_NAMES = _SECTION_NAMES
    FUNCTION = "analyze"
    DESCRIPTION = embed_kit_config(
        "OdinSam DocumentAnalysis：上传 .txt/.md（UTF-8），"
        "格式 txt 输出全文；markdown 按 ### 标题 + #### 内容成组多输出。"
        "不安装 OdinSamKit 也可完整使用；安装 KIT（建议>=0.2.0）可获得中文标签与分区。",
        _KIT_CONFIG,
    )

    @classmethod
    def INPUT_TYPES(cls):
        # 顺序：格式 → 文件；上传按钮与规则说明由前端排到文件下方
        return {
            "required": {
                "format": (["txt", "markdown"], {"default": "txt"}),
                "file_path": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": False,
                        "placeholder": "上传后显示文件名",
                    },
                ),
                "md_rules": (
                    "STRING",
                    {
                        "default": _MD_RULES_TEXT,
                        "multiline": True,
                    },
                ),
            }
        }

    @classmethod
    def IS_CHANGED(cls, file_path, format, md_rules="", **_kwargs):
        try:
            path = resolve_input_file(file_path)
            mtime = os.path.getmtime(path)
        except Exception:
            mtime = 0
        return f"{format}:{file_path}:{mtime}"

    @classmethod
    def VALIDATE_INPUTS(cls, file_path, format, md_rules="", **_kwargs):
        if format not in _FORMATS:
            return f"未知格式: {format}"
        if not file_path or not str(file_path).strip():
            return "请先上传文件"
        try:
            read_utf8_document(file_path)
        except Exception as e:
            return str(e)
        return True

    def analyze(self, file_path, format, md_rules=""):
        # md_rules 仅用于界面说明，不参与计算
        text = read_utf8_document(file_path)
        results = [""] * _MAX_SECTIONS

        if format == _FMT_TXT:
            results[0] = text
            return tuple(results)

        sections = parse_markdown_sections(text, max_sections=_MAX_SECTIONS)
        for i, section in enumerate(sections):
            results[i] = section.content
        return tuple(results)


NODE_CLASS_MAPPINGS = {
    "OdinSamDocumentAnalysis": DocumentAnalysis,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "OdinSamDocumentAnalysis": "文档解析 (OdinSam)",
}
