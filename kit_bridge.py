"""OdinSamKit 硬依赖：必须安装且版本 ≥ 最低要求。"""

from __future__ import annotations

from typing import Any

_MIN_KIT = (0, 3, 0)
_MIN_KIT_STR = "0.3.0"


def _parse_version(text: str) -> tuple[int, ...]:
    parts: list[int] = []
    for chunk in str(text).strip().split("."):
        digits = ""
        for ch in chunk:
            if ch.isdigit():
                digits += ch
            else:
                break
        parts.append(int(digits) if digits else 0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


def require_odinsam_kit(min_version: str = _MIN_KIT_STR) -> str:
    """导入并校验 OdinSamKit；失败则抛错（阻止节点加载）。"""
    min_tuple = _parse_version(min_version)
    try:
        from OdinSamKit.kit.version import __version__ as kit_version
    except Exception as e:
        raise ImportError(
            f"[DocumentAnalysis] 必须安装 OdinSamKit（≥{min_version}）。"
            f"请将 OdinSamKit 放到 ComfyUI/custom_nodes 后重启。原始错误: {e}"
        ) from e

    if _parse_version(kit_version) < min_tuple:
        raise ImportError(
            f"[DocumentAnalysis] OdinSamKit 版本过低：当前 {kit_version}，"
            f"需要 ≥{min_version}。请升级 OdinSamKit 后重启。"
        )
    return str(kit_version)


def embed_kit_config(description: str, config: dict[str, Any]) -> str:
    """将 KIT 配置嵌入 DESCRIPTION（无本地兜底）。"""
    require_odinsam_kit()
    from OdinSamKit.kit import embed_kit_config as _embed

    return _embed(description, config)
