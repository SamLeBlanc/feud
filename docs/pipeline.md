# Pipeline, notebooks, sheets and Supabase

## Data flow

```
1. Scrape        human_archive/bobbymgsk/ ── Bobby Extract - Current.ipynb ──► posts, comments, games, rounds
2. Store         Supabase ff_* tables, v1 and v2 rows together (DataVersion column)
3. Hand-correct  Google Sheets FF / FM / SD  ← Round_Fixed edited by hand (v1 and v2 in separate sheets)
4. Parse+check   FF_v1v2 / FM_v1v2 / SD_v1v2.ipynb  → write back to the sheets, Supabase, *_final.csv
5. Explode       Guesses&Answers.ipynb → all_entries.csv (one row per entry)
```

v2 (Bobby's posts after 2/3/23) was built by the scripts in `python/v2/` and merged into the same Supabase tables on 2026-12-17; see [v2.md](v2.md).

Supporting sources: [`human_archive/game_info/`](../human_archive/game_info/) (episode numbers, dates, family names from other sites) and [`yttv/`](../yttv/) (YouTube TV episode list and captions).

## Notebooks

Current notebooks are in [`python/`](../python/); older ones are in `human_archive/`. The links open the `.ipynb` file. From the repo you can view it in VS Code or Jupyter (see [Viewing and running](#viewing-and-running)).

| Notebook | Status | What it does |
|---|---|---|
| [FF_v1v2.ipynb](../python/FF_v1v2.ipynb), [FM_v1v2.ipynb](../python/FM_v1v2.ipynb), [SD_v1v2.ipynb](../python/SD_v1v2.ipynb) | **Current** | Copies of FF, FM and SD that work on v1, v2 or both (`DATA_VERSION`). Same parsing code; v1 rows go to the v1 sheets, v2 rows to the v2 sheet, and Supabase writes replace only the chosen versions' rows. `WRITE = False` (the default) is check mode. Made by `python/v2/v2_09_make_v1v2_notebooks.py`. Since 2026-12-22 `FF_v1v2` also runs [`guess_assignment.py`](../python/guess_assignment.py) before writing: it names each main-round guesser and fills `notes_guess_assignment` (see [who gave each guess](game-rules.md#who-gave-each-guess)) |
| [FF.ipynb](../python/FF.ipynb) | Original (v1 only) | Regular rounds. Loads the FF sheet → normalises Round_Fixed → parses → fill-in rules → checks → writes the FF sheet, `ff_final.csv`, Supabase `ff_round_fixed` (upsert) and `ff_round_ff_parsed` (replace) |
| [FM.ipynb](../python/FM.ipynb) | Original (v1 only) | Fast Money. Same pattern with the FM sheet → `fm_final.csv`, Supabase `ff_round_fm_parsed` |
| [SD.ipynb](../python/SD.ipynb) | Original (v1 only) | Sudden Death. Same pattern with the SD sheet → `sd_final.csv`, Supabase `ff_round_sd_parsed` |
| [Guesses&Answers.ipynb](../python/Guesses%26Answers.ipynb) | Current | Expands each round's `All_Entries` into one row per entry → `all_entries.csv` |
| [Supa.ipynb](../python/Supa.ipynb) | Utility | Reads `ff_episode_guide` and `ff_round_ff_parsed`; checks family names against YouTube TV captions. **Contains a hardcoded service key; never commit or share it.** |
| [Bobby Extract - Current.ipynb](../python/Bobby%20Extract%20-%20Current.ipynb) | Current (re-run for new posts) | Downloads Bobby's posts and splits them into posts, comments, games and rounds; fixes his family-name typos (checked against Trakt and video) |
| [Bobby Extract - OG.ipynb](../human_archive/python/Bobby%20Extract%20-%20OG.ipynb) | Historical | The original extractor |
| [FEUD.ipynb](../human_archive/python/FEUD.ipynb) | Historical | Earlier all-in-one notebook, fully replaced by FF, FM and SD (Sam, 2027-01-01) |
| [openai_feud.py](../python/openai_feud.py) | Historical | gpt-4o, run 10 times per round, keeping the output most runs agreed on; produced the first Round_Fixed candidates ([details](round-fixed-format.md#where-round_fixed-came-from)). **Contains a hardcoded OpenAI key.** |
| [human_archive/game_info/*.ipynb](../human_archive/game_info/) | Archive | Episode and air-date scrapers: Google sidebar, IMDB, Philo, TV Guide, Trakt |
| [human_archive/yttv/](../human_archive/yttv/) | Archive | First YouTube TV episode list, caption search, screenshots and face-recognition tests. They expect to run from `yttv/`. The current scripts are in [`yttv/`](../yttv/) |

The FF, FM and SD notebooks share the same helper cells: **Sheet Funcs** (`load_df_from_sheet`, `write_to_sheet`) and **Supa Funcs** (`read_supabase_table`, `write_supabase_table`, `create_or_replace_supabase_table`). `Bobby Extract - Current` still reads `../tables_final/`, which moved to `human_archive/tables_final/` on 2026-12-28: fix that path before running those cells. The original `FF.ipynb` still writes a copy to `../browser_game/`, which moved to `human_archive/browser_game/` on 2027-01-01 (`FF_v1v2` has the new path). Each one starts from Supabase `ff_round_family` (rounds joined with family info), and the "Refresh" section is the part you re-run.

**Since the v2 merge, don't run the originals' last cell.** `create_or_replace_supabase_table` drops the parsed table and recreates it from v1 rows only, which deletes the v2 rows. The original notebooks also now read v2 rounds from `ff_round_family`. Use the `_v1v2` copies.

## Google Sheets (round level)

| Sheet | Tab | Rows | Notebook |
|---|---|---|---|
| [FF3](https://docs.google.com/spreadsheets/d/1QtjindsLklIr3TcElxzpLRqV6G_WTRiIHlaCZFbaUqw/edit#gid=0) | `FF` | 8,544 regular rounds | FF.ipynb |
| [FM](https://docs.google.com/spreadsheets/d/17DRqW8TzHZItWgQXl87DmnaOcuhNEk4RMLBUFjT-Wlc/edit#gid=0) | `FM` | 2,135 Fast Money rounds | FM.ipynb |
| [SD](https://docs.google.com/spreadsheets/d/1ARSODjAICgK9L5fUHkLCmq7Dvo6UuKrapnXnsL1WQLI/edit#gid=0) | `SD` | 416 Sudden Death rounds | SD.ipynb |
| [Feud v2 rounds (FF, FM, SD)](https://docs.google.com/spreadsheets/d/11s5_4jRrfFbitnMAcpFFnW1X6vIcD0qQaOsGfgst0g4/edit) | `FF`, `FM`, `SD` | v2: 2,874 regular, 720 Fast Money, 111 Sudden Death rounds | the `_v1v2` notebooks |

The notebooks reach the sheets through the service account in `python/feudbase-*.json`. The sheets hold **round-level data only**. Supabase holds games, episodes, families and the rest, and is the final home for all of it.

## Supabase

Every `ff_` table holds v1 and v2 rows; the `DataVersion` column (`v1` or `v2`) tells them apart. v1 IDs come first (GameID 1–2136, RoundID 1–11095) and v2 continues from there (GameID 2137–2858, RoundID 11096–14800). Columns that only one version has are empty for the other. A CSV backup of every table from just before the merge is in `archive/supabase_backups/supabase_backup_2026-12-17.zip`.

**Access (2026-12-27):** every table in the project, including the old sports tables, has row-level security. The public key can read but not write. Tables with personal details are closed to it, and the storage buckets are read-only. The notebooks and scripts use the private key or the direct login, which skip these rules. A table that is dropped and recreated (by the original FF, FM and SD notebooks, for example) loses its protection: run [`supabase_rls.py`](../python/supabase_rls.py) `--write` afterwards. Without `--write` it only lists what it would change.

The connection settings are in `python/.env` (`SUPABASE_URL`, `SUPABASE_USER_ROLE`, plus Postgres `MUFL_*` variables for direct SQL).

| Table | Role |
|---|---|
| `ff_round_family` | A view. Input to FF/FM/SD: one row per round with RoundText, RoundHTML, both families, Round_Fixed, `Envelope` and `DataVersion` |
| `ff_round_fixed` | Upserted from FF, FM and SD: RoundID, Round_Fixed, notes, Round_Content_Resolved. For v2, empty Round_Content_Resolved means not reviewed yet; FALSE means Claude flagged the round |
| `ff_round_ff_parsed`, `ff_round_fm_parsed`, `ff_round_sd_parsed` | Parsed outputs. The `_v1v2` notebooks replace only the chosen versions' rows; the original notebooks **drop and recreate** the table |
| `ff_episode_guide` | GameID → season, episode, version. v2 rows also have air dates and the proposed TheTVDB match (`TVDB_*`, `match_quality`) |
| `ff_post`, `ff_post_content`, `ff_post_date`, `ff_comment`, `ff_comment_date`, `ff_game`, `ff_game_content`, `ff_round_content`, `ff_family`, `ff_player` | Facts from Bobby's blog. Older v1-only CSV copies (named `fct_*`) are in [`human_archive/tables_final/`](../human_archive/tables_final/) |
| `ff_family_town` | Standardized family towns, one row per FamilyID + DataVersion: Location_Raw (as Bobby wrote it), City, State (two-letter, DC for Washington), Town ("City, ST"), Town_Note ("Originally from …", or why the field isn't a town), Town_Flag (empty = sure; otherwise why it's a guess), Town_Source (Bobby, captions, or Bobby + captions), Caption_Town (the town Steve says in the family's introduction). Built by [`town_standardize.py`](../python/town_standardize.py) from `ff_family.Location`, which it only reads; see [Family towns](#family-towns) |
| `ff_family_town_conflict` | 24 families whose town differs between Bobby and the captions: both towns, what was heard, a quote, Claude's note and an empty `Sam_Decision`. Bobby's town stays in use. Filled by [`town_conflicts.py --write`](../python/town_conflicts.py) from `python/towns/town_conflicts.csv`; it never overwrites `Sam_Decision` |
| `ff_caption_answer`, `ff_caption_relationship`, `ff_caption_fact`, `ff_caption_name`, `ff_caption_bobby_slip`, `ff_caption_faceoff`, `ff_caption_coverage` | Findings from the YouTube TV captions, created 2026-12-27: what was said beside Bobby's answer, how players are related, facts, name differences, slips in Bobby's record, faceoff order, and which games have captions. Read-only with the public key. `yttv/caption_review/to_supabase.py --write` refills them from the CSVs |
| `ff_bullseye`, `ff_split_issues` | v2 only: the Bullseye segment, and problems found while splitting posts into games |
| `ff_b31` | An old benchmark snapshot (one row per v1 game); not part of the pipeline |

The draft schema is in [human_archive/erd/ERD.pdf](../human_archive/erd/ERD.pdf).

### Family towns

[`python/town_standardize.py`](../python/town_standardize.py) (2026-12-24) turns each family's `Location` into "City, ST":
Bobby's codes (CHI, BKN, K.C.) become cities, known misspellings are fixed (Swanee → Suwanee), Ft./Mt. are spelled out, and
a town with no state gets the state of the best-known city with that name. Brooklyn, Bronx, Queens and Staten Island stay
separate towns. "X; orig. from Y" keeps X as the town and notes "Originally from Y"; with only an origin, a US origin becomes
the town and a foreign one leaves the town blank. Anything uncertain gets a `Town_Flag`.

Towns from the captions (2026-12-24): `yttv/caption_review/intro_check.py` reads Steve's introduction in every YouTube TV
caption episode ("from Canton, Georgia, it's the Griffin family") into `intro_check.csv`. `town_standardize.py` then:
- fills the town from the captions when Bobby wrote none (`Town_Source` = captions; a spelling no Bobby town has is flagged);
- takes Steve's state when Bobby wrote a city with no state (`Bobby + captions`, e.g. Gainesville → Gainesville, GA);
- otherwise keeps Bobby's town and flags "Steve says …" where the two differ (often a caption misspelling).

On 2026-12-29 the introductions were reread for all 2,294 games with captions, and the town facts in `ff_caption_fact` were
added. The hand-checked result is [`python/towns/caption_towns_checked.csv`](../python/towns/caption_towns_checked.csv), which
wins over `intro_check.csv`. It filled 424 more towns; 2,393 of 2,771 families now have one. Real differences from Bobby are in
[`python/towns/town_conflicts.csv`](../python/towns/town_conflicts.csv) and `ff_family_town_conflict`.
Run `intro_check.py` first so the captions are current. `yttv/` is untracked; without it the caption columns stay blank.

```
feud_env\Scripts\python.exe python\town_standardize.py           # writes python/towns/family_town.csv, changes nothing in Supabase
feud_env\Scripts\python.exe python\town_standardize.py --write   # also rebuilds ff_family_town
```

It runs on its own at the end of `v2/v2_08_merge_into_v1.py merge`. The Feud Explorer export (leblanc.work) reads
`ff_family_town`, and for a family the table is missing, or whose Location changed since, it works the town out with the same
rules and warns that the table is out of date. Every town was checked by hand on 2026-12-24;
[`python/towns/town_mapping.csv`](../python/towns/town_mapping.csv) lists each spelling Bobby used with its clean town, family
count and flag (flagged ones first). New spellings need a rule in the script: one with no state is flagged "not recognized",
but one with a state is kept as written, so check new families' towns after an import.

Feud Explorer also shows the caption facts and relationships on family and player pages, Steve's facts at `#steve`, and each
game's captions at `#captions/<GameID>` (from `yttv/captions/clean/`). Its export needs `yttv/` on this PC.

**Fast Money records (2027-01-01).** Each Fast Money round shows the family's Fast Money record coming in ("1–1") and each earlier
result. It is worked out at export by `tools/feud-explorer/fm_history.py` in the leblanc.work repo and is not stored in Supabase.
Split FamilyIDs, games that aired out of order and games missing from Bobby's posts are listed by hand in that file, from the captions.

## Viewing and running

**View:** open any `.ipynb` link above in VS Code, which renders notebooks, or in Jupyter Lab:

```powershell
cd C:\Users\SamLeBlanc\feud\python
..\feud_env\Scripts\jupyter-lab.exe
```

Start Jupyter **from `python/`**, because the credential paths (`.env`, `feudbase-*.json`) are relative.

**Online viewing (GitHub, nbviewer, Colab) isn't set up.** The GitHub repo is public and `python/` is untracked, because the notebooks hold credentials. Before notebooks can be published, the credentials need to come out of them (see [open-questions](open-questions.md)).

### Running safely

| Function | Effect |
|---|---|
| `load_df_from_sheet`, `read_supabase_table` | Read only. Safe. |
| `write_to_sheet` | **Clears the whole sheet tab** and rewrites it |
| `write_supabase_table` | Upserts by RoundID |
| `create_or_replace_supabase_table` | Original notebooks: **drops** the table and recreates it (deletes v2 rows). `_v1v2` notebooks: replaces only the chosen versions' rows |

In the `_v1v2` notebooks, `WRITE = False` turns every write into a CSV in `python/check_v1v2/` (made when needed; delete it when you're done).

**FM checker (2026-12-31).** `FM_v1v2` now catches a tie for #1 that isn't marked and reads two tie marks on one line. Before this change:
`archive/FM_v1v2_before_2026-12-31.ipynb`. The same day's fixes went straight to the changed cells and rows, not through the notebook, so
`fm_final.csv` and `v2/out/fm_final_v2.csv` are older than the sheets and Supabase until the notebook is next run with `WRITE = True`.

Before a write, save a backup. The `df_finished_benchmark/` and `previous_benchmarks/` folders in `human_archive/` hold earlier snapshots; Supabase and sheet backups go in `archive/supabase_backups/` as zips.

`python/post_urls.csv` maps each PostID (v1 and v2) to its URL on Bobby's blog.
