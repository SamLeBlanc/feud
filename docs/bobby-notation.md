# Bobby's notation

Bobby McBride records each episode on [bobbymgsk.wordpress.com](https://bobbymgsk.wordpress.com) in a compact, consistent shorthand. Most of the time he's extraordinarily accurate. This page explains what his marks mean.

## Anatomy of a regular round (raw RoundText)

```
R2: Name the WORST place for you to lose your temper:          ← round label + question
|| #1: #2: Work (25)(Kessler) #3: #4: #5: X- At home (Jenna)   ← faceoff board, 5 slots
|| Hutchinsons: Restaurant, church (#1- 38), parent/teacher meeting, in class   ← main round
   Chuck Steal: Court- #3 (9)                                   ← steal attempt
|| #4: Store/mall (5) BA: Freeway/driving (4)                   ← unsaid answers
```

| Part | Format | Meaning |
|---|---|---|
| Faceoff answer | `#2: Work (25)(Kessler)` | Slot, answer, (score), (player) |
| Faceoff strike | `X- At home (Jenna)` | Player missed |
| Main round header | `Hutchinsons:` | Family that played (plural family name) |
| Main round hit | `church (#1- 38)` | Answer (slot- score) |
| Main round strike | `in class` (no slot) | Strike. Red in the HTML. |
| Steal | `Chuck Steal: Court- #3 (9)` | Player, guess, result |
| Unsaid | `#4: Store/mall (5)` | Revealed after the round; never scored |

## Marks and abbreviations

| Mark | Meaning | Effect on data |
|---|---|---|
| `#n` | Board slot n | Slot |
| `Tn` | Tied at rank n | Slot (tie) |
| `TA`, `TOPPER`, `ON TOP`, `OF COURSE IT WAS THE TA` | Top answer (#1) | Slot TA |
| `BA`, `ON BOTTOM`, `REAR`, `ONE OF THE BAs`, `ANOTHER BA`, `Last BA`, `Sole BA of Survey` | Bottom answer | Slot BA. All BAs share one score. |
| `X` | Strike | Strike |
| `- L` / `- W` after a steal | Steal lost / won | **Meaningful:** says who got the points |
| **Red text** (in RoundHTML) | Strike, about 99.9% of the time | Strike. Red can also style non-guess text such as a round label, and then it means nothing. |
| **Green text** (Fast Money) | #1 answer | Slot #1 |
| ALL CAPS (`MONOPOLY`, `VIAGRA`) | Emphasis only | None |
| `CS`, `TCS`, `SWEEP`, `100-PT. CS` | Kinds of clean sweep: the playing family cleared the board | Confirms who won. A sweep round has **no Steal section and no Unsaid section.** |
| `VB` | Link to a YouTube clip of that moment | None; links are collected in the `youtube` column |
| `Steal #N` (e.g. `George Steal #3:`) | That player's Nth steal attempt in this game | None for this round; could cross-check earlier rounds |
| `PASSED` | Faceoff winner passed control | The other family plays |
| `Not needed: Food- 13`, `Not needed to be hit` | Steal already happened; Steve revealing the rest | Unsaid answer; the round is over |
| `Steal to W or L Game`, `Steal to Continue`, `GW` | Filler commentary | None |
| `R2 (men)`, `(women)`, `(ladies)` | The survey was of men or women only | Part of the question text |
| **`BF`** | Brain freeze: the player gave no answer (Sam, 2027-01-01) | A strike, with no board slot. If a round doesn't fit that, add it to Sam's review list |

## How Unsaid answers are introduced

After the steal (often on the same line, in parentheses), Bobby lists the answers nobody said. He introduces them with words such as *Missed, Unsaid, Not Needed, Unnecessary, Other, Left, Remained, Should Have Said* or *What should've been used*. Answers are separated by `/`:

```
( #5: Talk too loudly- 7/#6: Dad jokes- 5/Unsaid BA: Ask lotsa questions)
```
becomes
```
#5: Talk too loudly- 7
#6: Dad jokes- 5
BA: Ask lotsa questions
```

- **Shared ties:** `T6: Answer A & Answer B - 6 a pop` becomes two lines, `T6: Answer A- 6` and `T6: Answer B- 6`.
- **Several BAs:** `BAs: Climb tree & die/get eaten` becomes one `BA:` line per answer (split on `&`, never on `/`).
- "on bottom" and similar phrases become `BA:`.

## Things that commonly trip up parsers

- Most of Bobby's commentary is filler. Ignore it unless it's in the table above. In the main round, drop asides like "Looks like a fun one!". In the steal, keep only the guess and its result: in "Alex Steal #2 on Either BA: Cry- X", the "#2 on Either BA" part is commentary.
- **"Nothing", "empty" and similar are real answers.** Keep them.
- **Copy Bobby's words exactly**, including capitalisation and punctuation. Never add words that aren't in his text.
- A faceoff `X` line counts only when it starts with X and comes after the last `#n:` line. Keep it whole.
- Main-round guesses are separated by commas, with `&` before the last one. Split on `&` only when it separates guesses (not in "mac & cheese").
- Player names can look like marks. `L.A.` is a player's name, not `L`.
- Words containing `BA`, such as BAD, BAND, BAT and BAY, aren't slots. The FF notebook rewrites them (`replace_characters_in_fixed`).
- "x" inside words (xmas, xray) isn't a strike.
- `x/y` answers (`Store/mall`) are one answer with alternate wordings. Don't split them.
- Bobby writes family names in the plural ("Praegers"). The family tables have both singular (`Family`) and plural (`Family_p`).
- Curly and straight quotes are the same mark (Sam, 2027-01-01). `FF_v1v2.ipynb` compares family names that way and keeps the family table's spelling. In Round_Fixed, write a family name as the family table does.

## Bobby's mistakes

Bobby occasionally miscounts the board ("7 on board but 8 answers"), drops a strike, or gives a score that can't be right (board total over 100). These rounds have notes such as `Source requested`, meaning a note for future Sam or anyone else, **not** a request to Bobby. If they can't be verified, they go into `df_unresolved_full.csv` with `Round_Content_Resolved = False`.
