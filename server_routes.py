"""上传与预览 API（不依赖 OdinSamKit）。"""

from __future__ import annotations

import os

from aiohttp import web

import folder_paths

from .parsing.file_io import list_document_files, read_utf8_document
from .parsing.markdown_sections import parse_markdown_sections

_ALLOWED_EXT = {".txt", ".md"}
_MAX_UPLOAD_BYTES = 8 * 1024 * 1024


_ROUTES_REGISTERED = False


def register_routes() -> None:
    """向 PromptServer 注册路由；重复导入时跳过。"""
    global _ROUTES_REGISTERED
    if _ROUTES_REGISTERED:
        return
    try:
        from server import PromptServer
    except Exception:
        return

    routes = PromptServer.instance.routes

    @routes.get("/document_analysis/files")
    async def list_files(_request: web.Request) -> web.Response:
        return web.json_response({"files": list_document_files()})

    @routes.post("/document_analysis/upload")
    async def upload_file(request: web.Request) -> web.Response:
        post = await request.post()
        upload = post.get("file")
        if upload is None or not getattr(upload, "file", None):
            return web.Response(text="缺少 file 字段", status=400)

        filename = os.path.basename(getattr(upload, "filename", "") or "")
        if not filename:
            return web.Response(text="文件名为空", status=400)

        ext = os.path.splitext(filename)[1].lower()
        if ext not in _ALLOWED_EXT:
            return web.Response(text="仅支持 .txt / .md", status=400)

        data = upload.file.read()
        if len(data) > _MAX_UPLOAD_BYTES:
            return web.Response(text="文件过大（上限 8MB）", status=400)

        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            return web.Response(text="文件不是有效的 UTF-8 编码", status=400)

        input_dir = folder_paths.get_input_directory()
        os.makedirs(input_dir, exist_ok=True)
        dest = os.path.join(input_dir, filename)
        # 避免覆盖：重名则加 (n)
        if os.path.exists(dest):
            stem, suffix = os.path.splitext(filename)
            i = 1
            while True:
                candidate = f"{stem} ({i}){suffix}"
                dest = os.path.join(input_dir, candidate)
                if not os.path.exists(dest):
                    filename = candidate
                    break
                i += 1

        with open(dest, "wb") as f:
            f.write(data)

        return web.json_response({"name": filename, "files": list_document_files()})

    @routes.get("/document_analysis/preview")
    async def preview(request: web.Request) -> web.Response:
        file_name = request.rel_url.query.get("file", "")
        fmt = request.rel_url.query.get("format") or request.rel_url.query.get(
            "mode", "txt"
        )
        try:
            text = read_utf8_document(file_name)
            if fmt == "markdown":
                sections = parse_markdown_sections(text)
                return web.json_response(
                    {
                        "format": "markdown",
                        "titles": [s.title for s in sections],
                        "count": len(sections),
                    }
                )
            return web.json_response(
                {"format": "txt", "titles": ["text"], "count": 1}
            )
        except Exception as e:
            return web.json_response({"error": str(e)}, status=400)

    _ROUTES_REGISTERED = True
