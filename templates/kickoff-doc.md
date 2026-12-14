# Next-round kickoff document template

The agent writes this at the end of round N so that round N+1 can start without reconstructing history. The coordinator reviews it together with the round report. Copy the block below and fill it in.

---

# <Lane>: round <N+1> kickoff

## 1. Previous round: handoff task status

Every task and suggestion from round <N> (prompt, kickoff document, report, review comments):

| ID | Task or suggestion | Status | Evidence or reason |
|---|---|---|---|
| <id> | <text> | done / doing this round / carried over / dropped | <commit or file if done; reason if dropped> |

## 2. Where things stand

1. Current baseline: <commit or run>, with the key metrics and their denominators.
2. What was verified this round, what comes from earlier records, what is inference.
3. Open problems, each with a raw example.

## 3. Proposed focus for round <N+1>

1. <One main goal.>
2. <Why this goal comes next.>
3. <What stays out of scope.>

## 4. Proposed acceptance criteria

1. <Metric, denominator, baseline.>
2. <No-regression rule.>

## 5. Decisions needed from the owner

1. <Question, with background and your recommendation.>

## 6. Handoff task status

| ID | Task (from round <N> prompt, kickoff document or review comments) | Status | Evidence or reason |
|---|---|---|---|
| <id> | <text> | done / not done / carried over / dropped | <commit or file if done; reason if dropped> |
