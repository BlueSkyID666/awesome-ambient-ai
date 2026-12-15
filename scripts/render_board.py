#!/usr/bin/env python3
from __future__ import annotations

import html
from typing import Any, Dict, List

from schema import STAGES, sanitize_item, utc_today

STATUS_SHORT = {
    "active": "Active",
    "pivoted": "Pivoted",
    "slowing": "Slowing",
    "stale": "Stale",
    "archived": "Archived",
    "acquired": "Acquired",
    "shutdown": "Shutdown",
    "research": "Paper",
    "case-study": "Case",
}


def svg_escape(text: str) -> str:
    return html.escape(text or "", quote=True)


def truncate(text: str, max_len: int) -> str:
    s = (text or "").strip()
    return s if len(s) <= max_len else s[: max_len - 1].rstrip() + "…"


def compact_signal(item: Dict[str, Any]) -> str:
    stars = item.get("stars")
    if isinstance(stars, int):
        if stars >= 1000:
            return f"{stars / 1000:.1f}k★".replace(".0k★", "k★")
        return f"{stars}★"
    kind = item.get("kind") or ""
    return {"paper": "Paper", "spec": "Spec", "product": "App", "hardware": "HW"}.get(kind, "Case")


SHORT_BOARD_TITLES = {
    "openai-skydive": ("OpenAI Skydive", "Live Video + Voice Mac"),
    "openai-gpt63-astra-dots": ("GPT-6.3 & Dots", "24/7 Background Agents"),
    "citrolabs-ego-lite": ("ego (lite)", "Human + Agent Browser"),
    "nafisfaysal-openskydive": ("OpenSkydive", "OSS macOS Voice Overlay"),
    "saadkamal-opensky": ("Opensky", "Cross-OS Skydive OSS"),
    "langchain-ai-ambient-agent-101": ("LangGraph Ambient 101", "Event Inbox Email Agent"),
    "always-on-personal-intelligence": ("Always-On AI", "Sensing-Memory-Action"),
    "arxiv-2611-13457-coco": ("Coco · Local Proactive", "Desktop Observer Paper"),
    "arxiv-2612-08826-pipa": ("PIPA · Proactive Timing", "Profile Adaptation Paper"),
    "arxiv-2505-14668-contextagent": ("ContextAgent · Sensory", "Open-World Proactive"),
    "stanford-hcp": ("Human Context Protocol", "Stanford User-Held Spec"),
    "openai-skydive-safety-probes": ("Skydive Safety Probes", "Real-Time Activation Stack"),
    "granola-apple-watch": ("Granola + Watch", "Botless Meetings + Watch"),
    "rawmemory-raw-memory": ("Raw Memory", "Local SQLite + Vault"),
    "rawmemory-awesome-personal-context": ("Awesome Personal Context", "Sister Memory Catalog"),
}

STAGE_SUBTITLES = {
    "sense": "Live screen video, audio, wearables & OS signals",
    "remember": "Personal context, continuous learning & local vaults",
    "anticipate": "Event triggers, intervention timing & agent inboxes",
    "act": "Full-duplex foreground GUI & 24/7 background runs",
}


def select_stage_representatives(items: List[Dict[str, Any]], stage_id: str, limit: int = 9) -> List[Dict[str, Any]]:
    in_stage = [i for i in items if stage_id in (i.get("stages") or []) and i.get("category") != "graveyard"]

    preferred_by_stage = {
        "sense": [
            "openai-skydive",
            "screenpipe-screenpipe",
            "activitywatch-activitywatch",
            "pipecat-ai-pipecat",
            "livekit-agents",
            "basedhardware-omi",
            "kyutai-labs-moshi",
            "mentra-community-mentraos",
            "zackriya-solutions-meetily",
        ],
        "remember": [
            "hindsightai-hindsight",
            "evermind-ai-everos",
            "karlicoss-promnesia",
            "rawmemory-raw-memory",
            "rawmemory-awesome-personal-context",
            "stanford-hcp",
            "always-on-personal-intelligence",
            "arxiv-2611-13457-coco",
            "tdi-awesome-private-ai",
        ],
        "anticipate": [
            "openai-gpt63-astra-dots",
            "home-assistant-core",
            "thunlp-proactiveagent",
            "langchain-ai-agent-inbox",
            "langchain-ai-ambient-agent-101",
            "lowentropyai-awesome-proactive-ai",
            "leomariga-proactiveagent",
            "tao-hpu-awesome-proactive-agents",
            "arxiv-2612-08826-pipa",
        ],
        "act": [
            "openai-skydive",
            "trycua-cua",
            "citrolabs-ego-lite",
            "simular-ai-agent-s",
            "microsoft-ufo",
            "saadkamal-opensky",
            "nafisfaysal-openskydive",
            "openai-skydive-safety-probes",
            "nvidia-ai-blueprints-ambient-healthcare-agents",
        ],
    }

    by_id = {i["id"]: i for i in in_stage}
    picked: List[Dict[str, Any]] = []
    seen_ids = set()
    for pid in preferred_by_stage.get(stage_id, []):
        if pid in by_id and pid not in seen_ids:
            picked.append(by_id[pid])
            seen_ids.add(pid)

    def rank_key(it: Dict[str, Any]):
        stars = it.get("stars")
        star_num = int(stars) if isinstance(stars, int) else 0
        has_star = 1 if isinstance(stars, int) and star_num > 0 else 0
        return (-has_star, -star_num, it.get("title", "").lower())

    for it in sorted(in_stage, key=rank_key):
        if len(picked) >= limit:
            break
        if it["id"] not in seen_ids:
            picked.append(it)
            seen_ids.add(it["id"])
    return picked[:limit]


def render_board_svg(catalog: Dict[str, Any]) -> str:
    items = [sanitize_item(i) for i in (catalog.get("items") or [])]
    updated_at = catalog.get("updated_at") or utc_today()
    total = len(items)

    stage_counts: Dict[str, int] = {s["id"]: 0 for s in STAGES}
    local_count = 0
    full_loop_count = 0
    paper_count = 0
    graveyard_items: List[Dict[str, Any]] = []

    for it in items:
        st_list = it.get("stages") or []
        for s in st_list:
            if s in stage_counts:
                stage_counts[s] += 1
        if it.get("local_first") == "yes":
            local_count += 1
        if len(st_list) == 4:
            full_loop_count += 1
        if it.get("kind") == "paper":
            paper_count += 1
        if it.get("category") == "graveyard" or it.get("status") in {"pivoted", "archived", "shutdown", "acquired"}:
            graveyard_items.append(it)

    W, H = 1200, 696
    pad, col_gap = 24, 16
    col_w = (W - pad * 2 - col_gap * 3) // 4
    col_y, col_h = 154, 452

    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Awesome Ambient AI 4-Stage Closed-Loop Board">',
        "  <defs>",
        "    <style>",
        '      .sans { font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Helvetica, Arial, sans-serif; }',
        '      .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        "    </style>",
        '    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '      <path d="M 0 1 L 10 5 L 0 9 z" fill="#737373" />',
        "    </marker>",
        "  </defs>",
        f'  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="#ffffff" stroke="#e5e5e3" />',
        f'  <rect x="{pad}" y="20" width="28" height="28" rx="6" fill="#111111" />',
        f'  <text x="{pad + 14}" y="38.5" text-anchor="middle" fill="#ffffff" font-size="11.5" font-weight="700" class="mono">AA</text>',
        f'  <text x="{pad + 38}" y="34" fill="#111111" font-size="16" font-weight="700" class="sans">AMBIENT AI · 4-STAGE CLOSED-LOOP BOARD</text>',
        f'  <text x="{pad + 38}" y="51" fill="#666666" font-size="11.5" class="sans">01 Sense Environment → 02 Retain Context → 03 Anticipate &amp; Trigger → 04 Act &amp; Co-Exist</text>',
        f'  <rect x="{W - pad - 248}" y="22" width="248" height="26" rx="13" fill="#f4f4f2" stroke="#e5e5e3" />',
        f'  <text x="{W - pad - 124}" y="39" text-anchor="middle" fill="#333333" font-size="11" font-weight="600" class="mono">{total} Reviewed · Updated {svg_escape(updated_at)}</text>',
        f'  <rect x="{pad}" y="72" width="{W - pad * 2}" height="56" rx="10" fill="#fafaf8" stroke="#e5e5e3" />',
    ]

    node_w, node_gap, start_x, flow_y = 224, 68, pad + 26, 85
    for idx, st in enumerate(STAGES):
        nx = start_x + idx * (node_w + node_gap)
        cnt = stage_counts[st["id"]]
        svg.extend([
            f'  <rect x="{nx}" y="{flow_y}" width="{node_w}" height="30" rx="6" fill="#ffffff" stroke="#d4d4d0" />',
            f'  <rect x="{nx + 6}" y="{flow_y + 5}" width="24" height="20" rx="4" fill="#111111" />',
            f'  <text x="{nx + 18}" y="{flow_y + 18.5}" text-anchor="middle" fill="#ffffff" font-size="10" font-weight="700" class="mono">{st["code"]}</text>',
            f'  <text x="{nx + 38}" y="{flow_y + 19}" fill="#111111" font-size="11.5" font-weight="650" class="sans">{svg_escape(st["title"])}</text>',
            f'  <text x="{nx + node_w - 10}" y="{flow_y + 19}" text-anchor="end" fill="#666666" font-size="11" font-weight="600" class="mono">{cnt}</text>',
        ])
        if idx < 3:
            ax1, ax2, ay = nx + node_w + 8, nx + node_w + node_gap - 10, flow_y + 15
            svg.append(f'  <line x1="{ax1}" y1="{ay}" x2="{ax2}" y2="{ay}" stroke="#737373" stroke-width="1.5" marker-end="url(#arrow)" />')

    svg.append(
        f'  <text x="{W // 2}" y="144" text-anchor="middle" fill="#737373" font-size="10.5" class="mono">'
        "↺  CALM LOOP: 04 Action &amp; human interrupts feed continuous learning back into 02 Context &amp; 03 Trigger timing"
        "</text>"
    )

    for idx, st in enumerate(STAGES):
        sid = st["id"]
        cx = pad + idx * (col_w + col_gap)
        cnt = stage_counts[sid]
        pct = int(round((cnt / total) * 100)) if total else 0
        bar_w = int(round((col_w - 28) * (cnt / total))) if total else 0
        reps = select_stage_representatives(items, sid, limit=9)
        remaining = max(0, cnt - len(reps))

        svg.extend([
            f'  <rect x="{cx}" y="{col_y}" width="{col_w}" height="{col_h}" rx="10" fill="#fafaf9" stroke="#e5e5e3" />',
            f'  <rect x="{cx}" y="{col_y}" width="{col_w}" height="4" rx="2" fill="#111111" />',
            f'  <text x="{cx + 14}" y="{col_y + 26}" fill="#111111" font-size="12" font-weight="700" class="sans">{st["code"]} · {svg_escape(st["title"].upper())}</text>',
            f'  <rect x="{cx + col_w - 68}" y="{col_y + 12}" width="54" height="20" rx="10" fill="#111111" />',
            f'  <text x="{cx + col_w - 41}" y="{col_y + 25.5}" text-anchor="middle" fill="#ffffff" font-size="10" font-weight="600" class="mono">{cnt} ({pct}%)</text>',
            f'  <rect x="{cx + 14}" y="{col_y + 38}" width="{col_w - 28}" height="5" rx="2.5" fill="#e8e8e4" />',
            f'  <rect x="{cx + 14}" y="{col_y + 38}" width="{max(4, bar_w) if cnt else 0}" height="5" rx="2.5" fill="#111111" />',
            f'  <text x="{cx + 14}" y="{col_y + 58}" fill="#666666" font-size="9.8" class="sans">{svg_escape(STAGE_SUBTITLES.get(sid, truncate(st["desc"], 43)))}</text>',
        ])

        ry = col_y + 68
        for it in reps:
            is_local = it.get("local_first") == "yes"
            is_full = len(it.get("stages") or []) == 4
            sig = compact_signal(it)
            badge_text = f"4/4·{sig}" if is_full else sig
            badge_w = max(44, len(badge_text) * 6 + 10)
            short_override = SHORT_BOARD_TITLES.get(it["id"])
            raw_name = short_override[0] if short_override else it["title"]
            raw_sub = short_override[1] if short_override else (it.get("channels") or it.get("storage") or it.get("category") or "")
            name = truncate(raw_name, 19 if is_full else 24)
            sub_meta = truncate(raw_sub, 25)
            dot_color = "#0f766e" if is_local else "#a3a3a3"
            bx = cx + col_w - 16 - badge_w
            b_fill = "#111111" if is_full else "#f3f3f0"
            b_txt = "#ffffff" if is_full else "#333333"
            svg.extend([
                f'  <rect x="{cx + 12}" y="{ry}" width="{col_w - 24}" height="36" rx="7" fill="#ffffff" stroke="#e5e5e3" />',
                f'  <circle cx="{cx + 23}" cy="{ry + 18}" r="3.5" fill="{dot_color}" />',
                f'  <text x="{cx + 33}" y="{ry + 16}" fill="#111111" font-size="11" font-weight="600" class="sans">{svg_escape(name)}</text>',
                f'  <text x="{cx + 33}" y="{ry + 29}" fill="#737373" font-size="9.5" class="mono">{svg_escape(sub_meta)}</text>',
                f'  <rect x="{bx}" y="{ry + 8}" width="{badge_w}" height="19" rx="5" fill="{b_fill}" />',
                f'  <text x="{bx + badge_w / 2:.1f}" y="{ry + 20.5}" text-anchor="middle" fill="{b_txt}" font-size="9" font-weight="600" class="mono">{svg_escape(badge_text)}</text>',
            ])
            ry += 40

        if not reps:
            svg.append(f'  <text x="{cx + 14}" y="{ry + 20}" fill="#888888" font-size="11" class="sans">No reviewed entries yet</text>')
        elif remaining > 0:
            svg.append(f'  <text x="{cx + col_w // 2}" y="{col_y + col_h - 10}" text-anchor="middle" fill="#737373" font-size="10.5" class="mono">+ {remaining} more in catalog</text>')

    fy = col_y + col_h + 16
    fh = H - fy - 18
    gy_sorted = sorted(graveyard_items, key=lambda g: (0 if g.get("category") == "graveyard" else 1, g.get("title", "")))
    gy_labels = [f"{truncate(g['title'].split('(')[0].strip(), 26)} ({STATUS_SHORT.get(g['status'], g['status'])})" for g in gy_sorted[:4]]
    gy_text = " · ".join(gy_labels) if gy_labels else "None"

    svg.extend([
        f'  <rect x="{pad}" y="{fy}" width="{W - pad * 2}" height="{fh}" rx="10" fill="#fafaf8" stroke="#e5e5e3" />',
        f'  <circle cx="{pad + 18}" cy="{fy + 20}" r="4" fill="#0f766e" />',
        f'  <text x="{pad + 28}" y="{fy + 24}" fill="#333333" font-size="11" class="mono">Local-First ({local_count})</text>',
        f'  <circle cx="{pad + 158}" cy="{fy + 20}" r="4" fill="#a3a3a3" />',
        f'  <text x="{pad + 168}" y="{fy + 24}" fill="#333333" font-size="11" class="mono">Cloud / Hybrid / Paper</text>',
        f'  <rect x="{pad + 332}" y="{fy + 11}" width="32" height="17" rx="4" fill="#111111" />',
        f'  <text x="{pad + 348}" y="{fy + 22.5}" text-anchor="middle" fill="#ffffff" font-size="9.5" font-weight="600" class="mono">4/4</text>',
        f'  <text x="{pad + 372}" y="{fy + 24}" fill="#333333" font-size="11" class="mono">Full-Loop Systems ({full_loop_count})  ·  Research Papers ({paper_count})</text>',
        f'  <text x="{pad + 18}" y="{fy + 44}" fill="#737373" font-size="10.5" class="mono">GRAVEYARD &amp; BACKLASH: {svg_escape(truncate(gy_text, 122))}</text>',
        "</svg>",
        "",
    ])
    return "\n".join(svg)
