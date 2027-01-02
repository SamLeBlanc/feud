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
| Aug 2025 | LLM parsing: `openai_feud.py` sent every regular round to gpt-4o 10 times and kept the output most runs agreed on (`chat_output_*.csv`, compared in what is now `FF_old.ipynb`). Those outputs became the first Round_Fixed, which Sam then corrected by hand in Google Sheets. Benchmarks are in `human_archive/df_finished_benchmark/`. Details: [round-fixed-format.md](round-fixed-format.md#where-round_fixed-came-from) |
| Sep 2025 | `tables_final/` (now in `human_archive/`) exported. Fill-in rules and checks in the FF notebook. Guesses&Answers one-row-per-entry table |
| Nov–Dec 2025 | FM and SD sheets and notebooks finalised. `ff_final.csv`, `fm_final.csv`, `sd_final.csv` written |
| Dec 2026 | Bobby's posts from Feb 2023 to Nov 2026 added (GameIDs 2137–2858, [v2.md](v2.md)). Pictures, the caption review, the Feud Explorer and Play mode built |
| Jan 1, 2027 | v1 and v2 combined: one Google Sheet, one set of tables. A repeatable way to add new posts, YouTube TV links and captions ([new-episodes.md](new-episodes.md)). The replaced notebooks renamed `_old` and archived |

_TODO: earlier history, failed approaches worth remembering, key decisions._

## Where we are now

- Regular rounds: 11,107 of 11,418 resolved (2027-01-01). The rest have a note in the sheet.
- Fast Money: 2,385 of 2,855 resolved. 454 more aren't marked yet (most pass the checker), and 16 are FALSE. Sudden Death: 411 of 527 resolved, 109 not marked, 7 FALSE.
- Answer groups: built and shown in the Feud Explorer. The 2025 draft is `human_archive/all_entries.csv`.

## Where we're going

_TODO: next milestones. Some candidates from the repo:_

- Finish or annotate the remaining unresolved rounds
- Move everything into Supabase as the final home
- Answer grouping and normalisation (car = automobile, types of food…): started, see the Explorer's answer groups
- Use the YouTube TV captions to verify rounds
- The browser game built from the dataset: live as Play mode (leblanc.work/play)
- The backlog in [open-questions.md](open-questions.md)
