# Open questions and backlog

Items Sam has asked to have **noted, not built**. Don't implement them without being asked.

## Open questions

- [ ] **What does `BF` mean?** It appears in about 145 rounds, usually in the middle of the main round's guess list. Sam once worked it out and forgot. Until it's answered, don't interpret it.
- [ ] **Is FEUD.ipynb fully superseded** by FF, FM and SD? Tentatively yes.
- [ ] **Fast Money count:** 2,135 FM rounds for 2,136 games. Is the missing one the big-money tournament that skipped Fast Money?
- [ ] **Quote mismatch, RoundIDs 2283/2284** (S15 E63, the "Here Comes Honey Boo-Boo" celebrity game). Round_Fixed uses straight quotes and the family table uses curly quotes, so the winner is "Undetermined". Fix it in the code (normalise quotes) or in the sheet?

- [ ] **Sudden Death multiplier (Sam to confirm, noted 2026-12-17).** Sam thinks SD scores ×3 (survey score 1–100 × 3). The rule docs (CLAUDE.md, `game-rules.md`) say raw score. `SD.ipynb` does ×3, but data disagree: in `ff_round_sd_parsed` the 415 scored v1 rounds have the raw score (as in `python/sd_final.csv`), while the 106 scored v2 rounds have ×3. Once confirmed: run `SD_v1v2.ipynb` with `DATA_VERSION = "v1"` and `WRITE = True` (check run showed only `score_awarded` changes), then fix the rule in CLAUDE.md, `game-rules.md` and the live doc. If raw is right instead, fix `SD.ipynb`/`SD_v1v2.ipynb` and rerun v2.

## Backlog (noted, not built)

- [ ] **W/L check:** flag rounds where Bobby's `- W` / `- L` disagrees with the computed `Round_Winner_Family`.
- [ ] **Steal #N cross-check:** a player's `Steal #N` implies N−1 earlier steal attempts by that player in the same game.
- [ ] **Every faceoff guess as a row** in Guesses&Answers, including each extra pair when both families miss.
- [ ] **Faceoff with both players in one family (36 rounds, noted 2026-12-19).** Both named faceoff players match the same family's roster, which can't happen in a faceoff. Probably a wrong name in Bobby's post, `Round_Fixed` or the roster. Nothing has been changed. RoundIDs: 306, 725, 735, 870, 1369, 1913, 2085, 2090, 2095, 2627, 2727, 2753, 3602, 4007, 4075, 4762, 5919, 7591, 8220, 9062, 10156, 11354, 11780, 12569, 12650, 12898, 13265, 13377, 13426, 13472, 13492, 13932, 14030, 14308, 14351, 14522.
- [ ] **Remaining Undetermined rounds:** 434–437 (board only, no gameplay recorded) and 1205 (unresolved).

## Housekeeping

- [ ] **Revoke the OpenAI API key** that is hardcoded in `python/openai_feud.py`, if it's no longer used.
- [ ] Move credentials out of the code (`Supa.ipynb` has a hardcoded Supabase service_role key, and `openai_feud.py` has an OpenAI key) and add a `.gitignore` for `.env`, `*.json` keys and `feud_env/`. Then `python/` could be committed and the notebooks viewed on GitHub or nbviewer.
- [ ] Parser nit: `Unsaid Answers: None` becomes an entry whose answer is "None" (e.g. RoundID 4978).

_Sam: add your own items here._
