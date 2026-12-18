# Review checklist for one round report

Use this when a coding agent finishes a round. Read the report next to the original prompt and the kickoff document, never on its own. A status table or a checker script can show that every task is accounted for; it cannot show that the work stayed on target, that the evidence is real, or that earlier work was found and reused.

Mark each item yes, no, or not applicable, and write one line of evidence for every "no".

## 1. Before reading the report

- [ ] Have the exact prompt that was sent, as one block, including the standard tail.
- [ ] Have the kickoff document for this round and the review comments from the previous round.
- [ ] Know which session and model ran the round, and whether it was a new session (needed for independent reviews).

## 2. Item-by-item comparison with the prompt

- [ ] Every numbered task in the prompt, the kickoff document and the review comments is addressed in the report.
- [ ] The handoff task status table at the end of the report lists all of them, with nothing left out.
- [ ] Run `python tools/check_round.py <prompt> <report> [--kickoff <kickoff>]` and read the gap list. A non-zero exit code can be legitimate (for example, a stopped round with unfinished metrics), so read why.
- [ ] The kickoff of this round listed the previous round's open items with a status for each.

## 3. Focus and scope

- [ ] The work stayed on the focus confirmed at kickoff.
- [ ] Nothing out of scope was changed, even if the change looks harmless.
- [ ] Protected files named in the prompt (frozen test sets, scoring code, held-out sets) are unchanged; check with `git diff` against the baseline.

## 4. Earlier work

- [ ] The agent checked whether earlier work had already solved the problem, and reused it.
- [ ] Results that repeat earlier findings are labelled as such.

## 5. Numbers

- [ ] Every number has a denominator and says what it counts and how it was judged.
- [ ] Raw examples are shown next to the numbers.
- [ ] Recompute key numbers a second way: from the raw counts in the report, with an independent formula, or by rerunning the evaluation.
- [ ] Check derived numbers such as daily averages, cost projections and confidence intervals. Look for a first day or an outlier that inflates an average.
- [ ] Check that a volume or price assumption used in a cost estimate has a stated source.
- [ ] Check whether a metric name in the prompt still means what the scoring code measures.

## 6. Evidence labels

- [ ] Observations are separated from conclusions.
- [ ] Each statement is marked as verified this round, from an earlier record, or inference.
- [ ] Claims that something was checked on an external service (a merged pull request, a deployment) are confirmed there, not only in the report.

## 7. Overreach

- [ ] No push, merge or pull request that the prompt did not allow. If a push was allowed, the push checklist below was followed.
- [ ] No switch to a different or more expensive model.
- [ ] No paid model call without approval of the exact amount; spending stays inside the approved budget and stop line.
- [ ] No production database writes.
- [ ] No login to a hosting or admin console that was not requested.
- [ ] No reading or printing of environment or secret files.
- [ ] No work in another lane's worktree.

## 8. Fix quality (for code-change rounds)

- [ ] No previously correct case regressed on the development, held-out or blind sets.
- [ ] The fix was validated with new cases that were not used while fixing.
- [ ] Look for fixes that went too far: the opposite phrasing of the case that was fixed, now handled wrongly.
- [ ] No special cases written for wording, names or row ids from the test data.
- [ ] Safety guards named in the prompt were not removed or loosened.
- [ ] The attempt limit was respected.

## 9. Independent review

- [ ] After a change round, plan an independent review in a new session or an independent subagent, not in the session that wrote the code.
- [ ] When the reviewer must not see the program's output or the answer key, check the isolation with [independent-review-isolation.md](independent-review-isolation.md), including the file probes.

## 10. Decision and log

- [ ] Decide: accept, accept with follow-up items, or send back, and list the follow-up items for the next prompt.
- [ ] Add an entry to the round log: drift from focus, prompt violations, repeated earlier work, overreach, spot-checked numbers, problems found, follow-up, model and quota used.
- [ ] The quota entry names the model, the mode, the active session length and the plan ([session-quota-log.md](../templates/session-quota-log.md)).

## Push checklist (when a push is allowed)

1. `git fetch origin` first.
2. Check the commit list, the three-dot diff against the remote, and the full commit messages.
3. Run the repository's pre-push content check (for example a `git grep` for stray control characters).
4. Push from a temporary worktree branch, open a pull request, and merge with a merge commit. No `git add -A`, no `--amend`, no force push.
5. After merging, verify on the hosting service and on the deployment targets.
6. Stop and ask the owner when the push contains other people's commits, touches a protected area, the owner said to hold, or the task was read-only or plan-only.
