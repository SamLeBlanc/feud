# Game rules (as the dataset models them)

These are the *Family Feud* mechanics the parser and the scoring code assume. Sam has confirmed each one. If you find data that seems to break one of these rules, it's a recording mistake or a special case. Flag it; don't change the rule.

## Game structure

Each Standard game has, in order:

| Round | RoundType | Multiplier |
|---|---|---|
| Round 1 | `Round1` | ×1 |
| Round 2 | `Round2` | ×1 |
| Round 3 | `Double` | ×2 |
| Round 4 | `Triple` | ×3 |
| Sudden Death (only if needed) | `SuddenDeath` | none: raw score, recorded but doesn't affect the game |
| Fast Money | `FastMoney` | none |

- Every game has four regular rounds. In the data, 2,853 of 2,858 games do; for the other 5, Bobby's posts cover only part of the game (11,418 rounds in all).
- Sudden Death happens in 527 games.
- A rare promotion week or big-money tournament may differ (for example, skipping Fast Money). It never introduces other multipliers.

## A regular round

1. **Faceoff.** One member of each family buzzes in.
   - If the first answer is on the board, the higher of the two answers wins control.
   - If the first answer is a strike (X), the other family gets to answer.
   - If both miss, the next pair (2nd member of family A against 2nd member of family B) faces off. Bobby usually lists the names of each pair.
2. **Play or pass.** Always assume the winning family **plays**, unless a pass is written explicitly (Bobby writes `PASSED`).
3. **Main round.** The playing family guesses until the board is cleared or they get **3 strikes**.
4. **Steal.** After 3 strikes, the other family gets **one** guess.
   - Correct: they win the **bank**, meaning the points already revealed. **The steal answer's own points are not added.**
   - Wrong: the playing family keeps the bank.
5. **Unsaid answers.** Steve reveals the remaining answers. They're recorded but score nothing.
6. **Points are awarded at the end of the round**, times the multiplier. The round is always finished, even if a family passes 300 partway through. Play never stops early.

### Who gave each guess

Bobby names only the faceoff players and the steal player. The main-round players are worked out from the rotation
(confirmed by Sam, 2026-12-22) by [`python/guess_assignment.py`](../python/guess_assignment.py):

- A family's order P1–P5 is its podium order, `ff_family` Name1–Name5. It never changes within a game.
- Round k's faceoff is Pk on both teams: R1 P1, R2 P2, Double P3, Triple P4. Sudden Death is P5. This holds even when
  the other player never answered (the first answer was #1).
- If both faceoff players miss, the next pair steps up (Pk+1 against Pk+1), and so on.
- The playing family's first main-round guess comes from the player after its last faceoff player, also after a pass.
  Each guess takes a turn, strikes included, and turns cycle P5 → P1.
- `X`, `XX` and `XXX` on a line are **one** strike. Only `XX, XXX` (comma-separated) is two.
- Bobby's faceoff names are the truth. When one looks wrong, the round gets a note; the rule is still followed if the
  name is on the roster but not the expected player.

A wrong name is the worst outcome, so the main round gets **no names** when: a family's roster is empty or doesn't have
exactly 5 names; the playing family isn't one of the game's two families; a faceoff name is on neither roster, both
faceoff names belong to one family, or the parser dropped a faceoff name; the faceoff answers don't fit the pattern (a
pair ends only on a hit); or there are more than 3 main-round strikes. Each case, and the two that still get names (an
unexpected faceoff player; one faceoff answer that isn't #1), is explained in `notes_guess_assignment`, ending
"Source requested." Unverified rounds get names with no note. Faceoff answers are stored by board slot, not in the order
they were said, so an unnamed faceoff answer is named only in a single-pair faceoff where Bobby named the other one.

### How to tell who won a round (`Round_Winner_Method`)

| Method | Condition |
|---|---|
| Cleared the Board | All answers found by the playing family; no steal |
| Failed Steal Attempt | The steal guess was a strike; playing family wins |
| Successful Steal Attempt | The steal guess was on the board; stealing family wins |
| Undetermined | The code couldn't tell (37 rounds; see [open-questions](open-questions.md)) |

## The board

- Answers fill **slots** `#1…#8`, ranked by survey count. The number of slots is shown at the faceoff (`#1:` … `#n:` in Bobby's post), and `faceoff_max` records it.
- **A guess counts only if it's on the board (has a slot).** A guess with no slot is always a strike.
- Scores are survey counts, roughly 2–98. The board's total is at most 100.
- **TA** (top answer) = #1. **BA** (bottom answer) = the lowest slot.
- **All BAs in a round have the same score.** A BA is **never 1**; the minimum is 2. So if #6 = 3 and there's a BA, then BA = 2.
- **Ties:** `Tn` means tied at rank *n*. For example, two `T3`s means two answers share 3rd place, and the next distinct rank is #5.

## Fast Money

- Two players from the winning family each answer the same 5 questions. The second player must not repeat the first player's answers.
- The game is won at a combined **200 points or more**.
- Bobby colours answers: **green** = the #1 answer, **red** = zero points. After both players, Bobby lists the #1 answers nobody said ("Unsaid").

## Sudden Death

- A single question. The family that hits the higher answer wins the game.
- `score_awarded` = the raw survey score (no multiplier). Sam chose this on 2027-01-01 and will confirm it later.
