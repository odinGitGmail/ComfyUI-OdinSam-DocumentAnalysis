"""文档解析：读盘与 Markdown 分段。"""

from .file_io import list_document_files, read_utf8_document, resolve_input_file
from .markdown_sections import parse_markdown_sections

__all__ = [
    "list_document_files",
    "read_utf8_document",
    "resolve_input_file",
    "parse_markdown_sections",
]
