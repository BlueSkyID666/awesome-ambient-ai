#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from schema import (  # noqa: E402
    CATALOG_PATH,
    INBOX_PATH,
    REJECTED_PATH,
    RUNS_LOG_PATH,
    ensure_review_state_files,
    extract_github_repo,
    is_excluded_candidate,
    load_json,
    normalize_url,
    sanitize_item,
    save_json_atomic,
    slugify,
    utc_now_iso,
    utc_today,
)

USER_AGENT = "awesome-ambient-ai-collector/1.0 (+https://github.com/rawmemory/awesome-ambient-ai)"

GITHUB_QUERIES: List[Tuple[str, str]] = [
    ('"ambient ai" OR "ambient agent" OR "ambient agents" in:name,description stars:>=20', "event-agents"),
    ('"proactive agent" OR "proactive ai" OR "always-on" ai in:name,description stars:>=30', "proactive-memory"),
    ('"full-duplex" OR "realtime voice" OR "streaming video" agent in:name,description stars:>=50', "sensing-streaming"),
    ('"computer use" OR "skydive" OR "screen overlay" voice in:name,description stars:>=30', "realtime-desktop"),
    ('"smart glasses" OR "wearable ai" OR "ai pendant" in:name,description stars:>=50', "wearables-hardware"),
    ('"ambient clinical" OR "meeting notes" local bot-free in:name,description stars:>=50', "vertical-ambient"),
]

HN_QUERIES: List[Tuple[str, str]] = [
    ("ambient AI", "realtime-desktop"),
    ("Skydive OpenAI", "realtime-desktop"),
    ("proactive AI agent", "proactive-memory"),
    ("ambient agent", "event-agents"),
    ("AI wearable privacy", "graveyard"),
]

ARXIV_QUERIES: List[Tuple[str, str]] = [
    ('(ti:"proactive agent" OR ti:"ambient ai" OR ti:"always-on" OR ti:"full-duplex") AND (abs:agent OR abs:assistant OR abs:multimodal)', "research-benchmarks"),
    ('(ti:"streaming video" OR ti:"computer use" OR ti:"continuous context") AND (abs:real-time OR abs:proactive)', "research-benchmarks"),
]


def http_get_text(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def gh_api_json(endpoint: str, params: Optional[Dict[str, str]] = None) -> Any:
    cmd = ["gh", "api", "-X", "GET", endpoint]
    for k, v in (params or {}).items():
        cmd.extend(["-f", f"{k}={v}"])
    out = subprocess.check_output(cmd, text=True, stderr=subprocess.PIPE, timeout=20)
    return json.loads(out)


def infer_category(title: str, desc: str, default_cat: str) -> str:
    blob = f"{title} {desc}".lower()
    if any(k in blob for k in ["shutdown", "backlash", "surveillance", "bricked", "privacy scandal", "acquired and discontinued"]):
        return "graveyard"
    if any(k in blob for k in ["activation probe", "safeguard", "privacy-first protocol", "human context protocol", "private ai"]):
        return "privacy-sovereignty"
    if any(k in blob for k in ["clinical scribe", "healthcare agent", "meeting note", "bot-free", "meeting assistant"]):
        return "vertical-ambient"
    if any(k in blob for k in ["glasses", "pendant", "wearable", "apple watch", "home automation"]):
        return "wearables-hardware"
    if any(k in blob for k in ["skydive", "computer use", "computer-use", "desktop agent", "browser for ai", "gui agent"]):
        return "realtime-desktop"
    if any(k in blob for k in ["webrtc", "full-duplex", "streaming video", "screenpipe", "time tracker", "screen history", "live api"]):
        return "sensing-streaming"
    if any(k in blob for k in ["proactive", "memory layer", "personal context", "always-on personal", "companion"]):
        return "proactive-memory"
    if any(k in blob for k in ["ambient agent", "agent inbox", "event-driven", "background agent"]):
        return "event-agents"
    return default_cat


def infer_local_first(desc: str, kind: str) -> str:
    if kind in {"paper", "article", "hn"}:
        return "n/a"
    d = (desc or "").lower()
    if any(k in d for k in ["local-first", "100% local", "all local", "fully locally", "self-host", "sqlite", "offline", "on-device", "privacy-first"]):
        return "yes"
    if any(k in d for k in ["cloud and local", "hybrid", "byok", "open-source"]):
        return "hybrid"
    return "hybrid"


def detect_red_flags(title: str, desc: str, archived: bool = False, stars: Optional[int] = None) -> List[str]:
    flags: List[str] = []
    blob = f"{title} {desc}".lower()
    if archived:
        flags.append("Archived repo (consider Graveyard category)")
    if any(k in blob for k in ["chat ui", "workflow builder", "no-code pipeline", "generic rag"]):
        flags.append("Borderline: may be generic chat UI or static workflow builder")
    if isinstance(stars, int) and stars < 50:
        flags.append(f"Early project ({stars}★ — verify signal quality)")
    return flags


def collect_seen_urls() -> Set[str]:
    seen: Set[str] = set()
    for path in (CATALOG_PATH, INBOX_PATH, REJECTED_PATH):
        data = load_json(path, {"items": []})
        for it in data.get("items") or []:
            for field in ("url", "secondary_url"):
                nu = normalize_url(str(it.get(field) or ""))
                if nu:
                    seen.add(nu)
    return seen


def fetch_github_candidates(days: int, per_query: int) -> Tuple[List[Dict[str, Any]], List[str]]:
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    candidates: List[Dict[str, Any]] = []
    errors: List[str] = []
    for query, default_cat in GITHUB_QUERIES:
        full_q = f"{query} pushed:>={since}"
        try:
            data = gh_api_json(
                "search/repositories",
                {"q": full_q, "sort": "stars", "order": "desc", "per_page": str(per_query)},
            )
            for r in data.get("items") or []:
                repo = r.get("full_name") or ""
                title = r.get("name") or repo
                desc = (r.get("description") or "").strip()
                archived = bool(r.get("archived"))
                stars = r.get("stargazers_count")
                lic = (r.get("license") or {}).get("spdx_id") or ""
                if lic == "NOASSERTION":
                    lic = "Custom"
                cat = "graveyard" if archived else infer_category(title, desc, default_cat)
                candidates.append(
                    sanitize_item(
                        {
                            "id": slugify(repo),
                            "title": title,
                            "repo": repo,
                            "url": r.get("html_url") or f"https://github.com/{repo}",
                            "secondary_url": (r.get("homepage") or "").strip(),
                            "secondary_label": "Site" if (r.get("homepage") or "").strip() else "",
                            "category": cat,
                            "kind": "github",
                            "summary": desc or "No GitHub description provided.",
                            "why_it_matters": "",
                            "local_first": infer_local_first(desc, "github"),
                            "license": lic,
                            "status": "archived" if archived else "active",
                            "stars": stars,
                            "source_type": "github",
                            "discovered_at": utc_today(),
                            "review_status": "pending",
                            "red_flags": detect_red_flags(title, desc, archived=archived, stars=stars),
                        },
                        keep_review_fields=True,
                    )
                )
        except Exception as exc:
            errors.append(f"GitHub query failed ({query}): {exc}")
    return candidates, errors


def fetch_hn_candidates(days: int, min_points: int) -> Tuple[List[Dict[str, Any]], List[str]]:
    since_ts = int((datetime.now(timezone.utc) - timedelta(days=days)).timestamp())
    candidates: List[Dict[str, Any]] = []
    errors: List[str] = []
    for query, default_cat in HN_QUERIES:
        qs = urllib.parse.urlencode(
            {
                "query": query,
                "tags": "story",
                "numericFilters": f"created_at_i>{since_ts},points>={min_points}",
                "hitsPerPage": "10",
            }
        )
        url = f"https://hn.algolia.com/api/v1/search_by_date?{qs}"
        try:
            data = json.loads(http_get_text(url))
            for hit in data.get("hits") or []:
                title = (hit.get("title") or "").strip()
                oid = str(hit.get("objectID") or "").strip()
                hn_url = f"https://news.ycombinator.com/item?id={oid}" if oid else ""
                story_url = (hit.get("url") or "").strip() or hn_url
                points = int(hit.get("points") or 0)
                comments = int(hit.get("num_comments") or 0)
                created = str(hit.get("created_at") or "")[:10] or utc_today()
                gh_repo = extract_github_repo(story_url)
                cat = infer_category(title, query, default_cat)
                candidates.append(
                    sanitize_item(
                        {
                            "id": slugify(f"hn-{oid}-{title[:32]}"),
                            "title": title,
                            "repo": gh_repo,
                            "url": story_url,
                            "secondary_url": hn_url if story_url != hn_url else "",
                            "secondary_label": f"HN ({points} pts)" if story_url != hn_url else "",
                            "category": cat,
                            "kind": "github" if gh_repo else "hn",
                            "summary": f"HN discussion ({points} pts, {comments} comments).",
                            "why_it_matters": "",
                            "local_first": infer_local_first(title, "github" if gh_repo else "hn"),
                            "status": "case-study" if cat in {"privacy-sovereignty", "graveyard"} else "active",
                            "metric_label": f"{points} pts / {comments} comments",
                            "source_type": "hn",
                            "discovered_at": created,
                            "review_status": "pending",
                            "red_flags": detect_red_flags(title, ""),
                        },
                        keep_review_fields=True,
                    )
                )
        except Exception as exc:
            errors.append(f"HN query failed ({query}): {exc}")
    return candidates, errors


def fetch_arxiv_candidates(days: int, max_results: int) -> Tuple[List[Dict[str, Any]], List[str]]:
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    candidates: List[Dict[str, Any]] = []
    errors: List[str] = []
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for idx, (query, default_cat) in enumerate(ARXIV_QUERIES):
        if idx > 0:
            time.sleep(3.5)
        qs = urllib.parse.urlencode(
            {
                "search_query": query,
                "start": "0",
                "max_results": str(max_results),
                "sortBy": "submittedDate",
                "sortOrder": "descending",
            }
        )
        url = f"https://export.arxiv.org/api/query?{qs}"
        try:
            xml_text = http_get_text(url, timeout=10)
            root = ET.fromstring(xml_text)
            for entry in root.findall("a:entry", ns):
                raw_id = (entry.findtext("a:id", "", ns) or "").strip()
                pub = (entry.findtext("a:published", "", ns) or "")[:10]
                if pub and pub < cutoff:
                    continue
                title = re.sub(r"\s+", " ", (entry.findtext("a:title", "", ns) or "").strip())
                summary = re.sub(r"\s+", " ", (entry.findtext("a:summary", "", ns) or "").strip())
                arxiv_id = raw_id.split("/abs/")[-1]
                arxiv_id_clean = re.sub(r"v\d+$", "", arxiv_id)
                clean_url = f"https://arxiv.org/abs/{arxiv_id_clean}" if arxiv_id_clean else raw_id
                cat = infer_category(title, summary, default_cat)
                candidates.append(
                    sanitize_item(
                        {
                            "id": slugify(f"arxiv-{arxiv_id_clean}"),
                            "title": title,
                            "url": clean_url,
                            "category": cat,
                            "kind": "paper",
                            "summary": summary[:280].rstrip() + ("…" if len(summary) > 280 else ""),
                            "why_it_matters": "",
                            "local_first": "n/a",
                            "status": "research",
                            "metric_label": f"arXiv:{arxiv_id_clean}",
                            "source_type": "arxiv",
                            "discovered_at": pub or utc_today(),
                            "review_status": "pending",
                            "red_flags": [],
                        },
                        keep_review_fields=True,
                    )
                )
        except Exception as exc:
            errors.append(f"arXiv query failed ({query}): {exc}")

    if not candidates:
        oa_qs = urllib.parse.urlencode(
            {
                "search": "ambient ai proactive agent full duplex always-on assistant",
                "filter": f"from_publication_date:{cutoff}",
                "per-page": str(max_results),
                "sort": "publication_date:desc",
            }
        )
        oa_url = f"https://api.openalex.org/works?{oa_qs}"
        try:
            oa_data = json.loads(http_get_text(oa_url, timeout=15))
            for work in oa_data.get("results") or []:
                title = (work.get("title") or "").strip()
                if not title:
                    continue
                pub = (work.get("publication_date") or utc_today())[:10]
                loc = work.get("primary_location") or {}
                landing = (loc.get("landing_page_url") or work.get("doi") or work.get("id") or "").strip()
                if not landing:
                    continue
                cat = infer_category(title, "", "research-benchmarks")
                arxiv_m = re.search(r"arxiv\.org/abs/([0-9]+\.[0-9]+)", landing)
                metric = f"arXiv:{arxiv_m.group(1)}" if arxiv_m else "Paper"
                candidates.append(
                    sanitize_item(
                        {
                            "id": slugify(f"paper-{title[:42]}"),
                            "title": title,
                            "url": landing,
                            "category": cat,
                            "kind": "paper",
                            "summary": title,
                            "why_it_matters": "",
                            "local_first": "n/a",
                            "status": "research",
                            "metric_label": metric,
                            "source_type": "openalex",
                            "discovered_at": pub,
                            "review_status": "pending",
                            "red_flags": [],
                        },
                        keep_review_fields=True,
                    )
                )
        except Exception as exc:
            errors.append(f"OpenAlex fallback failed: {exc}")
    return candidates, errors


def fetch_url_metadata(raw_url: str) -> Dict[str, Any]:
    url = raw_url.strip()
    repo = extract_github_repo(url)
    if repo:
        try:
            r = gh_api_json(f"repos/{repo}")
            desc = (r.get("description") or "").strip()
            archived = bool(r.get("archived"))
            stars = r.get("stargazers_count")
            lic = (r.get("license") or {}).get("spdx_id") or ""
            if lic == "NOASSERTION":
                lic = "Custom"
            cat = "graveyard" if archived else infer_category(r.get("name") or repo, desc, "event-agents")
            return sanitize_item(
                {
                    "id": slugify(repo),
                    "title": r.get("name") or repo,
                    "repo": repo,
                    "url": r.get("html_url") or url,
                    "secondary_url": (r.get("homepage") or "").strip(),
                    "secondary_label": "Site" if (r.get("homepage") or "").strip() else "",
                    "category": cat,
                    "kind": "github",
                    "summary": desc,
                    "local_first": infer_local_first(desc, "github"),
                    "license": lic,
                    "status": "archived" if archived else "active",
                    "stars": stars,
                    "source_type": "manual",
                    "discovered_at": utc_today(),
                    "review_status": "pending",
                    "red_flags": detect_red_flags(r.get("name") or repo, desc, archived=archived, stars=stars),
                },
                keep_review_fields=True,
            )
        except Exception:
            pass

    if "arxiv.org/abs/" in url:
        arxiv_id = re.sub(r"v\d+$", "", url.split("/abs/")[-1].strip("/"))
        try:
            xml_text = http_get_text(f"https://export.arxiv.org/api/query?id_list={urllib.parse.quote(arxiv_id)}", timeout=15)
            ns = {"a": "http://www.w3.org/2005/Atom"}
            root = ET.fromstring(xml_text)
            entry = root.find("a:entry", ns)
            if entry is not None:
                title = re.sub(r"\s+", " ", (entry.findtext("a:title", "", ns) or "").strip())
                summary = re.sub(r"\s+", " ", (entry.findtext("a:summary", "", ns) or "").strip())
                pub = (entry.findtext("a:published", "", ns) or "")[:10] or utc_today()
                return sanitize_item(
                    {
                        "id": slugify(f"arxiv-{arxiv_id}"),
                        "title": title,
                        "url": f"https://arxiv.org/abs/{arxiv_id}",
                        "category": infer_category(title, summary, "research-benchmarks"),
                        "kind": "paper",
                        "summary": summary[:320].rstrip() + ("…" if len(summary) > 320 else ""),
                        "local_first": "n/a",
                        "status": "research",
                        "metric_label": f"arXiv:{arxiv_id}",
                        "source_type": "manual",
                        "discovered_at": pub,
                        "review_status": "pending",
                    },
                    keep_review_fields=True,
                )
        except Exception:
            pass

    parsed = urllib.parse.urlparse(url)
    fallback_title = parsed.netloc + (parsed.path.rstrip("/") if parsed.path != "/" else "")
    return sanitize_item(
        {
            "id": slugify(fallback_title or "manual-url"),
            "title": fallback_title or url,
            "url": url,
            "category": "realtime-desktop",
            "kind": "hn" if "news.ycombinator.com" in parsed.netloc else "article",
            "summary": "",
            "local_first": "n/a",
            "status": "case-study",
            "source_type": "manual",
            "discovered_at": utc_today(),
            "review_status": "pending",
        },
        keep_review_fields=True,
    )


def _fetch_repo_stats(repo: str) -> Tuple[str, Optional[int], Optional[bool]]:
    try:
        r = gh_api_json(f"repos/{repo}")
        return repo, r.get("stargazers_count"), bool(r.get("archived"))
    except Exception:
        return repo, None, None


def refresh_github_stars(paths: List[Path]) -> int:
    updated = 0
    for p in paths:
        data = load_json(p, {"items": []})
        items = data.get("items") or []
        repo_map: Dict[str, List[Dict[str, Any]]] = {}
        for it in items:
            if p == INBOX_PATH and isinstance(it.get("stars"), int):
                continue
            repo = it.get("repo") or extract_github_repo(it.get("url") or "")
            if repo:
                repo_map.setdefault(repo, []).append(it)
        if not repo_map:
            continue

        changed = False
        with ThreadPoolExecutor(max_workers=8) as pool:
            for repo, new_stars, archived in pool.map(_fetch_repo_stats, list(repo_map.keys())):
                for it in repo_map[repo]:
                    if isinstance(new_stars, int) and it.get("stars") != new_stars:
                        it["stars"] = new_stars
                        changed = True
                        updated += 1
                    if archived and it.get("status") != "archived":
                        it["status"] = "archived"
                        changed = True
        if changed:
            data["updated_at"] = utc_today() if p == CATALOG_PATH else utc_now_iso()
            save_json_atomic(p, data)
    return updated


def run_collection(days: int = 14, per_query: int = 8, min_hn_points: int = 20, max_arxiv: int = 8, dry_run: bool = False) -> Dict[str, Any]:
    ensure_review_state_files()
    seen = collect_seen_urls()
    inbox = load_json(INBOX_PATH, {"schema_version": 1, "updated_at": utc_now_iso(), "items": []})

    raw_candidates: List[Dict[str, Any]] = []
    errors: List[str] = []

    gh_items, gh_errs = fetch_github_candidates(days=days, per_query=per_query)
    hn_items, hn_errs = fetch_hn_candidates(days=days, min_points=min_hn_points)
    ax_items, ax_errs = fetch_arxiv_candidates(days=days, max_results=max_arxiv)

    raw_candidates.extend(gh_items)
    raw_candidates.extend(hn_items)
    raw_candidates.extend(ax_items)
    errors.extend(gh_errs + hn_errs + ax_errs)

    added: List[Dict[str, Any]] = []
    filtered_excluded = 0
    skipped_seen = 0
    local_seen: Set[str] = set(seen)

    for cand in raw_candidates:
        nu = normalize_url(cand.get("url") or "")
        if not nu:
            continue
        if nu in local_seen:
            skipped_seen += 1
            continue
        excluded, _ = is_excluded_candidate(cand.get("repo") or "", cand.get("title") or "", cand.get("summary") or "")
        if excluded:
            filtered_excluded += 1
            continue
        local_seen.add(nu)
        added.append(cand)

    if not dry_run and added:
        inbox["items"] = added + (inbox.get("items") or [])
        inbox["updated_at"] = utc_now_iso()
        save_json_atomic(INBOX_PATH, inbox)

    summary = {
        "timestamp": utc_now_iso(),
        "dry_run": dry_run,
        "days": days,
        "fetched_total": len(raw_candidates),
        "added_to_inbox": len(added),
        "skipped_seen": skipped_seen,
        "filtered_excluded": filtered_excluded,
        "errors": errors,
        "added_titles": [a["title"] for a in added[:15]],
    }

    if not dry_run:
        with RUNS_LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(summary, ensure_ascii=False) + "\n")

    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Weekday Ambient AI collector for the human review inbox.")
    parser.add_argument("--days", type=int, default=14, help="Lookback window in days (default: 14).")
    parser.add_argument("--per-query", type=int, default=6, help="Max GitHub results per query.")
    parser.add_argument("--min-hn-points", type=int, default=20, help="Minimum HN points.")
    parser.add_argument("--max-arxiv", type=int, default=6, help="Max arXiv papers per query.")
    parser.add_argument("--refresh-stars", action="store_true", help="Also refresh live GitHub stars on existing items.")
    parser.add_argument("--dry-run", action="store_true", help="Do not modify inbox.json or runs.jsonl.")
    args = parser.parse_args()

    result = run_collection(
        days=args.days,
        per_query=args.per_query,
        min_hn_points=args.min_hn_points,
        max_arxiv=args.max_arxiv,
        dry_run=args.dry_run,
    )
    if args.refresh_stars and not args.dry_run:
        result["stars_refreshed"] = refresh_github_stars([CATALOG_PATH, INBOX_PATH])

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
