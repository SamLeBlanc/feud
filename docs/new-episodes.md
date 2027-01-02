# Getting new episodes

Set up 2027-01-01. Three sources, in this order, because captions can only be matched to a game we already have:

| Source | How | Who |
|---|---|---|
| Bobby's posts | `python/new_episodes/new_episodes.py` | Claude, when Sam asks |
| YouTube TV list, link and captions | **Get newest episodes** in the Feud captions extension | Sam clicks (YouTube TV needs Sam's sign-in) |
| Filing captions and links | `yttv/new_captions.py` | Claude, after the click |

## 1. Bobby's posts

Run from the repo folder with `feud_env\Scripts\python.exe`. Everything for one import is kept in `python/new_episodes/batches/<date>/`.

1. **`python\new_episodes\new_episodes.py check`** reads Bobby's Family Feud pages back to the newest post we have. If there are new ones it downloads them, splits them into
   games, rounds, families and players, finds returning champions by player names, and looks up episode numbers on TheTVDB (both family names, then the date).
   Nothing outside the batch folder changes.
   Read what it prints. A doubtful returning family goes to Sam's review list; a confirmed one goes in `<batch>/links.json` as `{"<GameID>|<Bobby's plural>": FamilyID}`, then run `split.py` again
   through a fresh `check`.
2. **Claude writes `<batch>/round_fixed.jsonl`** from `<batch>/rounds.jsonl`, following [PROMPT.md](../python/new_episodes/PROMPT.md) (the same instructions as for
   Feb 2023 to Nov 2026, plus the rules settled since). One line per round: `{"RoundID", "Round_Fixed", "status": "ok" or "flag", "note"}`. Anything ambiguous is `flag`, never guessed.
3. **`new_episodes.py parse`** stops if a round is missing or has words Bobby didn't write, then runs the real FF, FM and SD notebooks over the new rounds in check mode and lists
   every round that doesn't pass. Fix Round_Fixed mistakes and repeat. Changes nothing.
4. **`new_episodes.py save`** shows what would be added; **`save --write`** adds it: all Supabase tables in one go (all or nothing), new rows under the last one on the FF, FM and SD tabs,
   the final CSVs, `post_urls.csv` and the towns. It only adds rows, refuses a batch that is already in, and can be run again if the sheet part was cut off.
   Flagged rounds are saved with `Round_Content_Resolved` = FALSE and a note, and go on Sam's review list. The others stay empty, which means not reviewed yet.
5. Rebuild and publish the Feud Explorer. Play mode only uses rounds marked resolved.

Celebrity posts are saved as posts only, never split into games.
**Rehearse** with `check --replay 3`: it treats the newest 3 posts as new, and `parse` compares the result with Supabase. It can't be saved.
On 2027-01-01 a replay of the last 4 posts (6 games, 30 rounds) gave the same rows as the originals, apart from the resolved marks and the wording of a few notes.

## 2. YouTube TV

In the Feud captions extension (1.16 or newer), click **Get newest episodes**, with captions turned on and the YouTube TV tab in front. It:
1. opens the Family Feud page and picks the highest season in the dropdown;
2. saves that season's list with expiry dates (`Downloads/feud_captions/lists/`);
3. opens the newest recorded episodes we have no captions for, newest first (10 at most, or the number in the box), and saves their captions.

It says so when everything recorded is already in, and stops at a sign-in page. Only recorded episodes have captions, so new ones have to be in the YouTube TV library.

## 3. Filing captions and links

1. After new games are saved, copy the Explorer's `core.json` and `rounds.json` in with `--data <folder>` so the new games can be matched.
2. `yttv\newenv\Scripts\python.exe yttv\new_captions.py` runs every import step and shows what would be filed (about 2 minutes). `--write` files it.
   Each file is matched to a game by what is said in it, never by YouTube TV's episode number.
3. It writes **`yttv/links.csv`**: every recording of each game with its YouTube TV link, channel and expiry date (2,779 recordings of 2,324 games on 2027-01-01).
4. Reload the extension in `chrome://extensions`, so its table knows what was filed. Reading the new captions follows [the caption review](../yttv/caption_review/README.md).
