#!/usr/bin/env python3
"""Reconcile the legacy story and publication records without accessing Studio."""

import argparse
import csv
import json
import re
import subprocess
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
STORY_IDS = tuple(f"{number:03d}" for number in range(1, 101))
SHORT_ID = re.compile(r"[A-Za-z0-9_-]{11}\Z")
SERIAL_PREFIX = re.compile(r"(\d{3})(?:_|$)")
FRAME_NAME = re.compile(r"f\d+\.png\Z")
LOCAL_EDITIONS = (
    ("v1 cut-edit", "published.json", "upload", "metadata_v2", "FINAL_100/covers"),
    ("v4", "published_v4.json", "upload_v4", "metadata_v3", "poster3"),
    ("v7 footage", "published_v7.json", "upload_v7", "metadata_v7", "v7/cover"),
    ("v9 cartoon short ~27s", "published_v9.json", None, "v9/publish", "v9/art/exports/thumb"),
    ("v9 full + inserts ~45s", "published_v9_full.json", None, None, "v9/art/exports/thumb"),
)
FINAL_DIRS = (
    "FINAL_100/videos", "FINAL_100_v2/videos", "FINAL_100_v3/videos",
    "FINAL_100_v4/videos", "FINAL_100_v5/videos", "FINAL_100_v7/videos",
    "v9/art/exports/master", "v9/art/exports/short", "v9/art/exports/full", "v9/art/exports/reels",
)
STUDIO_FIELDS = (
    "visibility", "publish_date", "duration_s", "title", "description", "hashtags", "tags", "thumbnail",
    "views", "viewed_pct", "swiped_away_pct", "average_viewed_pct", "retention_drop_points",
    "likes", "comments", "subscribers_gained", "restrictions", "copyright_claims",
)
EDITORIAL_GROUPS = (
    ("same_story", ("093", "095"), "Same source, return fixture and transfer fee. Merge into one researched story."),
    ("shared_story_beat", ("009", "010"), "Same Al-Hilal exit appears in both. The replacement angle and ambassador deal angle differ."),
    ("shared_story_beat", ("013", "087"), "FIFA election facts overlap. Figo candidacy and Klopp's comments differ."),
    ("shared_story_beat", ("014", "058"), "Both tell the result and scorers from the same Clásico. Figo prediction and Mbappé performance are separate angles."),
    ("shared_story_beat", ("019", "029"), "Both use the same award result and winner total. Dembélé ranking and Kane reaction differ."),
    ("shared_story_beat", ("030", "067"), "Both cite the same ESPN ranking. Kane's finals and ESPN's Yamal ranking differ."),
    ("shared_story_beat", ("031", "074"), "Both use Parker's appointment and the 3–3 Cardiff comeback. One should avoid retelling the other."),
    ("shared_story_beat", ("043", "047"), "Japan red-card aftermath and subsequent Singapore fixture overlap. Raphinha and Vinícius angles differ."),
    ("shared_story_beat", ("044", "046"), "Same Palace managerial turnover. Combine or distinguish Frank's appointment from Sage's dismissal."),
    ("shared_story_beat", ("047", "062"), "Same Singapore international window and Madrid form. Hat-trick and preparation admission differ."),
    ("shared_story_beat", ("049", "098"), "Same Southampton league sanction. Eckert's extension and the promotion response differ."),
    ("shared_story_beat", ("052", "087"), "Same claim about Klopp coaching Germany. Match result and FIFA criticism differ."),
)


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def load(relative_path):
    with (ROOT / relative_path).open(encoding="utf-8") as source:
        return json.load(source, object_pairs_hook=unique_object)


def local_file(relative_path):
    if relative_path and (ROOT / relative_path).is_file() and (ROOT / relative_path).stat().st_size:
        return str(relative_path)
    return None


def index_media(directory):
    index = {}
    for path in sorted((ROOT / directory).glob("*.mp4")):
        match = SERIAL_PREFIX.match(path.stem)
        if not match or match[1] not in STORY_IDS or path.stat().st_size == 0:
            raise ValueError(f"Invalid media name, ID, or size: {path}")
        serial = match[1]
        if serial in index:
            raise ValueError(f"Multiple files for {serial} under {directory}")
        index[serial] = str(path.relative_to(ROOT))
    return index


def inspect_sequences(directory, number):
    frames_by_shot = Counter()
    root = ROOT / directory / number
    if not root.is_dir():
        return None
    for frame in root.rglob("*.png"):
        if FRAME_NAME.fullmatch(frame.name):
            frames_by_shot[str(frame.parent.relative_to(root))] += 1
    return {
        "folder": str(root.relative_to(ROOT)),
        "character_sheet": local_file(f"{directory}/{number}/_sheet.png"),
        "storyboard": local_file(f"{directory}/{number}/storyboard.md"),
        "shot_count": len(frames_by_shot),
        "frame_count": sum(frames_by_shot.values()),
        "frames_by_shot": dict(sorted(frames_by_shot.items())),
    }


def probe(relative_path):
    process = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,codec_name,pix_fmt,width,height,r_frame_rate,sample_rate,channels,nb_frames:format=duration",
         "-of", "json", str(ROOT / relative_path)], capture_output=True, text=True, check=True, timeout=30,
    )
    return json.loads(process.stdout, object_pairs_hook=unique_object)


def parse_metadata(relative_path):
    if not relative_path:
        return {}
    if relative_path.endswith(".json"):
        source = load(relative_path)
    else:
        source = {}
        content = (ROOT / relative_path).read_text(encoding="utf-8")
        blocks = re.split(r"(?m)^(TITLE|DESCRIPTION|TAGS):[ \t]*\n", content)[1:]
        for block, value in zip(blocks[::2], blocks[1::2], strict=True):
            source[block.lower()] = value.strip()
        if set(source) != {"title", "description", "tags"}:
            raise ValueError(f"Incomplete publication metadata: {relative_path}")
    description = source.get("description")
    if isinstance(source.get("tags"), str):
        source["tags"] = [tag.strip() for tag in source["tags"].split(",") if tag.strip()]
    return {
        "title": source.get("title"), "description": description,
        "hashtags": source.get("hashtags") or re.findall(r"#[\w]+", description or ""),
        "tags": source.get("tags", []),
    }


def edition_rows(index, scripts):
    reconciliations = load("v10/audit/studio_reconciliations.json")
    rows = []
    all_ids = set()
    for edition, ledger, media_dir, meta_dir, cover_dir in LOCAL_EDITIONS:
        source_path = f"publish/{ledger}"
        source = load(source_path)
        for number, result in sorted(source.items()):
            if number not in scripts:
                raise ValueError(f"Unknown story {number} in {source_path}")
            if isinstance(result, str):
                reported = result
                upload_id = reported.rsplit("/", 1)[-1]
                local_date = None
                local_visibility = None
                local_checks = None
                upload_file = local_file(f"publish/{media_dir}/{number}.mp4")
            else:
                reported = result["id"]
                upload_id = reported
                local_date = result.get("date")
                local_visibility = result.get("visibility")
                local_checks = result.get("checks")
                upload_file = local_file(result.get("file"))
            if SHORT_ID.fullmatch(upload_id):
                if upload_id in all_ids:
                    raise ValueError(f"Duplicate YouTube ID: {upload_id}")
                all_ids.add(upload_id)
                url = f"https://youtube.com/shorts/{upload_id}"
            else:
                url = None
                upload_id = None
            status_rows = [entry for entry in index[number]["uploads"] if entry["edition"] == edition]
            if len(status_rows) != 1 or (upload_id and status_rows[0]["id"] != upload_id):
                raise ValueError(f"Ledger disagreement between {source_path} and status_100.json for {number}")
            if number == "020" and not upload_id:
                local_date = "2026-11-24"
            metadata_dir = f"publish/{meta_dir}" if meta_dir and not meta_dir.startswith("v9/") else meta_dir
            meta_path = local_file(f"{metadata_dir}/{number}.json") if metadata_dir else local_file(Path(upload_file).with_suffix(".txt")) if upload_file else None
            thumb = next((str(path.relative_to(ROOT)) for path in sorted((ROOT / cover_dir).glob(f"{number}*.png")) if path.stat().st_size), None)
            local_metadata = parse_metadata(meta_path)
            if not all(local_metadata.get(key) for key in ("title", "description", "hashtags")):
                raise ValueError(f"Incomplete local metadata for {number} in {source_path}")
            id_provenance = source_path if upload_id else None
            studio = dict.fromkeys(STUDIO_FIELDS)
            evidence = reconciliations.get(number)
            reconciled = bool(evidence and evidence["edition"] == edition)
            if reconciled:
                studio_id = evidence["video_id"]
                if upload_id or not SHORT_ID.fullmatch(studio_id) or studio_id in all_ids or local_metadata["title"] != evidence["title"]:
                    raise ValueError(f"Studio reconciliation does not uniquely match local evidence for {number}")
                upload_id = studio_id
                all_ids.add(upload_id)
                url = f"https://youtube.com/shorts/{upload_id}"
                id_provenance = evidence["source"]
                studio.update({field: evidence[field] for field in ("publish_date", "title", "visibility")})
            rows.append({
                "story_number": number, "story_subject": scripts[number]["subject"], "edition": edition,
                "video_id": upload_id, "url": url, "local_ledger": source_path, "ledger_report": reported,
                "local_reported_publication_date": local_date, "local_reported_visibility": local_visibility,
                "local_reported_checks": local_checks, "local_upload_copy": upload_file,
                "local_metadata_path": meta_path, "local_metadata": local_metadata,
                "local_thumbnail_candidate": thumb, "id_provenance": id_provenance, "studio": studio,
                "studio_identity_verified": reconciled,
            })
    counts = Counter(row["story_number"] for row in rows)
    for number, status in index.items():
        if len(status["uploads"]) != counts[number]:
            raise ValueError(f"Missing or extra ledger items for {number}")
    for row in rows:
        row["same_story_edition_count"] = counts[row["story_number"]]
        row["same_story_edition_duplicate"] = row["same_story_edition_count"] > 1
    return rows


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=rows[0].keys())
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value for key, value in row.items()})


def main(output):
    status = load("publish/status_100.json")
    if set(status) != set(STORY_IDS):
        raise ValueError("Local status must cover each of 001–100 exactly once")
    scripts = {number: load(f"scripts/{number}.json") for number in STORY_IDS}
    for number, script in scripts.items():
        if script["no"] != int(number) or not all(script.get(key) for key in ("subject", "title", "lines", "facts_used")):
            raise ValueError(f"Malformed script for {number}")

    exact_entities = defaultdict(list)
    for number, script in scripts.items():
        exact_entities[script["subject"]].append(number)
    related = defaultdict(list)
    for relation, numbers, note in EDITORIAL_GROUPS:
        for number in numbers:
            related[number].append({"relation": relation, "other_ids": [n for n in numbers if n != number], "note": note})

    uploads = edition_rows(status, scripts)
    by_number = defaultdict(list)
    for item in uploads:
        by_number[item["story_number"]].append(item)
    final_media = {directory: index_media(directory) for directory in FINAL_DIRS}
    project_qa = defaultdict(list)
    local_audit_path = "v7/qa/audit_workflow_pass2.json"
    for finding in load(local_audit_path)["confirmed"]:
        if finding["verdict"]["real"]:
            project_qa[finding["video"]].append({"finding": finding["note"], "severity": finding["severity"], "source": local_audit_path})

    all_probe_paths = set(final_media["FINAL_100_v7/videos"].values()) | {row["local_upload_copy"] for row in uploads if row["local_upload_copy"]}
    all_probe_paths.update(final_media["v9/art/exports/reels"].values())
    probe_paths = sorted(all_probe_paths)
    with ThreadPoolExecutor(max_workers=4) as executor:
        inspected_media = dict(zip(probe_paths, executor.map(probe, probe_paths), strict=True))
    for row in uploads:
        tech = inspected_media.get(row["local_upload_copy"])
        row["local_duration_s"] = float(tech["format"]["duration"]) if tech else None

    stories = []
    for number, script in scripts.items():
        latest_candidates = {directory: media[number] for directory, media in final_media.items() if number in media}
        local_latest = next(reversed(latest_candidates.values()), None)
        sequences = [sequence for directory in ("anim", "anim3", "v9/art") if (sequence := inspect_sequences(directory, number))]
        v9_animation = any(sequence["folder"].startswith("v9/") and sequence["frame_count"] for sequence in sequences)
        footage_paths = sorted(str(path.relative_to(ROOT)) for path in (ROOT / "footage" / number).glob("c*.mp4") if path.stat().st_size)
        posters = [poster for path in (f"v7/cover/{number}_cover.png", f"poster3/{number}.png", f"v9/art/{number}/cover.png") if (poster := local_file(path))]
        render = inspected_media[final_media["FINAL_100_v7/videos"][number]]
        same_entity = [other for other in exact_entities[script["subject"]] if other != number]
        gaps = ["Live Studio identity, visibility and overlap pending."]
        if not by_number[number]:
            gaps.extend([
                "Local v7 export is a legacy edit. No current V10 master, rights package, or current QA acceptance is evidenced here.",
                "Refresh original sources and footage photo identity/rights before writing or editing.",
                "Rebuild custom artwork or scene motion where the story requires it. Legacy frame presence does not establish approval.",
            ])
        if any(not entry["video_id"] for entry in by_number[number]):
            gaps.append("Local public status reported; full YouTube ID needs Studio readback.")
        if number in {"028", "059", "010"}:
            gaps.append("A newer reels package exists, but two earlier editions of its premise are already in the local publish ledger.")
        if number == "091":
            gaps.append("Full reels cut held: no verified footage of the specific player. The cartoon short is already reported public.")
        if number == "088":
            gaps.append("Excluded by brief: poker is the premise.")
        if number == "089":
            gaps.append("The premise involves children and a reported family connection. Any art or humour on those subjects is outside the brief.")
        if number == "087":
            gaps.append("Recheck scope before selection. Cut unverified characterisations and avoid prohibited satire subjects.")
        if number == "030":
            gaps.append("Prior handoff flags American football in the legacy edit. Validate every selected clip against its spoken line.")
        if number == "083":
            gaps.append("Prior handoff flags legacy source glitches.")
        stories.append({
            "number": number, "subject": script["subject"], "legacy_working_title": script["title"],
            "script_path": f"scripts/{number}.json", "legacy_facts_to_recheck": script["facts_used"],
            "known_upload_count": len(by_number[number]), "known_upload_ids": [item["video_id"] for item in by_number[number]],
            "known_upload_urls": [item["url"] for item in by_number[number]],
            "local_publication_status": "listed_as_public" if by_number[number] else "no_publication_in_local_ledgers",
            "related_story_ids_same_subject": same_entity, "editorial_overlap": related[number],
            "animation": sequences, "v9_frame_sequence_present": v9_animation,
            "legacy_remotion_scene_count": len(list((ROOT / "v2/seq" / number).glob("*.mp4"))),
            "local_footage": footage_paths, "local_posters": posters, "local_export_history": latest_candidates,
            "latest_local_export": local_latest, "legacy_v7_technical_probe": render,
            "legacy_qc_findings": project_qa[number], "current_release_gaps": gaps,
        })

    for row in uploads:
        row["cross_story_overlap"] = related[row["story_number"]]
    counts = {
        "stories": len(stories), "local_listed_public_stories": sum(bool(item["known_upload_count"]) for item in stories),
        "local_without_publication": sum(not item["known_upload_count"] for item in stories),
        "local_edition_records": len(uploads),
        "local_valid_video_ids": sum(bool(item["video_id"]) and not item["studio_identity_verified"] for item in uploads),
        "usable_video_ids_after_reconciliation": sum(bool(item["video_id"]) for item in uploads),
        "local_editions_by_version": dict(Counter(item["edition"] for item in uploads)),
        "local_story_counts_by_upload_count": dict(sorted(Counter(item["known_upload_count"] for item in stories).items())),
        "unpublished_with_anim3_frames": sum(not item["known_upload_count"] and any(art["folder"].startswith("anim3/") and art["frame_count"] for art in item["animation"]) for item in stories),
        "unpublished_with_v9_frames": sum(not item["known_upload_count"] and item["v9_frame_sequence_present"] for item in stories),
        "unpublished_with_v7_export": sum(not item["known_upload_count"] and "FINAL_100_v7/videos" in item["local_export_history"] for item in stories),
        "identity_reconciled_with_studio": sum(item["studio_identity_verified"] for item in uploads),
    }
    package = {"scope": "local ledgers with 020 Studio identity reconciliation", "counts": counts, "stories": stories, "uploads": uploads}
    output.mkdir(parents=True, exist_ok=True)
    (output / "legacy_inventory.json").write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_csv(output / "legacy_stories.csv", [{key: value for key, value in story.items() if key != "legacy_v7_technical_probe"} for story in stories])
    write_csv(output / "local_upload_audit_seed.csv", [row | row["studio"] for row in uploads])
    print(json.dumps(counts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    main(parser.parse_args().output)
