/**
 * DocumentAnalysis 前端（不依赖 OdinSamKit）：
 * - 上传 .txt / .md，路径写入只读「文件」框
 * - 上传后立即 preview 解析，并按结果改输出口显示名
 */
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const NODE_TYPE = "OdinSamDocumentAnalysis";
const MAX_SECTIONS = 16;

function findWidget(node, name) {
    return (node.widgets || []).find((w) => w.name === name);
}

function findOutputIndex(node, name) {
    return (node.outputs || []).findIndex((o) => o?.name === name);
}

function isLinked(node, outputIndex) {
    if (outputIndex < 0 || !node.outputs?.[outputIndex]) return false;
    const links = node.outputs[outputIndex].links;
    return Array.isArray(links) && links.length > 0;
}

function lockReadOnlyWidget(widget, { dim = true } = {}) {
    if (!widget) return;
    widget.disabled = true;
    widget.options = widget.options || {};
    widget.options.serialize = true;
    if (widget.inputEl) {
        widget.inputEl.disabled = true;
        widget.inputEl.readOnly = true;
        if (dim) {
            widget.inputEl.style.opacity = "0.85";
            widget.inputEl.style.pointerEvents = "none";
        }
    }
    const prevMouse = widget.mouse;
    widget.mouse = function (event, pos, node) {
        if (widget.disabled) return false;
        return prevMouse ? prevMouse.call(this, event, pos, node) : false;
    };
}

function setWidgetVisible(node, widget, show) {
    if (!widget) return;
    widget.hidden = !show;
    if (widget.element) widget.element.style.display = show ? "" : "none";
    if (widget.inputEl?.parentElement) {
        widget.inputEl.parentElement.style.display = show ? "" : "none";
    }
    try {
        node.setSize?.(node.computeSize?.() || node.size);
    } catch {
        /* ignore */
    }
    node.setDirtyCanvas?.(true, true);
}

/** 无 KIT 时：仅 markdown 显示规则说明 */
function syncMdRulesVisibility(node) {
    const format = findWidget(node, "format")?.value || "txt";
    const help = findWidget(node, "md_rules");
    setWidgetVisible(node, help, format === "markdown");
}

/** 本节点只做源输出：去掉全部左侧输入接线口（控件值仍走 widgets）。 */
function stripAllInputs(node) {
    if (!node.inputs?.length) return;
    for (let i = node.inputs.length - 1; i >= 0; i--) {
        node.removeInput(i);
    }
}

/** 去掉节点内的分区标题行（▼ 文档 / osk_section_*）。 */
function stripSectionHeaders(node) {
    const widgets = node.widgets;
    if (!Array.isArray(widgets) || !widgets.length) return;
    let removed = false;
    for (let i = widgets.length - 1; i >= 0; i--) {
        const widget = widgets[i];
        const name = String(widget?.name || "");
        if (!name.startsWith("osk_section_")) continue;
        removed = true;
        try {
            if (typeof node.removeWidget === "function") {
                node.removeWidget(widget);
                continue;
            }
        } catch {
            /* fall through */
        }
        const idx = widgets.indexOf(widget);
        if (idx >= 0) widgets.splice(idx, 1);
        try {
            widget.onRemove?.();
        } catch {
            /* ignore */
        }
    }
    if (!removed) return;
    try {
        node.setSize?.(node.computeSize?.() || node.size);
    } catch {
        /* ignore */
    }
    node.setDirtyCanvas?.(true, true);
}

/**
 * 同步 section_1…N 输出口：未接线的多余口删除；不足则补；label = 标题。
 */
function syncOutputs(node, titles) {
    if (!node.outputs) node.outputs = [];
    const wanted = Math.max(1, Math.min(MAX_SECTIONS, titles.length || 1));
    const labels = titles.length
        ? titles.slice(0, wanted)
        : Array.from({ length: wanted }, (_, i) => `section_${i + 1}`);

    for (let i = MAX_SECTIONS; i > wanted; i--) {
        const name = `section_${i}`;
        const idx = findOutputIndex(node, name);
        if (idx < 0) continue;
        if (isLinked(node, idx)) continue;
        node.removeOutput(idx);
    }

    for (let i = 1; i <= wanted; i++) {
        const name = `section_${i}`;
        let idx = findOutputIndex(node, name);
        if (idx < 0) {
            node.addOutput(name, "STRING");
            idx = findOutputIndex(node, name);
        }
        if (idx < 0) continue;
        const out = node.outputs[idx];
        out.name = name;
        out.type = "STRING";
        out.label = labels[i - 1] || name;
        // 部分前端用 localized_name 画口名
        out.localized_name = out.label;
    }

    try {
        node.setSize?.(node.computeSize?.() || node.size);
    } catch {
        /* ignore */
    }
    node.setDirtyCanvas?.(true, true);
    app.graph?.setDirtyCanvas?.(true, true);
}

/**
 * 上传/改格式后立刻解析，并改输出口显示名。
 * @param {{alertOnError?: boolean}} opts
 */
async function previewAndSync(node, opts = {}) {
    const fileWidget = findWidget(node, "file_path");
    const formatWidget = findWidget(node, "format");
    const file = (fileWidget?.value || "").trim();
    const format = formatWidget?.value || "txt";
    if (!file) {
        syncOutputs(node, format === "markdown" ? ["section_1"] : ["text"]);
        return { ok: true, titles: format === "markdown" ? [] : ["text"] };
    }
    try {
        const q = new URLSearchParams({ file, format });
        const res = await api.fetchApi(`/document_analysis/preview?${q}`);
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
            const err = data?.error || `preview HTTP ${res.status}`;
            console.warn("[DocumentAnalysis] preview:", err);
            if (opts.alertOnError) alert(`解析失败：${err}`);
            syncOutputs(node, format === "txt" ? ["text"] : ["section_1"]);
            return { ok: false, error: err };
        }
        const titles = Array.isArray(data.titles) ? data.titles : [];
        if (format === "markdown") {
            if (!titles.length) {
                syncOutputs(node, ["section_1"]);
            } else {
                syncOutputs(node, titles);
            }
        } else {
            syncOutputs(node, ["text"]);
        }
        return { ok: true, titles };
    } catch (e) {
        console.warn("[DocumentAnalysis] preview 失败", e);
        if (opts.alertOnError) alert(`解析失败：${e}`);
        return { ok: false, error: String(e) };
    }
}

function ensureUploadButton(node) {
    if (node._odinsamDocUploadReady) return;
    node._odinsamDocUploadReady = true;

    const fileWidget = findWidget(node, "file_path");
    if (!fileWidget) return;
    lockReadOnlyWidget(fileWidget);

    const helpWidget = findWidget(node, "md_rules");
    if (helpWidget) lockReadOnlyWidget(helpWidget, { dim: false });

    const uploadWidget = node.addWidget(
        "button",
        "Choose file to upload",
        null,
        () => {
            const input = document.createElement("input");
            input.type = "file";
            input.accept = ".txt,.md,text/plain,text/markdown";
            input.style.display = "none";
            document.body.appendChild(input);
            input.onchange = async () => {
                const file = input.files?.[0];
                input.remove();
                if (!file) return;
                const body = new FormData();
                body.append("file", file, file.name);
                try {
                    const res = await api.fetchApi("/document_analysis/upload", {
                        method: "POST",
                        body,
                    });
                    let data = {};
                    const raw = await res.text();
                    try {
                        data = JSON.parse(raw);
                    } catch {
                        data = { error: raw };
                    }
                    if (!res.ok) {
                        alert(data?.error || data?.message || raw || "上传失败");
                        return;
                    }

                    const savedName = data.name || file.name;
                    fileWidget.value = savedName;
                    if (fileWidget.inputEl) fileWidget.inputEl.value = savedName;

                    // 不按扩展名改「格式」：尊重用户已选的 txt/markdown
                    node.setDirtyCanvas?.(true, true);
                    // 上传后立刻按当前格式解析并改输出口名
                    await previewAndSync(node, { alertOnError: true });
                } catch (e) {
                    console.error("[DocumentAnalysis] 上传失败", e);
                    alert(String(e));
                }
            };
            input.click();
        }
    );

    // 顺序：… → 文件 → 上传按钮 → MD规则说明
    if (node.widgets) {
        const order = [];
        const take = (w) => {
            if (!w) return;
            const i = node.widgets.indexOf(w);
            if (i >= 0) {
                node.widgets.splice(i, 1);
                order.push(w);
            }
        };
        // 先抽出要重排的，再按目标顺序插回末尾相对位置
        const formatW = findWidget(node, "format");
        take(uploadWidget);
        take(helpWidget);
        // 插到 file_path 之后：format 与 file 保持原位，只移动 upload/help
        const fileIdx = node.widgets.indexOf(fileWidget);
        let at = fileIdx >= 0 ? fileIdx + 1 : node.widgets.length;
        for (const w of [uploadWidget, helpWidget]) {
            if (!w) continue;
            node.widgets.splice(at, 0, w);
            at += 1;
        }
        // format 若被误动则忽略；确保 format 仍在
        void formatW;
    }
    syncMdRulesVisibility(node);
}

/** 已上传文件时按当前格式重新解析并改口名 */
function parseIfHasFile(node, { alertOnError = true } = {}) {
    const file = (findWidget(node, "file_path")?.value || "").trim();
    if (!file) return Promise.resolve({ ok: true, skipped: true });
    return previewAndSync(node, { alertOnError });
}

function bindWatchers(node) {
    // 1) 节点级：切换「格式」且已有文件 → 立即解析（只包一层）
    if (!node._odinsamDocWidgetChanged) {
        node._odinsamDocWidgetChanged = true;
        const prevChanged = node.onWidgetChanged;
        node.onWidgetChanged = function (name, value, oldValue, widget) {
            const r = prevChanged?.apply(this, arguments);
            if (name === "format" && value !== oldValue) {
                syncMdRulesVisibility(this);
                parseIfHasFile(this, { alertOnError: true });
            }
            return r;
        };
    }

    // 2) 控件 callback：可重绑（KIT 可能覆盖），用标记避免叠多层我们自己的逻辑
    const formatWidget = findWidget(node, "format");
    if (!formatWidget || formatWidget._odinsamDocCb) return;
    formatWidget._odinsamDocCb = true;
    const prev = formatWidget.callback;
    formatWidget.callback = function (value, ...rest) {
        const r = prev?.call(this, value, ...rest);
        syncMdRulesVisibility(node);
        parseIfHasFile(node, { alertOnError: true });
        return r;
    };
}

app.registerExtension({
    name: "OdinSam.DocumentAnalysis",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData?.name !== NODE_TYPE) return;
        const onNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            onNodeCreated?.apply(this, arguments);
            stripAllInputs(this);
            stripSectionHeaders(this);
            const prevMenu = this.getExtraMenuOptions;
            this.getExtraMenuOptions = function (_, options) {
                prevMenu?.apply(this, arguments);
                if (!Array.isArray(options)) return;
                for (let i = options.length - 1; i >= 0; i--) {
                    const label = String(options[i]?.content || "");
                    if (/Convert .* to input|转换为输入|转成输入/i.test(label)) {
                        options.splice(i, 1);
                    }
                }
            };
        };
        const onConfigure = nodeType.prototype.onConfigure;
        nodeType.prototype.onConfigure = function () {
            onConfigure?.apply(this, arguments);
            stripAllInputs(this);
            stripSectionHeaders(this);
            parseIfHasFile(this, { alertOnError: false });
        };
    },
    async nodeCreated(node) {
        if (node.comfyClass !== NODE_TYPE && node.type !== NODE_TYPE) return;
        stripAllInputs(node);
        stripSectionHeaders(node);
        ensureUploadButton(node);
        bindWatchers(node);
        // KIT 可能稍后改写 format.callback，或补上旧分区头：再清一次
        setTimeout(() => {
            const fw = findWidget(node, "format");
            if (fw && !fw._odinsamDocCb) bindWatchers(node);
            stripSectionHeaders(node);
        }, 50);
        await previewAndSync(node);
        requestAnimationFrame(() => {
            stripAllInputs(node);
            stripSectionHeaders(node);
        });
        setTimeout(() => {
            stripAllInputs(node);
            stripSectionHeaders(node);
        }, 0);
    },
});
