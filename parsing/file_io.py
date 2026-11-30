"""输入目录下的 .txt / .md 列举与 UTF-8 读取。"""

from __future__ import annotations

import os

import folder_paths

_ALLOWED_EXT = {".txt", ".md"}


def list_document_files() -> list[str]:
    """列出 input 目录中的 .txt / .md（仅文件名，按字典序）。"""
    input_dir = folder_paths.get_input_directory()
    if not os.path.isdir(input_dir):
        return []
    names = []
    for name in os.listdir(input_dir):
        full = os.path.join(input_dir, name)
        if not os.path.isfile(full):
            continue
        ext = os.path.splitext(name)[1].lower()
        if ext in _ALLOWED_EXT:
            names.append(name)
    return sorted(names)


def resolve_input_file(file_name: str) -> str:
    """解析为 input 目录下的绝对路径，并校验扩展名。"""
    if not file_name or not str(file_name).strip():
        raise ValueError("未选择文件")
    name = str(file_name).strip()
    ext = os.path.splitext(name)[1].lower()
    if ext not in _ALLOWED_EXT:
        raise ValueError(f"仅支持 .txt / .md，当前为: {ext or '(无扩展名)'}")

    full = folder_paths.get_annotated_filepath(name)
    input_dir = os.path.abspath(folder_paths.get_input_directory())
    full_abs = os.path.abspath(full)
    if os.path.commonpath([input_dir, full_abs]) != input_dir:
        raise ValueError("非法文件路径")
    if not os.path.isfile(full_abs):
        raise FileNotFoundError(f"文件不存在: {name}")
    return full_abs


def read_utf8_document(file_name: str) -> str:
    """以 UTF-8 严格模式读取文档；解码失败则报错。"""
    path = resolve_input_file(file_name)
    try:
        with open(path, "r", encoding="utf-8", errors="strict") as f:
            return f.read()
    except UnicodeDecodeError as e:
        raise ValueError(f"文件不是有效的 UTF-8 编码: {file_name}") from e
