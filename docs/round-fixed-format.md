# Round_Fixed: format, parser and fill-in rules

`RoundText` is Bobby's text as scraped. **`Round_Fixed`** is the same round **rewritten by hand** into a strict, line-based format that the notebooks can parse safely. Round_Fixed lives in the Google Sheets (see [pipeline](pipeline.md)) and is the source of truth for round content.

## Where Round_Fixed came from

Round_Fixed started out as **LLM output** and was then corrected by hand.

1. [`python/openai_feud.py`](../python/openai_feud.py) stripped each round's RoundHTML to plain text, keeping line breaks. Fast Money and Sudden Death rounds were skipped.
2. It sent each round to **gpt-4o 10 times** (temperature 0.5). The prompt told the model to split the round into Question / Faceoff / Main Round / Steal Attempt / Unsaid and to copy Bobby's text **exactly**. The rules it encoded are now in [bobby-notation.md](bobby-notation.md).
3. The 10 outputs were compared after normalising each one (lowercase, punctuation removed). The output that the most runs agreed on became the candidate. `MostCommonNormCount` (how many runs agreed) and `MostCommonNormOutput` are recorded in `human_archive/df_unresolved_full.csv`.
4. Sam corrected every candidate by hand in the Google Sheet. `diff_text_not_in_chat` still flags words in RoundText that are missing from Round_Fixed, as a guard against text the LLM dropped.

Since then, Round_Fixed has been maintained **by hand**, and the LLM isn't part of the pipeline.

## Editing rules

Hand edits do two jobs: they normalise the layout, and they correct Bobby's verifiable mistakes. They never add guessed information. When something can't be verified, set `Round_Content_Resolved = FALSE` and explain why in `notes`.

### Parsing calls Sam has confirmed

These come from Sam's December 2026 review (the "sams note to claude" column in what was then the v2 FF sheet, RoundIDs 11097–11208). Apply them when parsing new Bobby rounds. Flag anything they don't cover.

- **X, XX or XXX is one strike.** In the main round, a run of X's is a single strike where nothing was said. The count is Bobby marking which strike it was, such as the second. (11097, 11165, 11173)
- **Commentary isn't part of the answer.** Drop it from Round_Fixed and keep the score. It turns up most on the steal result: "Stockings- THAT OR SOCKS WORK (4)" becomes `Stockings (4)`, and "Corsage- WELL DONE (4)" becomes `Corsage (4)`. Asides in the Unsaid list, such as "I think Maria #1 said it but it wasn't taken", go too. (11101, 11119, 11122)
- **"&" depends on the content.** When both sides are one idea, such as "Pots & pans" or "Babes & booty", it's one answer. When it joins two different things, it may be two answers: "bank & (grocery) store" at the end of a list, or "A & B- 3 per answer". When it isn't clear, flag the round and ask Sam.
- **A score with no slot stays as written**, such as "fire (23)" or "hydrant (3)". The fill-in rules infer the slot from the scores, and Sam checked that they got these right. (11103, 11139, 11145, 11180, 11208)
- **Position words mean BA or TA.** Write `(BA)` in Round_Fixed so the fill-in rules see it. ANOTHER BA, ON BOTTOM, AT REAR, AMONG BAs, BAs GONE and 1 BA REMAINING mean BA; ON TOP means TA. Unsaid "A & B- 3 per answer" with no slot makes each a BA scoring 3. (11111, 11149, 11174, 11206)
- **A steal on the "Other BA".** "Steal on Other BA: Z" means Z is a BA. If the steal fails and Bobby writes "It was: Y", Y is the BA. (11143, 11164, 11206)
- **A sweep with 1 BA left is a strong hint, not a rule.** When the board has one BA left and the sweep ends on a hit with no slot, that hit is usually the BA (11149). It isn't always, so check the scores and open slots, and flag the round when they don't settle it.
- **When Bobby's slot count doesn't fit**, such as a 6-slot board with a #6 and a separate BA, treat it as his mistake. Leave the round unresolved with "Source requested". (11112)
- **"Didn't get: Y" with no slot** that could fit more than one slot, such as T3 or BA, stays unresolved. (11143)
- **`Round_Content_Resolved` is Sam's field.** Nothing overwrites it. The notebooks keep the sheet's value when they rewrite the sheet.

## Regular rounds (FF)

```
Question:
R2: Name the WORST place for you to lose your temper:
Faceoff:
#1:
#2: Work (25)(Kessler)
#3:
#4:
#5:
X- At home (Jenna)
Main Round (Hutchinsons):
Restaurant
church (#1- 38)
parent/teacher meeting
in class
Steal Attempt (Chuck):
Court- #3 (9)
Unsaid:
#4: Store/mall (5)
BA: Freeway/driving (4)
```

| Section | Header | Line formats |
|---|---|---|
| Question | `Question:` | The next line is the question, including Bobby's round label |
| Faceoff | `Faceoff:` | `#n:` (empty slot) · `#n: answer (score)(name)` · `X- answer (name)` |
| Main round | `Main Round (Family_p):` | `answer` (strike) · `answer (slot- score)` · `answer (slot)` |
| Steal | `Steal Attempt (Player):` | `answer- X` / `- L` (fail) · `answer- #n (score)` / `- BA` (success) |
| Unsaid | `Unsaid:` or `Unsaid Answers:` | `#n: answer (score)` or `#n: answer- score` · `BA: a & b` (several BAs) |

- Each guess goes on its own line, **in the order it was said**.
- After a clean sweep (`CS`, `SWEEP`) there's no Steal Attempt section and usually no Unsaid section.
- If every answer was revealed, the Unsaid section is left out or reads `None`.
- The number of `#n:` lines under Faceoff is the board size (`faceoff_max`).
- Slots: `#1`–`#8`, `T1`–`T8`, `TA`, `BA`. Strikes: `X`, `L`.
- Section headers are found by keyword (`question`, `faceoff`, `main round`, `steal attempt`, `unsaid`, case-insensitive). **Never put those words inside an answer line.**

## Fast Money (FM)

```
FM:
#1: Tell me the hr. of day when most people watch the news.
...
#5: A creature that's so little, you CAN'T see its face.
Chuck: 10PM (12), play tag (6), <color=red>mousse,</color> wrapping paper (6) & <color=green>ant</color> (40)
Alex: <color=red>8AM,</color> <color=red>swings,</color> bleach (15), <color=green>T.P.</color> (35) & <color=red>fly</color>
Unsaid 6PM, swim & cut
```

- Five questions, then one line per player with five answers in question order.
- Colours from Bobby's HTML are kept as `<color=…>` tags: **red = 0 points**, **green = the #1 answer**.
- `Unsaid` lists the #1 answers for the questions where nobody gave the #1 answer.
- **No answer** to a question is `X`, with no colour, in that question's place. Every player has exactly five answers.
- **Ties for #1** (the checker needs these marks):

| How many of the tied answers were given | Write |
|---|---|
| Both (2/2) | Both answers green, and a last line `T1 2/2 Q3` |
| One (1/2) | The one given green, and the other in Unsaid: `four (T1 1/2 Q2)` |
| Neither (0/2) | In Unsaid: `5 + 7 (T1 0/2 Q1)` |

- A three-way tie has no agreed form yet (RoundIDs 2827 and 13058): leave it unresolved.
- An "&" inside an answer becomes `'n`, because "&" separates answers. A name with a number is written `Karla II`, not `Karla #2`.
- Answers Bobby gives after "game over" (G.O.) are that player's last answers; keep them.

## Sudden Death (SD)

```
SD: Name a common ailment that everyone has at one time or another.
Maggie: Cold (55)
```

The question, then one line per guess: `Name: answer (score)`. The highest answer wins.

## How FF is parsed (`python/FF.ipynb`)

1. `replace_characters_in_fixed`: normalise words (BOTTOM/REAR → BA, TOPPER/ON TOP → TA, BAD/BAND/BAT/BAY → lowercase so they aren't read as BA, strip `(VB)` and junk characters).
2. `split_sections`: route lines into Faceoff / Main_Round / Steal_Attempt / Unsaid, capturing `Main_Round_Family`, `Steal_Attempt_Player` and `Faceoff_max`.
3. `parse_*_entry`: pull `slot`, `answer`, `score` and `name` out of each line.
4. `combine_entries`: one ordered list, `All_Entries`.
5. **Fill-in rules** (below): fill missing scores and slots that are mathematically forced.
6. `analyze_all_entries`: counts, checks, round winner, `point_total`, `score_total`, `score_awarded`.

### Fill-in rules (in the order they run)

Each one fires **only when the value is forced**, and logs its change in `Interpolation_Changes` (for example `(i2) Added score=…`).

| Rule | What it fills |
|---|---|
| i1 | A slot seen twice (e.g. said in the main round and in Unsaid): copy the known score to the unscored copy |
| i2 | Missing scores between two known slots when the score gap equals the slot gap (consecutive integers) |
| i15 | An unscored BA gets the score of the faceoff's last slot (`#faceoff_max`) |
| i3 | Unscored BA(s) = 2 when the lowest other score is 3 |
| i4 | The only scored entry with no slot, and the lowest score, becomes BA |
| i5 | The only orphan score that fits between `#n` and `#n+2` becomes `#n+1` |
| i6 | `Tn` with no score copies the score of `#n` |
| i7 | 4 scored entries where the bottom two have no slot → #3 and BA (both BA if tied) |
| i8 | BA = n and `#x` = n+2 → `#x+1` = n+1 |
| i9 | Unscored BA = 2 when the minimum other score is 2 |
| i10 | Faceoff `#n` score copied to a main-round `T(n-1)` |
| i11 | Unscored BA = 2 when any other slot scores 2 |
| i12 | 4-slot board with 4 scores: assign #1/#2/#3/BA by rank |
| i13 | One scored, unslotted entry: assign a slot by rank (never BA, #7 or #8) |
| i14 | Unscored bottom slots: count down from the last known score, never below 2 |

### Checks

A round is `finished` when `faceoff_max == total_with_slot == total_with_score`, `slot_check` passes and `score_check` passes (valid slots, scores between 2 and 98, total at most 100).

Other flags written to the sheet: `BA_Scores_All_Same`, `No_Score_Less_Than_BA`, `Contains_SWEEP`, `Contains_X_Abbrev`, `Has_Missing_Slots` (RoundText has a slot that Round_Fixed doesn't), `Has_Score_Below_FaceoffMax`, `Contains_100`, `Pre_Steal_Is_Strike`, `Steal_Requires_3_Strikes`, `Has_Duplicate_Answers`, `Answer_Order_Matches_RoundText`, `Bad_Mismatch`, `Missing_XSlashY`, `Contains_Lonely_1`, and `diff_text_not_in_chat` (words in RoundText that are missing from Round_Fixed).

### Scoring

- `point_total`: sum of all valid scores on the board, including Unsaid and filled-in values.
- `score_total`: Faceoff + Main Round scores only. **Steal answers are excluded** (a steal wins only the bank).
- `score_awarded`: `score_total` × 1, 1, 2 or 3 for R1, R2, Double, Triple.
