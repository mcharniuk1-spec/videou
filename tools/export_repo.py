#!/usr/bin/env python3
"""Export the public, text-only part of Video Operations into the videou repo.

Copies code, docs, prompts, metadata and datasets. Skips media, raw yt-dlp
dumps, virtualenvs, backups and secrets. Rewrites private absolute paths.
Usage: python3 export_repo.py <dest_repo_dir>
"""
import os, re, shutil, sys, json, fnmatch

SRC = "/Volumes/MAXITO/Video Operations"
DEST = sys.argv[1]
MAX_BYTES = 25 * 1024 * 1024

# (source subpath, dest subpath)
ROOTS = [
    ("research/football100", "football100"),
    ("research/video_build", "research/video_build"),
    ("research", "research"),            # top-level research files + small dirs
    ("catalog", "video-operations/catalog"),
    ("runs", "video-operations/runs"),
    ("verification", "video-operations/verification"),
    ("reference", "video-operations/reference"),
    ("transcripts", "video-operations/transcripts"),
]
ROOT_FILES = ["README.md", "CLAUDE.md", "workflow.md", "editors-and-motion.md",
              "fal-parameters.md", "fal-routing.md", "skills-audit.md"]

EXT = {".md", ".py", ".json", ".jsonl", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".csv",
       ".txt", ".srt", ".vtt", ".sh", ".html", ".css", ".svg", ".yml", ".yaml",
       ".sqlite", ".db", ".xlsx", ".toml", ".log", ".tsv"}
SKIP_DIRS = {"node_modules", ".git", "__pycache__", "kvenv", "venv", ".venv", "frames",
             "sheets", "scratch", "cand", "media", "upload", "upload_v3", "upload_v4",
             "upload_v5", "upload_v7", "upload_copies", "upload_full", "dl", ".cache",
             "dist", "build", "out_pass1", "stage_pass1", "stage_prev_dark", ".remotion"}
SKIP_GLOBS = ["*.info.json", "*.bak", "*.bak_*", "*.orig", "*_backup.py", "*.pyc",
              "utube.yml", "*.env", ".env*", "*cookie*", "*credential*", "*secret*",
              "*token*.json", "client_secret*", ".DS_Store", "package-lock.json"]
# research/ top level: only copy these subdirs (others are handled as roots or skipped)
RESEARCH_SUBDIRS = {"analysis", "batches", "subs"}

PATH_RE = [
    (re.compile(r"/Volumes/MAXITO/Video Operations"), "<VIDEO_OPS>"),
    (re.compile(r"/Volumes/MAXITO"), "<MAXITO>"),
    (re.compile(re.escape(os.path.expanduser("~"))), "~"),
    (re.compile(r"/private/tmp/claude-\d+/[^\s\"']*"), "<TMP>"),
    (re.compile(re.escape(os.environ.get("OWNER_EMAIL", "owner@example.invalid"))), "<owner-email>"),
    (re.compile(os.environ.get("HOME_IP_RE", r"(?!x)x")), "<home-ip>"),
]
TEXT_EXT = EXT - {".sqlite", ".db", ".xlsx"}

stats = {"files": 0, "bytes": 0, "skipped_big": []}


def skip(path, name):
    return any(fnmatch.fnmatch(name.lower(), g.lower()) for g in SKIP_GLOBS)


def copy_file(src, dst):
    ext = os.path.splitext(src)[1].lower()
    if ext not in EXT or skip(src, os.path.basename(src)):
        return
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        stats["skipped_big"].append((src.replace(SRC, ""), size))
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if ext in TEXT_EXT:
        try:
            data = open(src, encoding="utf-8").read()
        except UnicodeDecodeError:
            return
        if "googlevideo.com" in data or "videoplayback?expire" in data:
            stats.setdefault("skipped_signed", []).append(src.replace(SRC, ""))
            return
        for rx, rep in PATH_RE:
            data = rx.sub(rep, data)
        open(dst, "w", encoding="utf-8").write(data)
    else:
        shutil.copy2(src, dst)
    stats["files"] += 1
    stats["bytes"] += os.path.getsize(dst)


def walk(src_root, dst_root, top_only_research=False):
    for dirpath, dirnames, filenames in os.walk(src_root):
        rel = os.path.relpath(dirpath, src_root)
        if top_only_research:
            if rel == ".":
                dirnames[:] = [d for d in dirnames if d in RESEARCH_SUBDIRS]
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith("bak")
                       and not d.startswith("FINAL_100_v") and d != "image-queue"]
        for f in filenames:
            copy_file(os.path.join(dirpath, f), os.path.join(dst_root, rel, f))


AGENT_DIR = os.path.expanduser(os.environ.get("AGENT_DIR", "~/.claude/projects/-Volumes-MAXITO-Video-Operations"))


def export_agent_records():
    """Workflow scripts, a run index and the agent memory notes (no transcripts)."""
    import glob
    for js in glob.glob(os.path.join(AGENT_DIR, "*/workflows/scripts/*.js")):
        copy_file(js, os.path.join(DEST, "agents/workflows/scripts", os.path.basename(js)))
    runs = []
    for wf in sorted(glob.glob(os.path.join(AGENT_DIR, "*/workflows/wf_*.json"))):
        try:
            d = json.load(open(wf))
        except Exception:
            continue
        meta = re.search(r"description:\s*'([^']*)'", d.get("script") or "")
        runs.append({"run_id": d.get("runId"), "name": d.get("workflowName"),
                     "description": meta.group(1) if meta else "",
                     "started": d.get("startTime") or d.get("timestamp"), "status": d.get("status"),
                     "agents": d.get("agentCount"), "duration_min": round((d.get("durationMs") or 0) / 60000, 1),
                     "tokens": d.get("totalTokens"), "tool_calls": d.get("totalToolCalls"),
                     "phases": [ph.get("title") for ph in (d.get("phases") or []) if isinstance(ph, dict)],
                     "summary": (d.get("summary") or "")[:1500]})
    txt = json.dumps(runs, indent=1, ensure_ascii=False)
    for rx, rep in PATH_RE:
        txt = rx.sub(rep, txt)
    os.makedirs(os.path.join(DEST, "agents/workflows"), exist_ok=True)
    open(os.path.join(DEST, "agents/workflows/runs_index.json"), "w").write(txt)
    for m in glob.glob(os.path.join(AGENT_DIR, "memory/*.md")):
        copy_file(m, os.path.join(DEST, "agents/memory", os.path.basename(m)))
    print("workflow runs indexed:", len(runs))


def main():
    export_agent_records()
    for f in ROOT_FILES:
        copy_file(os.path.join(SRC, f), os.path.join(DEST, "video-operations", f))
    for s, d in ROOTS:
        walk(os.path.join(SRC, s), os.path.join(DEST, d), top_only_research=(s == "research"))
    print(json.dumps({"files": stats["files"], "MB": round(stats["bytes"] / 1e6, 1),
                      "skipped_big": stats["skipped_big"], "skipped_signed": len(stats.get("skipped_signed", []))}, indent=1))


main()
