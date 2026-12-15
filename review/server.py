#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
REVIEW_DIR = Path(__file__).resolve().parent
INDEX_HTML_PATH = REVIEW_DIR / "index.html"

sys.path.insert(0, str(SCRIPTS_DIR))
from collect import fetch_url_metadata, run_collection  # noqa: E402
from render_readme import render_readme_text, render_to_disk  # noqa: E402
from schema import (  # noqa: E402
    CATALOG_PATH,
    CATEGORIES,
    INBOX_PATH,
    README_PATH,
    REJECTED_PATH,
    RUNS_LOG_PATH,
    STAGES,
    ensure_review_state_files,
    load_json,
    normalize_url,
    sanitize_item,
    save_json_atomic,
    utc_now_iso,
    utc_today,
)

STATE_LOCK = threading.Lock()
GITHUB_ORG_REPO = "rawmemory/awesome-ambient-ai"
REPO_DESCRIPTION = "A strictly curated, human-reviewed catalog of Ambient AI: continuous sensing, personal memory, proactive triggers, real-time desktop & background agents, wearables, privacy safeguards, and honest post-mortems."


def run_cmd(cmd: List[str], *, cwd: Path = REPO_ROOT, timeout: int = 30) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def get_git_status() -> Dict[str, Any]:
    rc_sym, branch, _ = run_cmd(["git", "symbolic-ref", "--short", "HEAD"])
    if rc_sym != 0 or not branch:
        _, branch, _ = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"])
    if not branch or branch == "HEAD":
        branch = "main"
    rc_remote, remote_url, _ = run_cmd(["git", "remote", "get-url", "origin"])
    _, porcelain, _ = run_cmd(["git", "status", "--porcelain"])
    rc_head, last_commit, _ = run_cmd(["git", "log", "-1", "--format=%h %s (%ci)"])
    changed_files = [line[3:].strip() for line in porcelain.splitlines() if line.strip()]
    return {
        "branch": branch or "main",
        "remote_configured": rc_remote == 0 and bool(remote_url),
        "remote_url": remote_url if rc_remote == 0 else "",
        "target_repo": GITHUB_ORG_REPO,
        "dirty": bool(changed_files),
        "changed_files": changed_files,
        "last_commit": last_commit if rc_head == 0 else "No commits yet",
    }


def load_runs(limit: int = 15) -> List[Dict[str, Any]]:
    if not RUNS_LOG_PATH.exists():
        return []
    lines = [ln.strip() for ln in RUNS_LOG_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    parsed: List[Dict[str, Any]] = []
    for ln in reversed(lines[-limit:]):
        try:
            parsed.append(json.loads(ln))
        except json.JSONDecodeError:
            continue
    return parsed


def build_state_payload() -> Dict[str, Any]:
    ensure_review_state_files()
    inbox = load_json(INBOX_PATH, {"schema_version": 1, "items": []})
    catalog = load_json(CATALOG_PATH, {"schema_version": 1, "items": []})
    rejected = load_json(REJECTED_PATH, {"schema_version": 1, "items": []})

    inbox_items = inbox.get("items") or []
    catalog_items = catalog.get("items") or []
    rejected_items = rejected.get("items") or []

    pending_count = sum(1 for i in inbox_items if (i.get("review_status") or "pending") == "pending")
    approved_count = sum(1 for i in inbox_items if i.get("review_status") == "approved")

    return {
        "repo": GITHUB_ORG_REPO,
        "categories": CATEGORIES,
        "stages": STAGES,
        "inbox": inbox_items,
        "catalog": catalog_items,
        "rejected": rejected_items,
        "runs": load_runs(),
        "git": get_git_status(),
        "stats": {
            "pending": pending_count,
            "approved": approved_count,
            "published": len(catalog_items),
            "rejected": len(rejected_items),
        },
    }


def apply_decision(item_ids: List[str], action: str, reason: str = "") -> Dict[str, Any]:
    ensure_review_state_files()
    id_set = set(item_ids)
    inbox = load_json(INBOX_PATH, {"schema_version": 1, "items": []})
    rejected = load_json(REJECTED_PATH, {"schema_version": 1, "items": []})
    inbox_items = inbox.get("items") or []
    rejected_items = rejected.get("items") or []

    changed = 0
    if action in {"approve", "pending"}:
        target_status = "approved" if action == "approve" else "pending"
        for it in inbox_items:
            if it.get("id") in id_set:
                it["review_status"] = target_status
                changed += 1
        inbox["items"] = inbox_items
        inbox["updated_at"] = utc_now_iso()
        save_json_atomic(INBOX_PATH, inbox)
    elif action == "reject":
        remaining: List[Dict[str, Any]] = []
        existing_rej_urls = {normalize_url(str(r.get("url") or "")) for r in rejected_items}
        for it in inbox_items:
            if it.get("id") in id_set:
                changed += 1
                nu = normalize_url(str(it.get("url") or ""))
                if nu not in existing_rej_urls:
                    entry = dict(it)
                    entry["review_status"] = "rejected"
                    entry["rejected_at"] = utc_now_iso()
                    entry["rejection_reason"] = reason.strip() or "Rejected during human review"
                    rejected_items.insert(0, entry)
                    existing_rej_urls.add(nu)
            else:
                remaining.append(it)
        inbox["items"] = remaining
        inbox["updated_at"] = utc_now_iso()
        rejected["items"] = rejected_items
        rejected["updated_at"] = utc_now_iso()
        save_json_atomic(INBOX_PATH, inbox)
        save_json_atomic(REJECTED_PATH, rejected)
    else:
        raise ValueError(f"Unsupported action: {action}")

    return {"changed": changed, "state": build_state_payload()}


def update_inbox_item(payload: Dict[str, Any]) -> Dict[str, Any]:
    ensure_review_state_files()
    item_id = str(payload.get("id") or "").strip()
    if not item_id:
        raise ValueError("Missing item id")
    inbox = load_json(INBOX_PATH, {"schema_version": 1, "items": []})
    items = inbox.get("items") or []
    found = False
    for idx, it in enumerate(items):
        if it.get("id") == item_id:
            merged = dict(it)
            editable = [
                "title",
                "url",
                "secondary_url",
                "secondary_label",
                "category",
                "stages",
                "kind",
                "summary",
                "why_it_matters",
                "channels",
                "local_first",
                "storage",
                "license",
                "status",
                "metric_label",
                "reviewer_note",
                "review_status",
            ]
            for k in editable:
                if k in payload:
                    merged[k] = payload[k]
            if "stars" in payload:
                merged["stars"] = payload["stars"]
            items[idx] = sanitize_item(merged, keep_review_fields=True)
            found = True
            break
    if not found:
        raise KeyError(f"Inbox item not found: {item_id}")
    inbox["items"] = items
    inbox["updated_at"] = utc_now_iso()
    save_json_atomic(INBOX_PATH, inbox)
    return {"ok": True, "state": build_state_payload()}


def update_catalog_item(payload: Dict[str, Any]) -> Dict[str, Any]:
    ensure_review_state_files()
    item_id = str(payload.get("id") or "").strip()
    if not item_id:
        raise ValueError("Missing item id")
    catalog = load_json(CATALOG_PATH, {"schema_version": 1, "items": []})
    items = catalog.get("items") or []
    found = False
    for idx, it in enumerate(items):
        if it.get("id") == item_id:
            merged = dict(it)
            editable = [
                "title",
                "url",
                "secondary_url",
                "secondary_label",
                "category",
                "stages",
                "kind",
                "summary",
                "why_it_matters",
                "channels",
                "local_first",
                "storage",
                "license",
                "status",
                "metric_label",
            ]
            for k in editable:
                if k in payload:
                    merged[k] = payload[k]
            if "stars" in payload:
                merged["stars"] = payload["stars"]
            items[idx] = sanitize_item(merged, keep_review_fields=False)
            found = True
            break
    if not found:
        raise KeyError(f"Catalog item not found: {item_id}")
    catalog["items"] = items
    catalog["updated_at"] = utc_today()
    save_json_atomic(CATALOG_PATH, catalog)
    render_to_disk()
    return {"ok": True, "state": build_state_payload()}


def restore_rejected_item(item_id: str) -> Dict[str, Any]:
    ensure_review_state_files()
    inbox = load_json(INBOX_PATH, {"schema_version": 1, "items": []})
    rejected = load_json(REJECTED_PATH, {"schema_version": 1, "items": []})
    rej_items = rejected.get("items") or []
    remaining: List[Dict[str, Any]] = []
    restored = None
    for it in rej_items:
        if it.get("id") == item_id and restored is None:
            restored = sanitize_item({**it, "review_status": "pending"}, keep_review_fields=True)
        else:
            remaining.append(it)
    if restored is None:
        raise KeyError(f"Rejected item not found: {item_id}")
    inbox["items"] = [restored] + (inbox.get("items") or [])
    inbox["updated_at"] = utc_now_iso()
    rejected["items"] = remaining
    rejected["updated_at"] = utc_now_iso()
    save_json_atomic(INBOX_PATH, inbox)
    save_json_atomic(REJECTED_PATH, rejected)
    return {"ok": True, "state": build_state_payload()}


def remove_published_item(item_id: str, return_to_inbox: bool = True) -> Dict[str, Any]:
    ensure_review_state_files()
    catalog = load_json(CATALOG_PATH, {"schema_version": 1, "items": []})
    inbox = load_json(INBOX_PATH, {"schema_version": 1, "items": []})
    cat_items = catalog.get("items") or []
    remaining: List[Dict[str, Any]] = []
    removed = None
    for it in cat_items:
        if it.get("id") == item_id and removed is None:
            removed = it
        else:
            remaining.append(it)
    if removed is None:
        raise KeyError(f"Catalog item not found: {item_id}")
    catalog["items"] = remaining
    catalog["updated_at"] = utc_today()
    save_json_atomic(CATALOG_PATH, catalog)
    render_to_disk()

    if return_to_inbox:
        re_item = sanitize_item({**removed, "review_status": "pending"}, keep_review_fields=True)
        inbox["items"] = [re_item] + (inbox.get("items") or [])
        inbox["updated_at"] = utc_now_iso()
        save_json_atomic(INBOX_PATH, inbox)
    return {"ok": True, "state": build_state_payload()}


def quick_add_url(raw_url: str, category: str = "") -> Dict[str, Any]:
    ensure_review_state_files()
    nu = normalize_url(raw_url)
    if not nu:
        raise ValueError("Please enter a valid URL")

    for label, path in (("published catalog", CATALOG_PATH), ("review inbox", INBOX_PATH)):
        data = load_json(path, {"items": []})
        for it in data.get("items") or []:
            if normalize_url(str(it.get("url") or "")) == nu:
                raise ValueError(f"URL already exists in {label}: {it.get('title')}")

    item = fetch_url_metadata(raw_url)
    if category:
        item["category"] = category
        item = sanitize_item(item, keep_review_fields=True)

    inbox = load_json(INBOX_PATH, {"schema_version": 1, "items": []})
    inbox["items"] = [item] + (inbox.get("items") or [])
    inbox["updated_at"] = utc_now_iso()
    save_json_atomic(INBOX_PATH, inbox)
    return {"added": item, "state": build_state_payload()}


def preview_publish_readme() -> Dict[str, Any]:
    ensure_review_state_files()
    inbox = load_json(INBOX_PATH, {"schema_version": 1, "items": []})
    catalog = load_json(CATALOG_PATH, {"schema_version": 1, "items": []})
    approved = [i for i in (inbox.get("items") or []) if i.get("review_status") == "approved"]

    merged_items = list(catalog.get("items") or [])
    seen = {normalize_url(str(i.get("url") or "")) for i in merged_items}
    new_count = 0
    for it in approved:
        nu = normalize_url(str(it.get("url") or ""))
        if nu and nu in seen:
            continue
        clean = sanitize_item({**it, "published_at": utc_today()}, keep_review_fields=False)
        merged_items.append(clean)
        if nu:
            seen.add(nu)
        new_count += 1

    preview_catalog = {
        "schema_version": 1,
        "repo": GITHUB_ORG_REPO,
        "updated_at": utc_today(),
        "items": merged_items,
    }
    return {
        "approved_count": new_count,
        "projected_total": len(merged_items),
        "readme_markdown": render_readme_text(preview_catalog),
    }


def batch_publish_approved() -> Dict[str, Any]:
    ensure_review_state_files()
    inbox = load_json(INBOX_PATH, {"schema_version": 1, "items": []})
    catalog = load_json(CATALOG_PATH, {"schema_version": 1, "items": []})

    inbox_items = inbox.get("items") or []
    cat_items = catalog.get("items") or []
    seen_urls = {normalize_url(str(i.get("url") or "")) for i in cat_items}

    remaining_inbox: List[Dict[str, Any]] = []
    published_now: List[Dict[str, Any]] = []

    for it in inbox_items:
        if it.get("review_status") == "approved":
            nu = normalize_url(str(it.get("url") or ""))
            if not nu or nu not in seen_urls:
                clean = sanitize_item({**it, "published_at": utc_today()}, keep_review_fields=False)
                cat_items.append(clean)
                published_now.append(clean)
                if nu:
                    seen_urls.add(nu)
        else:
            remaining_inbox.append(it)

    catalog["repo"] = GITHUB_ORG_REPO
    catalog["updated_at"] = utc_today()
    catalog["items"] = cat_items
    inbox["items"] = remaining_inbox
    inbox["updated_at"] = utc_now_iso()

    save_json_atomic(CATALOG_PATH, catalog)
    save_json_atomic(INBOX_PATH, inbox)
    readme_text = render_to_disk()

    return {
        "published_count": len(published_now),
        "total_catalog": len(cat_items),
        "readme_chars": len(readme_text),
        "state": build_state_payload(),
    }


def git_commit_and_push(commit_message: str = "", create_remote_if_missing: bool = False) -> Dict[str, Any]:
    catalog = load_json(CATALOG_PATH, {"items": []})
    count = len(catalog.get("items") or [])
    msg = commit_message.strip() or f"chore(catalog): update awesome-ambient-ai ({count} reviewed entries, {utc_today()})"

    # Ensure README.md matches catalog.json before committing
    render_to_disk()

    rc, _, err = run_cmd(["git", "add", "README.md", "README.zh-CN.md", "assets", "data/catalog.json", "CONTRIBUTING.md", "LICENSE", ".gitignore", "scripts", "review", "tests"])
    if rc != 0:
        raise RuntimeError(f"git add failed: {err}")

    rc_diff, _, _ = run_cmd(["git", "diff", "--cached", "--quiet"])
    committed = False
    if rc_diff != 0:
        rc_c, out_c, err_c = run_cmd(["git", "commit", "-m", msg])
        if rc_c != 0:
            raise RuntimeError(f"git commit failed: {err_c or out_c}")
        committed = True

    git_info = get_git_status()
    created_remote = False
    if not git_info["remote_configured"]:
        if not create_remote_if_missing:
            return {
                "committed": committed,
                "pushed": False,
                "needs_remote_creation": True,
                "message": f"Committed locally, but GitHub remote '{GITHUB_ORG_REPO}' is not created yet.",
                "state": build_state_payload(),
            }
        rc_gh, out_gh, err_gh = run_cmd(
            [
                "gh",
                "repo",
                "create",
                GITHUB_ORG_REPO,
                "--public",
                "--source=.",
                "--remote=origin",
                f"--description={REPO_DESCRIPTION}",
                "--push",
            ],
            timeout=60,
        )
        if rc_gh != 0:
            raise RuntimeError(f"gh repo create failed: {err_gh or out_gh}")
        created_remote = True
        return {
            "committed": committed,
            "pushed": True,
            "created_remote": created_remote,
            "repo_url": f"https://github.com/{GITHUB_ORG_REPO}",
            "state": build_state_payload(),
        }

    rc_p, out_p, err_p = run_cmd(["git", "push", "-u", "origin", git_info["branch"]], timeout=60)
    if rc_p != 0:
        raise RuntimeError(f"git push failed: {err_p or out_p}")

    return {
        "committed": committed,
        "pushed": True,
        "created_remote": created_remote,
        "repo_url": f"https://github.com/{GITHUB_ORG_REPO}",
        "state": build_state_payload(),
    }


class ReviewHandler(BaseHTTPRequestHandler):
    server_version = "AwesomeAmbientAIReview/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        return  # Keep stdout clean

    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            return {}
        if length > 2 * 1024 * 1024:
            raise ValueError("Request body too large")
        raw = self.rfile.read(length).decode("utf-8")
        parsed = json.loads(raw) if raw.strip() else {}
        if not isinstance(parsed, dict):
            raise ValueError("JSON body must be an object")
        return parsed

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in {"/", "/index.html"}:
            if not INDEX_HTML_PATH.exists():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "index.html missing"})
                return
            html = INDEX_HTML_PATH.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(html)
            return

        if path == "/api/state":
            with STATE_LOCK:
                self._send_json(HTTPStatus.OK, build_state_payload())
            return

        if path == "/api/preview-readme":
            with STATE_LOCK:
                self._send_json(HTTPStatus.OK, preview_publish_readme())
            return

        if path == "/assets/ambient-loop-board.svg":
            svg_path = REPO_ROOT / "assets" / "ambient-loop-board.svg"
            if not svg_path.exists():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "SVG board not generated yet"})
                return
            data = svg_path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            body = self._read_json_body()
            with STATE_LOCK:
                if path == "/api/inbox/decision":
                    res = apply_decision([str(body.get("id") or "")], str(body.get("action") or ""), str(body.get("reason") or ""))
                    self._send_json(HTTPStatus.OK, res)
                    return
                if path == "/api/inbox/bulk":
                    ids = [str(x) for x in (body.get("ids") or []) if str(x)]
                    res = apply_decision(ids, str(body.get("action") or ""), str(body.get("reason") or ""))
                    self._send_json(HTTPStatus.OK, res)
                    return
                if path == "/api/inbox/update":
                    res = update_inbox_item(body)
                    self._send_json(HTTPStatus.OK, res)
                    return
                if path == "/api/catalog/update":
                    res = update_catalog_item(body)
                    self._send_json(HTTPStatus.OK, res)
                    return
                if path == "/api/rejected/restore":
                    res = restore_rejected_item(str(body.get("id") or ""))
                    self._send_json(HTTPStatus.OK, res)
                    return
                if path == "/api/catalog/remove":
                    res = remove_published_item(str(body.get("id") or ""), bool(body.get("return_to_inbox", True)))
                    self._send_json(HTTPStatus.OK, res)
                    return
                if path == "/api/quick-add":
                    res = quick_add_url(str(body.get("url") or ""), str(body.get("category") or ""))
                    self._send_json(HTTPStatus.OK, res)
                    return
                if path == "/api/collect":
                    days = max(1, min(90, int(body.get("days") or 14)))
                    summary = run_collection(days=days)
                    self._send_json(HTTPStatus.OK, {"summary": summary, "state": build_state_payload()})
                    return
                if path == "/api/publish":
                    res = batch_publish_approved()
                    self._send_json(HTTPStatus.OK, res)
                    return
                if path == "/api/git/push":
                    res = git_commit_and_push(
                        commit_message=str(body.get("commit_message") or ""),
                        create_remote_if_missing=bool(body.get("create_remote_if_missing", False)),
                    )
                    self._send_json(HTTPStatus.OK, res)
                    return
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
        except KeyError as exc:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception as exc:
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})


def main() -> int:
    parser = argparse.ArgumentParser(description="Local Review Workbench for rawmemory/awesome-ambient-ai")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8792, help="Bind port (default: 8792)")
    args = parser.parse_args()

    ensure_review_state_files()
    server = ThreadingHTTPServer((args.host, args.port), ReviewHandler)
    print(f"Awesome Ambient AI Review Workbench running at http://{args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
