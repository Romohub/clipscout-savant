# ClipScout Savant

**Find the clip moments that only exist across a creator's whole archive —
in ONE SubQ Savant request.**

A professional clipper's best material is rarely inside one stream. It is a
contradiction between week 1 and week 6, a prediction that aged badly, a
promise that finally pays off. Retrieval/RAG cannot find these: chunking
destroys the signal, because no chunk contains both halves of the story.

SubQ Savant reads up to **4M tokens in one request**. ClipScout sends the
entire transcript archive at once — every episode, timestamped — and asks
Savant for cross-episode moments with verbatim quotes and timestamps from
every side: CONTRADICTION, AGED PREDICTION, PAYOFF, CHARACTER ARC,
CALLBACK GOLD. Each result includes a 2-second hook, who it gets shared to,
a ready X caption, and a risk note.

## How it uses Savant (core long-context work)
- One OpenAI-compatible call to `https://api.subq.ai/v1`, model
  `subq-savant-1.4`, containing the **complete archive** (no chunking,
  no embeddings, no summarization first).
- The reasoning task is global comparison across episodes — exactly what a
  short-context model with retrieval cannot match.
- Output is strict JSON, quotes verbatim, timestamps matched to lines.

## Run
```bash
# offline demo (sample archive + sample report, no key needed)
python3 clipscout_savant.py sample_data --demo

# real run: key from https://console.subq.ai
export SUBQ_API_KEY=...
python3 clipscout_savant.py /path/to/transcripts
```
Transcripts: `.txt/.md/.srt/.vtt`, one file per episode, `[HH:MM:SS]` lines.

## Demo
`demo/` holds a synthetic 6-episode archive with planted cross-episode arcs
(a leverage vow broken and liquidated, a "floor" prediction with a basement,
a head-shave promise paid 5 episodes later) and the report format Savant
returns. Real archives are 100–1000× larger — that is the point of 4M tokens.

**Real Savant run (proof):** 2026-12-18 20:45 UTC, model
`subq-savant-1.4`, one request over the 6-episode sample archive —
700 prompt tokens, 8,873 completion tokens, 9,573 total — returned
5 cross-episode moments. Full output with run metadata:
[`demo/real_report.json`](demo/real_report.json).

Built by Romo7 Studio for the Contextmaxxing Competition.
