<div align="center">
  <h1>DocumentAnalysis</h1>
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
    ComfyUI <b>document parser</b> node: upload <code>.txt</code> / <code>.md</code> (UTF-8),
    emit <code>STRING</code> by format (single output for txt, multi for markdown).
  </p>
  <p>
    <b>Node:</b> <code>OdinSamDocumentAnalysis</code> /
    文档解析 (OdinSam)<br>
    <b>Category:</b> <code>OdinSam/DocumentAnalysis</code> ·
    <b>Registry:</b> <code>odinsam-document-analysis</code>
  </p>
  <p>
    <img src="docs/node.png" alt="DocumentAnalysis node" width="420">
  </p>
</div>

## Features

| Feature | Detail |
|---------|--------|
| Ports | **Outputs only** (format / upload are in-node widgets) |
| Format | Combo `txt` / `markdown` (above the file field) |
| File | Read-only path box; filled after “Choose file to upload”; `.txt` / `.md` only |
| Encoding | UTF-8 only; non-UTF-8 raises an error |
| Format `txt` | Whole file → first STRING slot (label `text`) |
| Format `markdown` | Multi STRING outputs (max 16); slot labels = `###` titles |
| Auto parse | Parse after upload using the current format; re-parse on format change if a file is set (**extension does not override format**) |
| MD rules blurb | When format is `markdown`, a read-only rules panel appears under the upload button |
| OdinSamKit | **Required**: Chinese labels and rules visibility (no section headers) |

### Markdown rules

1. The line after each `### title` **must** be `#### content`, or an error is raised  
2. There must be a space between `###` / `####` and the text  
3. Empty title (after trim) → skip that group  
4. Duplicate titles → error  
5. Max 16 groups; output display names = titles  

```markdown
### Prompt
#### a cat sitting on a sofa
### Negative
#### blurry, low quality
```

→ Two STRING outputs labeled `Prompt` and `Negative`. Set downstream node titles to the same names for alignment.

## OdinSamKit

**Hard dependency.** Missing or too-old KIT → **load failure**.

| Item | Requirement |
|------|-------------|
| **Minimum KIT version** | **OdinSamKit ≥ 0.3.0** |
| Check | Browser console: `window.OdinSamKit.version` |
| Relationship | **Hard required** (import gate) |

Embedded config includes `labels` (`sections` is empty; widgets stay flat) and visibility for `md_rules` when `format=markdown`.  
Output ports are managed by this package’s frontend — **not** KIT `countSync`.

## Install

```bash
cd ComfyUI/custom_nodes
# required
git clone <OdinSamKit-repo> OdinSamKit
git clone https://github.com/odinGitGmail/ComfyUI-OdinSam-DocumentAnalysis.git DocumentAnalysis
```

Confirm `window.OdinSamKit.version` ≥ `0.3.0`, then restart ComfyUI.

Or via Registry / Manager: **`odinsam-kit`** + **`odinsam-document-analysis`**.

Menu: **文档解析 (OdinSam)** under `OdinSam/DocumentAnalysis`.

## Minimal usage

```text
Add「文档解析 (OdinSam)」
Pick format txt or markdown
Choose file to upload → .txt / .md
STRING outputs → [Show Text] or other text nodes
```

## Smoke checks

1. KIT ≥0.3.0 installed: upload `.txt`, format `txt`, wire to Show Text — full text OK.  
2. Valid paired `###`/`####`, format `markdown` — labels = titles; MD rules visible.  
3. Select `markdown` first, then upload a `.txt` — format stays markdown.  
4. Bad next line / duplicate title / non-UTF-8 → clear errors.  
5. Remove / downgrade KIT → DocumentAnalysis must fail to load with ≥0.3.0 message.

## License

MIT
