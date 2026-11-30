"""DocumentAnalysis — OdinSam 文档解析节点（业务仓）。

OdinSamKit 为可选 UI 增强：未安装时节点仍可正常选文件、解析与输出。
"""

from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS
from .server_routes import register_routes

WEB_DIRECTORY = "./web"

try:
    register_routes()
except Exception as e:
    print(f"[DocumentAnalysis] 注册路由失败（节点仍可加载）: {e}")

__all__ = [
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
    "WEB_DIRECTORY",
]
