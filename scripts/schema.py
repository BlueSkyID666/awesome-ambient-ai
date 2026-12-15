from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse, urlunparse

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
CATALOG_PATH = DATA_DIR / "catalog.json"
README_PATH = REPO_ROOT / "README.md"
REVIEW_STATE_DIR = REPO_ROOT / ".review-state"
INBOX_PATH = REVIEW_STATE_DIR / "inbox.json"
REJECTED_PATH = REVIEW_STATE_DIR / "rejected.json"
RUNS_LOG_PATH = REVIEW_STATE_DIR / "runs.jsonl"

CATEGORIES: List[Dict[str, str]] = [
    {
        "id": "realtime-desktop",
        "title": "Real-Time Desktop & Full-Duplex Interfaces",
        "zh": "全双工实时桌面操控与前沿交互",
        "desc": "Always-watching, low-latency desktop and browser co-presence: live screen video streaming, voice barge-in, visual overlays, and instant human takeover.",
        "table_style": "project",
    },
    {
        "id": "event-agents",
        "title": "Background & Event-Driven Ambient Agents",
        "zh": "后台事件驱动与异步环境 Agent",
        "desc": "Always-on background agents triggered by emails, webhooks, schedules, or OS state — acting quietly in the background and surfacing only via human-in-the-loop inboxes.",
        "table_style": "project",
    },
    {
        "id": "sensing-streaming",
        "title": "Continuous Sensing, Streaming Video & Full-Duplex Audio",
        "zh": "持续环境感知、流式视频与全双工语音底座",
        "desc": "24/7 desktop/audio capture pipelines, real-time WebRTC multimodal transports, streaming video understanding, and native full-duplex spoken dialogue engines.",
        "table_style": "project",
    },
    {
        "id": "wearables-hardware",
        "title": "Wearable AI, Smart Glasses & Ambient Hardware",
        "zh": "穿戴 AI、智能眼镜与物理空间环境硬件",
        "desc": "Always-on physical form factors — open-source pendants, smart-glasses operating systems, watch companions, and local-first smart home sensing.",
        "table_style": "project",
    },
    {
        "id": "proactive-memory",
        "title": "Proactive Intelligence & Personal Context Memory",
        "zh": "主动介入决策与个人长期记忆底座",
        "desc": "Deciding when to speak vs. stay calm, continuous learning across sessions, and local-first personal memory layers that eliminate the daily context tax.",
        "table_style": "project",
    },
    {
        "id": "vertical-ambient",
        "title": "Production Verticals (Clinical Scribes & Bot-Free Meetings)",
        "zh": "已验证垂类环境智能（医疗听诊与无感会议）",
        "desc": "Proven real-world ambient products already generating high daily utility: bot-free local meeting listeners and ambient clinical documentation.",
        "table_style": "project",
    },
    {
        "id": "privacy-sovereignty",
        "title": "Privacy, Local-First Sovereignty & Real-Time Safeguards",
        "zh": "隐私主权、本地优先与实时安全护栏（反 1984）",
        "desc": "Preventing Ambient AI from becoming 1984: real-time activation probes, zero-retention guarantees, user-held context protocols, and fully offline stacks.",
        "table_style": "evidence",
    },
    {
        "id": "research-benchmarks",
        "title": "Foundational Research, Surveys & Benchmarks",
        "zh": "奠基论文、综述与评测基准",
        "desc": "Landmark essays, peer-reviewed papers, and real-world benchmarks defining calm technology, proactive timing, continuous lifelogs, and OS-level computer use.",
        "table_style": "evidence",
    },
    {
        "id": "graveyard",
        "title": "Graveyard, Pivots & Privacy Backlash",
        "zh": "停更墓地、硬件阵亡与隐私反噬案例",
        "desc": "Shut-down cloud gadgets, forced acquisitions, strategic pivots, and public surveillance backlashes — honest lessons on why naive Ambient AI fails.",
        "table_style": "evidence",
    },
]

CATEGORY_IDS = {c["id"] for c in CATEGORIES}
CATEGORY_MAP = {c["id"]: c for c in CATEGORIES}

STAGES: List[Dict[str, str]] = [
    {
        "id": "sense",
        "code": "01",
        "title": "Sense Environment",
        "zh": "01 · 感知环境",
        "short": "Sense",
        "desc": "Continuously observe screen video, ambient audio, wearables, meetings, and OS/event streams.",
    },
    {
        "id": "remember",
        "code": "02",
        "title": "Retain Context",
        "zh": "02 · 沉淀记忆",
        "short": "Remember",
        "desc": "Persist personal context, continuous learning, and privacy-bounded vaults across sessions and models.",
    },
    {
        "id": "anticipate",
        "code": "03",
        "title": "Anticipate & Trigger",
        "zh": "03 · 主动触发",
        "short": "Anticipate",
        "desc": "Judge when to intervene vs. stay calm via event triggers, proactive timing models, and approval inboxes.",
    },
    {
        "id": "act",
        "code": "04",
        "title": "Act & Co-Exist",
        "zh": "04 · 前后台执行",
        "short": "Act",
        "desc": "Execute via full-duplex foreground GUI/overlays or quiet 24/7 background runs with instant human takeover.",
    },
]

STAGE_ORDER = [s["id"] for s in STAGES]
STAGE_IDS = set(STAGE_ORDER)
STAGE_MAP = {s["id"]: s for s in STAGES}

VALID_KINDS = {"github", "paper", "hn", "product", "spec", "article", "hardware"}
VALID_LOCAL_FIRST = {"yes", "hybrid", "no", "n/a"}
VALID_STATUSES = {
    "active",
    "pivoted",
    "slowing",
    "stale",
    "archived",
    "acquired",
    "shutdown",
    "research",
    "case-study",
}

# Explicit non-ambient static workflow builders, generic chat wrappers, and RAG tutorials to filter out.
EXCLUDED_GITHUB_REPOS = {
    "n8n-io/n8n",
    "langgenius/dify",
    "open-webui/open-webui",
    "langchain-ai/langchain",
    "run-llama/llama_index",
    "firecrawl/firecrawl",
    "crewaiinc/crewai",
    "significant-gravitas/autogpt",
    "mintplex-labs/anything-llm",
    "danny-avila/librechat",
    "chatboxai/chatbox",
    "lobehub/lobe-chat",
}

NON_AMBIENT_KEYWORDS = [
    "workflow automation platform",
    "chatgpt web ui",
    "rag tutorial",
    "prompt engineering guide",
    "awesome chatgpt prompts",
    "web scraper api",
    "static form builder",
]


def utc_today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def normalize_url(raw_url: str) -> str:
    url = (raw_url or "").strip()
    if not url:
        return ""
    parsed = urlparse(url)
    scheme = (parsed.scheme or "https").lower()
    netloc = parsed.netloc.lower()
    if netloc.startswith("www."):
        netloc = netloc[4:]
    path = parsed.path.rstrip("/")
    if netloc == "arxiv.org":
        path = re.sub(r"v\d+$", "", path)
        scheme = "https"
    if netloc == "github.com":
        parts = [p for p in path.split("/") if p]
        if len(parts) >= 2:
            path = f"/{parts[0].lower()}/{parts[1].lower()}"
    query = parsed.query if netloc == "news.ycombinator.com" else ""
    return urlunparse((scheme, netloc, path, "", query, ""))


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "").strip().lower()).strip("-")
    return s[:64] or "item"


def extract_github_repo(url: str) -> str:
    parsed = urlparse((url or "").strip())
    if parsed.netloc.lower() not in {"github.com", "www.github.com"}:
        return ""
    parts = [p for p in parsed.path.split("/") if p]
    if len(parts) >= 2 and parts[0].lower() not in {"orgs", "topics", "search", "sponsors"}:
        return f"{parts[0]}/{parts[1].removesuffix('.git')}"
    return ""


def is_excluded_candidate(repo: str, title: str, desc: str) -> Tuple[bool, str]:
    repo_l = (repo or "").strip().lower()
    if repo_l and repo_l in EXCLUDED_GITHUB_REPOS:
        return True, f"Excluded non-ambient repo: {repo}"
    blob = f"{title} {desc}".lower()
    for kw in NON_AMBIENT_KEYWORDS:
        if kw in blob:
            return True, f"Matched non-ambient exclusion keyword: {kw}"
    return False, ""


def infer_stages(category: str, title: str, desc: str) -> List[str]:
    blob = f"{title} {desc}".lower()
    found: List[str] = []
    if category in {"sensing-streaming", "wearables-hardware", "vertical-ambient"} or any(
        k in blob for k in ["screen", "video", "audio", "voice", "wearable", "glasses", "sensor", "record", "listen", "capture", "webrtc", "stream", "meeting"]
    ):
        found.append("sense")
    if category in {"proactive-memory", "privacy-sovereignty"} or any(
        k in blob for k in ["memory", "context", "lifelog", "vault", "personalization", "history", "learns", "self-evolving"]
    ):
        found.append("remember")
    if category in {"event-agents", "proactive-memory"} or any(
        k in blob for k in ["proactive", "ambient", "trigger", "event-driven", "inbox", "intervene", "timing", "wake-up", "anticipate", "background"]
    ):
        found.append("anticipate")
    if category in {"realtime-desktop", "event-agents"} or any(
        k in blob for k in ["computer use", "computer-use", "desktop", "browser", "click", "overlay", "full-duplex", "agent", "control", "automation", "execute"]
    ):
        found.append("act")
    if not found:
        mapping = {
            "realtime-desktop": ["sense", "act"],
            "event-agents": ["anticipate", "act"],
            "sensing-streaming": ["sense"],
            "wearables-hardware": ["sense"],
            "proactive-memory": ["remember", "anticipate"],
            "vertical-ambient": ["sense", "act"],
            "privacy-sovereignty": ["remember"],
            "research-benchmarks": ["sense", "anticipate"],
            "graveyard": ["sense"],
        }
        found = mapping.get(category, ["sense"])
    return [s for s in STAGE_ORDER if s in set(found)]


def sanitize_item(raw: Dict[str, Any], *, keep_review_fields: bool = False) -> Dict[str, Any]:
    url = str(raw.get("url") or "").strip()
    repo = str(raw.get("repo") or extract_github_repo(url)).strip()
    title = str(raw.get("title") or (repo.split("/")[-1] if repo else "Untitled")).strip()
    category = str(raw.get("category") or "event-agents").strip().lower()
    if category not in CATEGORY_IDS:
        category = "event-agents"

    kind = str(raw.get("kind") or ("github" if repo else "article")).strip().lower()
    if kind not in VALID_KINDS:
        kind = "article"

    local_first = str(raw.get("local_first") or ("n/a" if kind in {"paper", "article", "hn"} else "hybrid")).strip().lower()
    if local_first not in VALID_LOCAL_FIRST:
        local_first = "n/a"

    status = str(raw.get("status") or ("research" if kind == "paper" else "active")).strip().lower()
    if status not in VALID_STATUSES:
        status = "active"

    stars_val = raw.get("stars")
    stars: Optional[int]
    if stars_val is None or stars_val == "":
        stars = None
    else:
        try:
            stars = int(stars_val)
        except (TypeError, ValueError):
            stars = None

    raw_stages = raw.get("stages")
    if isinstance(raw_stages, list):
        cleaned_stages = [s for s in STAGE_ORDER if s in {str(x).strip().lower() for x in raw_stages}]
    else:
        cleaned_stages = []
    if not cleaned_stages:
        cleaned_stages = infer_stages(category, title, str(raw.get("summary") or ""))

    item_id = str(raw.get("id") or slugify(repo or title)).strip()
    item: Dict[str, Any] = {
        "id": item_id,
        "title": title,
        "repo": repo,
        "url": url,
        "secondary_url": str(raw.get("secondary_url") or "").strip(),
        "secondary_label": str(raw.get("secondary_label") or "").strip(),
        "category": category,
        "stages": cleaned_stages,
        "kind": kind,
        "summary": str(raw.get("summary") or "").strip(),
        "why_it_matters": str(raw.get("why_it_matters") or "").strip(),
        "channels": str(raw.get("channels") or "").strip(),
        "local_first": local_first,
        "storage": str(raw.get("storage") or "").strip(),
        "license": str(raw.get("license") or "").strip(),
        "status": status,
        "stars": stars,
        "metric_label": str(raw.get("metric_label") or "").strip(),
        "source_type": str(raw.get("source_type") or kind).strip(),
        "discovered_at": str(raw.get("discovered_at") or utc_today()).strip(),
    }
    if raw.get("published_at"):
        item["published_at"] = str(raw["published_at"]).strip()
    if keep_review_fields:
        review_status = str(raw.get("review_status") or "pending").strip().lower()
        if review_status not in {"pending", "approved", "rejected"}:
            review_status = "pending"
        item["review_status"] = review_status
        flags = raw.get("red_flags")
        item["red_flags"] = [str(f).strip() for f in flags if str(f).strip()] if isinstance(flags, list) else []
        item["reviewer_note"] = str(raw.get("reviewer_note") or "").strip()
    return item


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json_atomic(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".{os.getpid()}.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp.replace(path)


def ensure_review_state_files() -> None:
    REVIEW_STATE_DIR.mkdir(parents=True, exist_ok=True)
    if not INBOX_PATH.exists():
        save_json_atomic(INBOX_PATH, {"schema_version": 1, "updated_at": utc_now_iso(), "items": []})
    if not REJECTED_PATH.exists():
        save_json_atomic(REJECTED_PATH, {"schema_version": 1, "updated_at": utc_now_iso(), "items": []})
