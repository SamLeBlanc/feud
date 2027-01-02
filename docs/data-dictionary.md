# Data dictionary

IDs: `GameID` is one game (one episode). `RoundID` is unique across all round types. `FamilyID` refers to `ff_family`. Episodes are labelled `S<season> E<episode>` (e.g. `S12 E1`).

## Shared round columns (FF, FM, SD finals)

| Column | Meaning |
|---|---|
| `RoundID`, `GameID` | Keys |
| `RoundType` | `Round1`, `Round2`, `Double`, `Triple`, `FastMoney`, `SuddenDeath` |
| `Episode` | `S12 E1` |
| `FamilyAID` / `FamilyBID` | The two families (A is listed first by Bobby) |
| `FamA_Family` / `FamA_Family_p` | Singular / plural family name (Bobby uses the plural) |
| `FamA_Names` | Contestant first names as listed, e.g. `Chuck, Jenna, Cindy, Alex & Maggie` |
| `RoundText` | Bobby's text, scraped; sections separated by `\|\|` |
| `RoundHTML` | Bobby's HTML. Colours (red = strike, green = FM #1) and YouTube links live here. |
| `Round_Fixed` | Hand-corrected text in the [strict format](round-fixed-format.md). **Source of truth.** |
| `notes` | Why a round was edited or left unresolved (`Source requested` = a note for future readers) |
| `Round_Content_Resolved` | `FALSE` = can't be verified; excluded from trusted analysis |

## `python/ff_final.csv`: regular rounds (11,418)

| Column | Meaning |
|---|---|
| `notes` / `notes_guess_assignment` | `notes` is Sam's (see above). `notes_guess_assignment`, right after it, explains why a round's guessers are uncertain or missing; recomputed on every notebook run, each note ends "Source requested." See [who gave each guess](game-rules.md#who-gave-each-guess) |
| `All_Entries_Pretty` | Table of every entry: slot, answer, score, name, section, order, name_source. `name_source` is `bobby` (Bobby wrote the name) or `interpolated` (worked out from the family's order) |
| `Main_Round_Family` | Plural family that played the main round |
| `Steal_Attempt_Player` | Player who attempted the steal |
| `Round_Winner_Family`, `Round_Winner_Method` | See [game rules](game-rules.md#how-to-tell-who-won-a-round-round_winner_method) |
| `point_total` | Sum of all board scores (survey total for the revealed board) |
| `score_total` | Faceoff + main-round points (the bank) |
| `score_awarded` | `score_total` × round multiplier |

The FF Google Sheet and the Supabase table `ff_round_ff_parsed` also carry the working columns: `All_Entries` (JSON, with `name` and `name_source` on each entry), `Interpolation_Changes`, `faceoff_max`, slot and score lists, per-section guess and strike counts, `finished`, `youtube`, and the check flags.

## `python/fm_final.csv`: Fast Money (2,855)

| Column | Meaning |
|---|---|
| `All_Questions_Pretty` | The 5 questions |
| `All_Entries_Pretty` / `_2` | Entries in answer order / grouped by question. Columns: answer, score, color, slot, name, An (answer #), Qn (question #) |
| `name1`, `name2` | The two players |
| `count_1`, `count_2` | Answers per player (should be 5) |
| `count_#1s`, `count_green`, `count_unsaid` | #1-answer bookkeeping (`count_#1s` should be 5) |
| `total_score_1`, `total_score_2`, `total_score` | Points (200 or more wins) |
| `all_reds_zero` | Check: every red answer scored 0 |
| `Text_not_in_Fixed`, `Fixed_not_in_Parsed` | Text-coverage checks |
| `name_order_matches_fixed`, `has_all_number_one_answers` | Checks |
| `FamilyPlaying` | The family playing Fast Money (the game winner) |
| `complete` | All checks pass |

## `python/sd_final.csv`: Sudden Death (527)

| Column | Meaning |
|---|---|
| `All_Content_Pretty`, `Question` | Parsed entries and question |
| `RoundText_ExtraWords` | Words in RoundText that aren't in the parse |
| `NumEntries` | Number of guesses |
| `FirstNamePosition` … `NamePositions` | Player's position in the family list, e.g. `B5` = family B, 5th name |
| `WinningFamily*`, `LosingFamily*` | Result |
| `score_total`, `score_awarded` | Raw score (no multiplier) |

## Older snapshots in `human_archive/`

From 2025, covering GameIDs 1–2136 only. Nothing reads them, and the Google Sheet is newer. Moved from the repo root on 2027-01-01.

| File | Columns | Meaning |
|---|---|---|
| [`ff_round_fixed_rows.csv`](../human_archive/ff_round_fixed_rows.csv) | RoundID, Round_Fixed, notes, Round_Content_Resolved | Round_Fixed for all regular rounds |
| [`df_unresolved_full.csv`](../human_archive/df_unresolved_full.csv) | 53 parse and check columns | Rounds that can't be verified, with notes on why |
| [`all_entries.csv`](../human_archive/all_entries.csv) | RoundID, answer, Review, Class | One row per entry. `Class` is a **draft** answer grouping (e.g. "eat/chew" → `eat`). `Review` is a working mark. |

## `human_archive/tables_final/` (older copies of the Supabase fact tables)

These CSVs are from before the `ff_` table names: `fct_post.csv` is a copy of `ff_post`, and so on. They stop at Bobby's posts of 2/3/23.

| File | Key columns |
|---|---|
| `fct_post.csv` | PostID, PostTitle, PostVersion (Standard) |
| `fct_post_content.csv` | PostID, PostURL, PostHTML, PostText |
| `fct_post_date.csv` | PostID, AirDate, PostDate |
| `fct_comment.csv`, `fct_comment_date.csv` | Blog comments: CommentID, PostID, Author, Comment, date |
| `fct_game_content.csv` | GameID, GameText, GameHTML |
| `fct_round_content.csv` | RoundID, RoundText |
| `fct_family.csv` | FamilyID, Family, Family_p, Names, Location, Notes, Name1…Name7. The standardized town is in Supabase `ff_family_town` (see [pipeline.md](pipeline.md#family-towns)) |
| `fct_episode_guide.csv` | GameID, Version, EpisodeNum, SeasonNum |
