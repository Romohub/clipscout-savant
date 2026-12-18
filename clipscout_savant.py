#!/usr/bin/env python3
"""ClipScout Savant — find clip moments across an ENTIRE stream archive in ONE request.

Why long context: the best clip is rarely inside one transcript. It is a
contradiction between week 1 and week 6, a prediction that aged badly, a
running joke that finally pays off. Retrieval chunks destroy exactly that
signal: no chunk contains both halves. SubQ Savant reads up to 4M tokens in
one request, so ClipScout sends the whole archive at once and asks for
cross-episode moments with timestamps from every side of the story.
"""
import argparse, json, os, sys, urllib.request
from pathlib import Path

API = "https://api.subq.ai/v1/chat/completions"
MODEL = os.environ.get("SUBQ_MODEL", "subq-savant-1.4")

PROMPT = """You are ClipScout, a professional short-form clip editor.
Below is the COMPLETE transcript archive of a creator: many episodes, each
line timestamped. Read ALL of it as one document.

Find the 5 strongest clip moments that ONLY exist across episodes:
1. CONTRADICTION — said X early, opposite later (quote both, with timestamps)
2. AGED PREDICTION — a call that later episodes prove right or wrong
3. PAYOFF — a running joke / promise / bet that finally resolves
4. CHARACTER ARC — the moment their stance visibly flips
5. CALLBACK GOLD — a line that is only funny because of an earlier episode

For each return JSON: {"rank","type","hook_2s","episodes":[..],
"evidence":[{"episode","timestamp","quote"}..],"why_it_works",
"share_recipient","caption_x","risk"}
Quotes must be verbatim from the archive. Timestamps must match the lines.
Return ONLY a JSON array. No markdown fences.

=== ARCHIVE START ===
{archive}
=== ARCHIVE END ==="""

def load_archive(folder: Path) -> tuple[str, dict]:
    parts, stats = [], {"files": 0, "chars": 0}
    for f in sorted(folder.rglob("*")):
        if f.suffix.lower() in {".txt", ".md", ".srt", ".vtt"} and f.is_file():
            text = f.read_text(encoding="utf-8", errors="ignore")
            parts.append(f"\n### EPISODE FILE: {f.name}\n{text}")
            stats["files"] += 1; stats["chars"] += len(text)
    if not parts:
        sys.exit(f"No transcript files (.txt/.md/.srt/.vtt) in {folder}")
    archive = "\n".join(parts)
    stats["est_tokens"] = stats["chars"] // 4
    return archive, stats

def call_savant(archive: str) -> str:
    key = os.environ.get("SUBQ_API_KEY")
    if not key:
        sys.exit("Set SUBQ_API_KEY (free key: https://console.subq.ai). "
                 "Or run with --demo for the offline sample report.")
    body = json.dumps({"model": MODEL, "messages": [
        {"role": "user", "content": PROMPT.replace("{archive}", archive)}]}).encode()
    req = urllib.request.Request(API, data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        data = json.load(r)
    return data["choices"][0]["message"]["content"]

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", nargs="?", default="sample_data")
    ap.add_argument("--demo", action="store_true", help="offline sample report, no API call")
    ap.add_argument("--out", default="report.json")
    a = ap.parse_args()
    archive, stats = load_archive(Path(a.folder))
    print(f"Archive: {stats['files']} files, ~{stats['est_tokens']:,} tokens, ONE request")
    if a.demo:
        report = json.loads(Path("demo/sample_report.json").read_text())
        print("DEMO MODE — sample report (no Savant call made)")
    else:
        raw = call_savant(archive)
        report = json.loads(raw[raw.find("["):raw.rfind("]") + 1])
    Path(a.out).write_text(json.dumps({"stats": stats, "moments": report}, indent=2))
    for m in report:
        print(f"\n#{m['rank']} [{m['type']}] {m['hook_2s']}")
        for e in m["evidence"]:
            print(f"   {e['episode']} {e['timestamp']}  \"{e['quote']}\"")
        print(f"   Why: {m['why_it_works']}")
    print(f"\nSaved {a.out}")

if __name__ == "__main__":
    main()
