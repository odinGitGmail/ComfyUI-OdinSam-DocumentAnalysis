"""DocumentAnalysis — OdinSam 文档解析节点（业务仓）。

硬依赖 OdinSamKit ≥ 0.3.0：未安装或版本过低时拒绝加载。
"""

from .kit_bridge import require_odinsam_kit

require_odinsam_kit("0.3.0")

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
