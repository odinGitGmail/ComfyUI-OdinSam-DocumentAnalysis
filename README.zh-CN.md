<div align="center">
  <h1>DocumentAnalysis（文档解析）</h1>
  <p>
    <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
    <a href="pyproject.toml"><img alt="Version" src="https://img.shields.io/badge/version-0.2.0-blue.svg"></a>
    <a href="https://github.com/comfyanonymous/ComfyUI"><img alt="ComfyUI" src="https://img.shields.io/badge/ComfyUI-Custom%20Node-00b894.svg"></a>
    <a href="https://www.python.org/"><img alt="Python" src="https://img.shields.io/badge/Python-%3E%3D3.9-3776AB.svg"></a>
    <a href="https://registry.comfy.org"><img alt="Registry" src="https://img.shields.io/badge/Registry-odinsam--document--analysis-6c5ce7.svg"></a>
  </p>
  <p>
    <a href="README.md">English</a> ·
    <a href="README.zh-CN.md">中文</a>
  </p>
  <p>
    ComfyUI <b>文档解析节点</b>：上传 <code>.txt</code> / <code>.md</code>（UTF-8），
    按格式输出 <code>STRING</code>（txt 单口 / markdown 多口）。
  </p>
  <p>
    <b>节点：</b> <code>OdinSamDocumentAnalysis</code> /
    文档解析 (OdinSam)<br>
    <b>分类：</b> <code>OdinSam/DocumentAnalysis</code> ·
    <b>Registry：</b> <code>odinsam-document-analysis</code>
  </p>
  <p>
    <img src="docs/node.png" alt="文档解析节点外观" width="420">
  </p>
</div>

## 功能

| 能力 | 说明 |
|------|------|
| 接线 | **仅输出**，无输入口（格式 / 上传均为节点内控件） |
| 格式 | 下拉 `txt` / `markdown`（在「文件」上方） |
| 文件 | 灰色只读框；「Choose file to upload」上传后显示文件名；仅 `.txt` / `.md` |
| 编码 | 固定 UTF-8；非 UTF-8 报错 |
| 格式 `txt` | 整文件 → 第 1 个 STRING 口（显示名 `text`） |
| 格式 `markdown` | 按段多输出（最多 16）；口显示名 = `###` 标题 |
| 自动解析 | 上传后立即按当前格式解析；切换格式且已有文件时再解析并改口名（**不按扩展名改格式**） |
| MD 规则说明 | 格式为 `markdown` 时，上传按钮下方显示只读规则 |
| OdinSamKit | **必装**：中文标签、规则区显隐（无分区标题） |

### Markdown 规则

1. 每一行 `### 标题` 的**下一行**必须是 `#### 内容`，否则报错  
2. `###` / `####` 与文字之间要有空格  
3. 标题去空白后为空 → 忽略该组  
4. 标题重复 → 报错（标题不能重复）  
5. 最多 16 组；输出口显示名 = 标题  

```markdown
### Prompt
#### a cat sitting on a sofa
### Negative
#### blurry, low quality
```

→ 两个 STRING 口，显示名分别为 `Prompt`、`Negative`。建议将下游节点 title 设为同名以便对齐。

## 与 OdinSamKit

**本节点硬依赖 OdinSamKit。** 未安装或版本过低时**拒绝加载**。

| 项 | 要求 |
|----|------|
| **最低 KIT 版本** | **OdinSamKit ≥ 0.3.0** |
| 探测 | 浏览器控制台：`window.OdinSamKit.version` |
| 关系 | **硬依赖**（加载门禁） |

嵌入配置含 `labels`（`sections` 为空，控件平铺），以及 `format=markdown` 时显示 `md_rules`。  
输出口由本包前端管理，**不与** KIT `countSync` 抢口。

## 安装

```bash
cd ComfyUI/custom_nodes
# 必装
git clone <OdinSamKit 地址> OdinSamKit
git clone https://github.com/odinGitGmail/ComfyUI-OdinSam-DocumentAnalysis.git DocumentAnalysis
```

请确认 `window.OdinSamKit.version` ≥ `0.3.0` 后重启 ComfyUI。

也可通过 Registry / Manager 安装： **`odinsam-kit`** + **`odinsam-document-analysis`**。

节点菜单：**文档解析 (OdinSam)**（分类 `OdinSam/DocumentAnalysis`）。

## 最小用法

```text
拖出「文档解析 (OdinSam)」
选择格式 txt 或 markdown
Choose file to upload → 上传 .txt / .md
输出口 STRING → [Show Text] 或其他文本节点
```

## 验收建议

1. 已装 KIT ≥0.3.0：上传 `.txt`，格式 `txt`，接到 Show Text，全文正确。  
2. 合法成对 `###`/`####`：格式 `markdown`，口名=标题，内容正确；可见 MD 规则区。  
3. 先选 `markdown` 再上传 `.txt`：格式保持 markdown，不按扩展名改回 txt。  
4. 下一行不是 `####`、标题重复、非 UTF-8 → 明确报错。  
5. 卸掉 / 降级 KIT：DocumentAnalysis 应加载失败并提示需 ≥0.3.0。

## 许可证

MIT
