#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_board import render_board_svg, truncate  # noqa: E402
from schema import (  # noqa: E402
    CATALOG_PATH,
    CATEGORIES,
    README_PATH,
    REPO_ROOT,
    STAGES,
    load_json,
    sanitize_item,
    utc_today,
)

README_ZH_PATH = REPO_ROOT / "README.zh-CN.md"
BOARD_SVG_PATH = REPO_ROOT / "assets" / "ambient-loop-board.svg"

STATUS_BADGE = {
    "active": "Active",
    "pivoted": "Pivoted",
    "slowing": "Slowing",
    "stale": "Stale",
    "archived": "Archived",
    "acquired": "Acquired",
    "shutdown": "Shutdown",
    "research": "Paper",
    "case-study": "Case Study",
}

LOCAL_BADGE = {
    "yes": "Yes",
    "hybrid": "Hybrid",
    "no": "Cloud",
    "n/a": "—",
}


def md_escape(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\n", " ").strip()


def format_stars(item: Dict[str, Any]) -> str:
    stars = item.get("stars")
    metric = (item.get("metric_label") or "").strip()
    if isinstance(stars, int):
        base = f"{stars:,}★"
        return f"{base} ({md_escape(metric)})" if metric else base
    return md_escape(metric) if metric else "—"


def format_stage_pills(stages: List[str]) -> str:
    s_set = set(stages or [])
    labels = [f"`{st['code']}`" for st in STAGES if st["id"] in s_set]
    return " ".join(labels) if labels else "—"


def format_links(item: Dict[str, Any]) -> str:
    title = md_escape(item["title"])
    url = item["url"]
    out = f"**[{title}]({url})**" if url else f"**{title}**"
    sec_url = item.get("secondary_url") or ""
    sec_label = item.get("secondary_label") or "Link"
    if sec_url:
        out += f" · [{md_escape(sec_label)}]({sec_url})"
    return out


def sort_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    with_stars = sorted(
        [i for i in items if isinstance(i.get("stars"), int)],
        key=lambda x: (-int(x["stars"]), x["title"].lower()),
    )
    without_stars = sorted(
        [i for i in items if not isinstance(i.get("stars"), int)],
        key=lambda x: (x.get("discovered_at") or "", x["title"].lower()),
        reverse=True,
    )
    return with_stars + without_stars


def render_readme_text(catalog: Dict[str, Any], lang: str = "en") -> str:
    items = [sanitize_item(i) for i in (catalog.get("items") or [])]
    updated_at = catalog.get("updated_at") or utc_today()

    by_cat: Dict[str, List[Dict[str, Any]]] = {c["id"]: [] for c in CATEGORIES}
    stage_counts: Dict[str, int] = {s["id"]: 0 for s in STAGES}
    for it in items:
        by_cat[it["category"]].append(it)
        for s in it.get("stages") or []:
            if s in stage_counts:
                stage_counts[s] += 1
    for cid in by_cat:
        by_cat[cid] = sort_items(by_cat[cid])

    total = len(items)
    zh = lang == "zh"

    if zh:
        lines: List[str] = [
            '<p align="center">',
            '  <a href="https://github.com/rawmemory/awesome-ambient-ai">',
            '    <picture>',
            '      <source media="(prefers-color-scheme: dark)" srcset="assets/awesome-ambient-ai-banner-dark.png" />',
            '      <source media="(prefers-color-scheme: light)" srcset="assets/awesome-ambient-ai-banner-light.png" />',
            '      <img src="assets/awesome-ambient-ai-banner.png" alt="Awesome Ambient AI — 四阶段环境智能精选图谱" width="100%" />',
            '    </picture>',
            '  </a>',
            '</p>',
            "",
            '<h1 align="center">Awesome Ambient AI · 环境智能精选图谱</h1>',
            "",
            '<p align="center">',
            '  <a href="https://awesome.re"><img src="https://awesome.re/badge.svg" alt="Awesome" /></a>',
            '  <a href="LICENSE"><img src="https://img.shields.io/badge/License-CC0_1.0-lightgrey.svg" alt="License: CC0-1.0" /></a>',
            f'  <img src="https://img.shields.io/badge/Reviewed_Entries-{total}-10b981.svg" alt="Reviewed Entries" />',
            f'  <img src="https://img.shields.io/badge/Updated-{updated_at.replace("-", "--")}-1f2937.svg" alt="Last Updated" />',
            '</p>',
            "",
            '<p align="center">',
            '  <a href="README.md">English</a> · <strong>简体中文</strong> · '
            '<a href="https://github.com/rawmemory/awesome-personal-context">姊妹仓：Personal Context</a> · '
            '<a href="data/catalog.json">结构化 JSON</a> · '
            '<a href="https://github.com/rawmemory/awesome-ambient-ai/issues/new?template=submit_entry.yml">提交条目</a> · '
            '<a href="CONTRIBUTING.md">贡献指南</a>',
            '</p>',
            "",
            "一份严格人工审核的 **Ambient AI（环境智能）** 全景图谱——追踪 AI 如何走出对话框、融入用户的屏幕与物理环境，围绕 **「01 感知环境 Sense → 02 沉淀记忆 Remember → 03 主动触发 Anticipate → 04 前后台执行 Act」** 四大闭环支柱，覆盖实时全双工桌面、后台事件 Agent、穿戴硬件、反 1984 隐私主权边界与真实踩坑墓地。",
            "",
            "> **双星图谱说明**：由 [Raw Memory](https://rawmemory.app) 团队作为中立开放研究库维护。如果说姊妹仓 [`awesome-personal-context`](https://github.com/rawmemory/awesome-personal-context) 深耕 **02 记忆与上下文底座**，本仓库则聚焦完整的 **Ambient AI 感知-记忆-触发-执行闭环**。所有条目均经人工核验后入库，Raw Memory 本身按完全相同的客观标准收录。",
            "",
            "---",
            "",
            "## 四支柱闭环全景看板（自动生成）",
            "",
            "![Ambient AI 4-Stage Closed-Loop Board](assets/ambient-loop-board.svg)",
            "",
            "| 支柱 | 英文 | 已覆盖条目 | 核心职责 |",
            "| :--- | :--- | ---: | :--- |",
        ]
        for st in STAGES:
            lines.append(f"| **{st['zh']}** | {st['title']} | {stage_counts[st['id']]} | {st['desc']} |")
        lines.extend([
            "",
            "> 表格中的 **Loop** 列标注该项目覆盖的闭环支柱：`01` 感知环境 · `02` 沉淀记忆 · `03` 主动触发 · `04` 前后台执行。",
            "",
            "---",
            "",
            "## 严格收录与剔除边界",
            "",
            "真正的 **Ambient AI** 不是“会聊天的网页框”，也不是“手动拖连线的静态工作流”。本图谱坚持以下硬边界：",
            "",
            "- **收录**：全双工实时桌面操控（Skydive 等）、后台事件驱动与人工审批收件箱 Agent、7×24 屏幕/语音流式感知与 WebRTC 多模态底座、穿戴/智能眼镜硬件、主动介入时机（Proactive Timing）与个人记忆底座、已验证垂类（医疗听诊/无感会议）、实时安全探针与反 1984 本地隐私架构、经典奠基论文与真实墓地/反噬教训。",
            "- **剔除**：静态工作流编排工具（n8n / Dify）、普通聊天框套壳前端（Open WebUI 等）、通用 RAG 教程、缺乏一手代码/论文/文档佐证的营销落地页。",
            "",
            "---",
            "",
            "## 分类目录",
            "",
        ])
    else:
        lines = [
            '<p align="center">',
            '  <a href="https://github.com/rawmemory/awesome-ambient-ai">',
            '    <picture>',
            '      <source media="(prefers-color-scheme: dark)" srcset="assets/awesome-ambient-ai-banner-dark.png" />',
            '      <source media="(prefers-color-scheme: light)" srcset="assets/awesome-ambient-ai-banner-light.png" />',
            '      <img src="assets/awesome-ambient-ai-banner.png" alt="Awesome Ambient AI — 4-Stage Curated Catalog" width="100%" />',
            '    </picture>',
            '  </a>',
            '</p>',
            "",
            '<h1 align="center">Awesome Ambient AI</h1>',
            "",
            '<p align="center">',
            '  <a href="https://awesome.re"><img src="https://awesome.re/badge.svg" alt="Awesome" /></a>',
            '  <a href="LICENSE"><img src="https://img.shields.io/badge/License-CC0_1.0-lightgrey.svg" alt="License: CC0-1.0" /></a>',
            f'  <img src="https://img.shields.io/badge/Reviewed_Entries-{total}-10b981.svg" alt="Reviewed Entries" />',
            f'  <img src="https://img.shields.io/badge/Updated-{updated_at.replace("-", "--")}-1f2937.svg" alt="Last Updated" />',
            '</p>',
            "",
            '<p align="center">',
            '  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> · '
            '<a href="https://github.com/rawmemory/awesome-personal-context">Sister Repo: Personal Context</a> · '
            '<a href="data/catalog.json">Catalog JSON</a> · '
            '<a href="https://github.com/rawmemory/awesome-ambient-ai/issues/new?template=submit_entry.yml">Submit Entry</a> · '
            '<a href="CONTRIBUTING.md">Contributing</a>',
            '</p>',
            "",
            "A strictly curated, human-reviewed catalog of **Ambient AI** — intelligence that moves out of the chat box and lives calmly in your screen, audio, and physical environment across the **4-Stage Ambient Loop (`01 Sense → 02 Remember → 03 Anticipate → 04 Act`)**, including anti-surveillance privacy safeguards and honest post-mortems.",
            "",
            "> **Transparency & Sister Catalog Note**: Maintained as an open, neutral research catalog by the [Raw Memory](https://rawmemory.app) team alongside our memory-focused sister list [`awesome-personal-context`](https://github.com/rawmemory/awesome-personal-context). Every entry is manually verified before publication; Raw Memory itself is listed under the exact same objective criteria.",
            "",
            "---",
            "",
            "## 4-Stage Ambient Loop Landscape",
            "",
            "![Ambient AI 4-Stage Closed-Loop Board](assets/ambient-loop-board.svg)",
            "",
            "| Stage | Systems Covered | Focus |",
            "| :--- | ---: | :--- |",
        ]
        for st in STAGES:
            lines.append(f"| **`{st['code']}` · {st['title']}** | {stage_counts[st['id']]} | {st['desc']} |")
        lines.extend([
            "",
            "> In the tables below, the **Loop** column shows which stages each entry covers: `01` Sense · `02` Remember · `03` Anticipate · `04` Act.",
            "",
            "---",
            "",
            "## Strict Scope & Exclusion Policy",
            "",
            "Real **Ambient AI** is neither a chat box you manually prompt nor a static trigger-action flowchart. This catalog enforces a clear boundary:",
            "",
            "- **Included**: Full-duplex real-time desktop interfaces (e.g., Skydive, OpenSkydive, ego-lite), background event-driven ambient agents & human-in-the-loop inboxes, 24/7 screen/audio streaming & WebRTC multimodal stacks, wearable & smart-glasses hardware, proactive intervention timing & personal memory foundations, proven verticals (clinical scribes, bot-free meetings), real-time safety probes & local-first anti-1984 privacy safeguards, foundational papers (*Calm Technology*, *The Bitter Lesson*), and documented hardware/privacy graveyards.",
            "- **Excluded**: Static workflow orchestrators without ambient sensing (e.g., n8n, Dify), generic chat UIs (e.g., Open WebUI), generic RAG tutorials, and marketing pages without primary sources.",
            "",
            "---",
            "",
            "## Contents",
            "",
        ])

    for cat in CATEGORIES:
        cnt = len(by_cat[cat["id"]])
        anchor = cat["title"].lower().replace("&", "").replace("(", "").replace(")", "").replace(",", "").replace(" ", "-")
        while "--" in anchor:
            anchor = anchor.replace("--", "-")
        label = f"{cat['title']}（{cat['zh']}）" if zh else cat["title"]
        lines.append(f"- [{label}](#{anchor}) ({cnt})")

    recent = sorted(
        [i for i in items if i.get("category") != "graveyard"],
        key=lambda x: (x.get("published_at") or x.get("discovered_at") or "", int(x.get("stars") or 0)),
        reverse=True,
    )[:6]
    if recent:
        lines.extend(["", "---", "", "## Recently Reviewed Highlights" if not zh else "## 最新入库精选", ""])
        for it in recent:
            sig = format_stars(it)
            loop_str = format_stage_pills(it.get("stages") or [])
            lines.append(f"- {format_links(it)} ({sig} · {loop_str}) — {md_escape(truncate(it['summary'], 120))}")

    lines.extend(["", "---", ""])

    for cat in CATEGORIES:
        cid = cat["id"]
        cat_items = by_cat[cid]
        lines.append(f"## {cat['title']}")
        lines.append("")
        lines.append(f"*{cat['zh']} — {cat['desc']}*" if zh else f"*{cat['desc']}*")
        lines.append("")

        if not cat_items:
            lines.append("_Pending initial human review batch._")
            lines.append("")
            continue

        if cat["table_style"] == "project":
            lines.append("| Project | Signal | Loop | Local-First | Modality / Runtime | Status | Summary & Objective Note |")
            lines.append("| :--- | ---: | :---: | :---: | :--- | :---: | :--- |")
            for it in cat_items:
                proj = format_links(it)
                signal = format_stars(it)
                loop_str = format_stage_pills(it.get("stages") or [])
                local = LOCAL_BADGE.get(it["local_first"], "—")
                meta_parts = [p for p in [it.get("channels"), it.get("storage")] if p]
                meta = md_escape(" · ".join(meta_parts)) if meta_parts else "—"
                st = STATUS_BADGE.get(it["status"], it["status"])
                note_parts = [p for p in [md_escape(it["summary"])] if p]
                if it.get("why_it_matters"):
                    note_parts.append(f"**Note**: {md_escape(it['why_it_matters'])}")
                lines.append(f"| {proj} | {signal} | {loop_str} | {local} | {meta} | {st} | {' '.join(note_parts)} |")
        else:
            lines.append("| Source / Case | Signal / Date | Loop | Type | Status | Core Finding & Takeaway |")
            lines.append("| :--- | ---: | :---: | :---: | :---: | :--- |")
            for it in cat_items:
                proj = format_links(it)
                signal = format_stars(it)
                disc = md_escape(it.get("discovered_at") or "")
                if signal == "—":
                    signal = disc or "—"
                elif disc and it["kind"] in {"paper", "hn", "article"} and disc not in signal:
                    signal = f"{signal} · {disc}"
                loop_str = format_stage_pills(it.get("stages") or [])
                kind_label = it["kind"].upper() if it["kind"] == "hn" else it["kind"].capitalize()
                st = STATUS_BADGE.get(it["status"], it["status"])
                note_parts = [p for p in [md_escape(it["summary"])] if p]
                if it.get("why_it_matters"):
                    note_parts.append(f"**Takeaway**: {md_escape(it['why_it_matters'])}")
                lines.append(f"| {proj} | {signal} | {loop_str} | {kind_label} | {st} | {' '.join(note_parts)} |")

        lines.append("")

    if zh:
        lines.extend([
            "---",
            "",
            "## 结构化数据与贡献",
            "",
            "- **机器可读 JSON**：所有已审核条目同步保存在 [`data/catalog.json`](data/catalog.json)，包含四支柱 `stages` 映射、本地隐私姿态与客观评注，方便 Agent 或研究脚本直接消费。",
            "- **更新机制**：自动化扫描脚本定期追踪 GitHub、Hacker News 与 arXiv/OpenAlex 中的 Ambient AI、Proactive Agents 与全双工交互新进展，自动过滤静态工作流杂音并进入本地人工审核台（`make review`），经人工把关后统一渲染发布。",
            "- **提交 PR**：详见 [`CONTRIBUTING.md`](CONTRIBUTING.md)，编辑 `data/catalog.json` 后运行 `python3 scripts/render_readme.py` 即可同步刷新中英双语 README 与四支柱 SVG 看板。",
            "",
            "---",
            "",
            "## 维护组织 · Raw Memory 开源生态",
            "",
            "| 仓库 | 定位 | 说明 |",
            "| :--- | :---: | :--- |",
            "| **[rawmemory/awesome-ambient-ai](https://github.com/rawmemory/awesome-ambient-ai)** | 环境智能图谱 | 覆盖感知、记忆、主动触发、前后台执行与反 1984 隐私边界的全景图谱 *（当前仓库）* |",
            "| **[rawmemory/awesome-personal-context](https://github.com/rawmemory/awesome-personal-context)** | 个人上下文图谱 | 聚焦纯 Personal Context 四阶段闭环的姊妹研究目录（75+ 已审核条目） |",
            "| **[rawmemory/raw-memory](https://github.com/rawmemory/raw-memory)** | 核心引擎 + App | 本地优先个人记忆引擎、`Raw Memory.app`、CLI/MCP 与 Touch ID Vault |",
            "| **[rawmemory/record-for-agent-skill](https://github.com/rawmemory/record-for-agent-skill)** | 官方语音 Skill | 零 API 离线转写与双因子说话人识别 Skill |",
            "",
        ])
    else:
        lines.extend([
            "---",
            "",
            "## Machine-Readable Catalog & Contributing",
            "",
            "- **Structured JSON**: Every reviewed entry (including its 4-stage `stages` mapping and local-first posture) is available in [`data/catalog.json`](data/catalog.json) for researchers and agents.",
            "- **How this list is updated**: Automated discovery scans GitHub, Hacker News, and arXiv/OpenAlex for ambient, proactive, wearable, and full-duplex AI developments, filters out static workflow noise, and queues candidates into the local human review workbench (`make review`) before anything is published.",
            "- **Submit an entry**: See [`CONTRIBUTING.md`](CONTRIBUTING.md). Edit `data/catalog.json` and run `python3 scripts/render_readme.py` to regenerate the SVG board and bilingual READMEs.",
            "",
            "---",
            "",
            "## Maintained by Raw Memory",
            "",
            "| Repository | Role | Description |",
            "| :--- | :---: | :--- |",
            "| **[rawmemory/awesome-ambient-ai](https://github.com/rawmemory/awesome-ambient-ai)** | Ambient AI Map | Human-reviewed full-stack Ambient AI catalog across Sense → Remember → Anticipate → Act *(you are here)* |",
            "| **[rawmemory/awesome-personal-context](https://github.com/rawmemory/awesome-personal-context)** | Sister Catalog | Strictly scoped pure Personal Context &amp; memory catalog (75+ reviewed entries) |",
            "| **[rawmemory/raw-memory](https://github.com/rawmemory/raw-memory)** | Core + App | Local-first personal memory engine, `Raw Memory.app`, CLI/MCP &amp; Touch ID Vault |",
            "| **[rawmemory/record-for-agent-skill](https://github.com/rawmemory/record-for-agent-skill)** | Official Skill | Zero-API offline transcription &amp; dual-factor speaker diarization skill |",
            "",
        ])
    return "\n".join(lines)


def render_to_disk(
    catalog_path: Path = CATALOG_PATH,
    readme_path: Path = README_PATH,
    readme_zh_path: Optional[Path] = None,
    svg_path: Optional[Path] = None,
) -> str:
    catalog = load_json(catalog_path, {"schema_version": 1, "updated_at": utc_today(), "items": []})
    en_text = render_readme_text(catalog, lang="en")
    readme_path.write_text(en_text, encoding="utf-8")

    zh_target = readme_zh_path if readme_zh_path is not None else (readme_path.parent / "README.zh-CN.md")
    zh_target.write_text(render_readme_text(catalog, lang="zh"), encoding="utf-8")

    svg_target = svg_path if svg_path is not None else (readme_path.parent / "assets" / "ambient-loop-board.svg")
    svg_target.parent.mkdir(parents=True, exist_ok=True)
    svg_target.write_text(render_board_svg(catalog), encoding="utf-8")
    return en_text


def main() -> int:
    parser = argparse.ArgumentParser(description="Render bilingual READMEs and 4-stage Ambient AI SVG board from data/catalog.json.")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if generated files are out of date.")
    args = parser.parse_args()

    catalog = load_json(CATALOG_PATH, {"schema_version": 1, "updated_at": utc_today(), "items": []})
    expected_en = render_readme_text(catalog, lang="en")
    expected_zh = render_readme_text(catalog, lang="zh")
    expected_svg = render_board_svg(catalog)

    if args.check:
        checks = [
            (README_PATH, expected_en),
            (README_ZH_PATH, expected_zh),
            (BOARD_SVG_PATH, expected_svg),
        ]
        stale = [p.name for p, exp in checks if (p.read_text(encoding="utf-8") if p.exists() else "") != exp]
        if stale:
            print(f"Out of sync: {', '.join(stale)}. Run python3 scripts/render_readme.py.", file=sys.stderr)
            return 1
        print("README.md, README.zh-CN.md, and assets/ambient-loop-board.svg are in sync.")
        return 0

    render_to_disk(CATALOG_PATH, README_PATH, README_ZH_PATH, BOARD_SVG_PATH)
    print(f"Rendered README.md, README.zh-CN.md, and assets/ambient-loop-board.svg ({len(catalog.get('items') or [])} entries).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
