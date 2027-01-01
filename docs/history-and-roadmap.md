# History and roadmap

> **Sam: this page is yours.** The headings are prompts. Claude filled in only what the repo shows; everything marked _TODO_ is waiting for your words.

## Why this project exists

_TODO: what got you started, why Bobby's record matters, what the dataset is for._

## Timeline

What the repo itself shows (file dates and notebook comments):

| When | What |
|---|---|
| 2023 (last git commit Apr 2023) | First version tracked in git under `feud/Notebooks/` (FEUD, Trakt, TV Guide, IMDB, Philo notebooks) and the first browser game |
| Feb 2023 | Snapshot of Bobby's blog (`human_archive/bobbymgsk/bobbymgsk_20230204.*`) |
| Aug 2025 | LLM parsing: `openai_feud.py` sent every regular round to gpt-4o 10 times and kept the output most runs agreed on (`chat_output_*.csv`, compared in FF.ipynb). Those outputs became the first Round_Fixed, which Sam then corrected by hand in Google Sheets. Benchmarks are in `human_archive/df_finished_benchmark/`. Details: [round-fixed-format.md](round-fixed-format.md#where-round_fixed-came-from) |
| Sep 2025 | `tables_final/` (now in `human_archive/`) exported. Fill-in rules and checks in FF.ipynb. Guesses&Answers one-row-per-entry table |
| Nov–Dec 2025 | FM and SD sheets and notebooks finalised. `ff_final.csv`, `fm_final.csv`, `sd_final.csv` written |

_TODO: earlier history, failed approaches worth remembering, key decisions._

## Where we are now

- Regular rounds: 8,352 of 8,544 resolved. The rest are in `df_unresolved_full.csv` with notes.
- Fast Money: v1 2,125 of 2,135 resolved, v2 260 of 720 (2026-12-31; the rest of v2 mostly passes the checker but isn't marked). Sudden Death: 416 v1 rounds.
- Answer grouping (`all_entries.csv`, Class column) is an early draft.

## Where we're going

_TODO: next milestones. Some candidates from the repo:_

- Finish or annotate the remaining unresolved rounds
- Move everything into Supabase as the final home
- Answer grouping and normalisation (car = automobile, types of food…)
- Use the YouTube TV captions to verify rounds
- The browser game built from the dataset
- The backlog in [open-questions.md](open-questions.md)
