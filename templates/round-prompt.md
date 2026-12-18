# Round prompt template

Copy this whole file into one block and fill in every section. Give the agent the complete prompt in one piece; assembling a prompt from several pasted fragments is a common source of mistakes.

Text in angle brackets is a placeholder. Lines marked *(optional)* can be removed when they do not apply. Keep the standard tail at the end unchanged, so every round ends the same way.

Task numbering matters for the checker: write section headings as numbered Markdown headings ("## 1. ...") or Chinese section headings ("一、..."), and write tasks as numbered or bulleted items under them. tools/check_round.py reads tasks this way and expects the report's status table to use ids such as "3.2".

---

[<new session | same session> | <work lane>: <short round name>, round <N>]

## 0. Previous round: handoff task status

- List every task and suggestion from the previous round's prompt, kickoff document, report and review comments.
- Mark each one: done (with commit or file), doing this round, carried over, or dropped (with reason).
- Then state this round's focus in two or three sentences and wait for confirmation before starting. (Remove the wait if the round is allowed to run straight through to acceptance.)

## 1. Goal and scope

1. <The single main goal of this round, in one sentence.>
2. <What is in scope.>
3. <What is out of scope, even if it looks related.>
4. Order of work, if order matters: <step A, then step B>.

## 2. Inputs and off-limits areas

1. Read first: <project context, rules file, memory index, previous report, previous review>.
2. Check whether earlier work already solved this, and reuse it if so.
3. Work only in <worktree or folder>. Other lanes are read-only.
4. Do not read environment files or secret files. Never print secret values.

## 3. Deliverables

1. <Code, document, plan or review report, with where it goes.>
2. <Evidence files: test output, rerun results, raw examples.>
3. Next-round kickoff document, based on templates/kickoff-doc.md. *(optional)*

## 4. Acceptance criteria

1. <Metric, with its denominator and the baseline commit or run it is compared against.>
2. No regression: <what must not get worse, measured how>.
3. Overfitting guard: <for example, validate with new synthetic cases the fix did not see; no special cases for wording, names or row ids from the test data>.
4. Attempt limit: at most <2> attempts; if acceptance is not reached, revert this round's changes with git revert and explain in the report.

## 5. Limits and forbidden actions

1. No paid model calls without approval of the exact amount. Budget for this goal: <amount>, stop at <amount>.
2. No network access, no production database writes, no logging into consoles unless asked.
3. Commit locally by path. No push unless this prompt allows it. If pushing is allowed, follow the push checklist in checklists/review-checklist.md.
4. Keep tests marked to skip paid or network calls: <marker>.

## 6. Stop and ask

Stop, write what you found into the report, and wait, when:

1. a paid model call, a push, a database write or a login would be needed and is not approved here;
2. the scope would have to grow beyond section 1;
3. the acceptance criteria conflict with each other or with an earlier ruling;
4. you are unsure whether some content may be shared.

## 7. Report

1. Write the report to <path; outside the work area if it must not be committed>.
2. Mark every statement as verified this round, from an earlier record, or inference.
3. Give every number with its denominator, and put raw examples next to the numbers.
4. List each paid call separately with tokens and cost. *(optional)*
5. Run tools/check_round.py on this prompt and the report, and paste its exit code and raw output at the end.
6. Record the model, mode, active session length, plan, and weekly quota at start and end.
7. End with the handoff task status table below.

### Handoff task status

| ID | Task (from this prompt, the kickoff document or review comments) | Status | Evidence or reason |
|---|---|---|---|
| 1.1 | <task text> | done / not done / carried over / dropped | <commit or file if done; reason if dropped or not done> |

Include every task from this prompt, the kickoff document and the review comments. Leave nothing out.

---

Before each step, check three things against the confirmed focus of this round, the memory and the project rules:
1. Has the work drifted from this round's focus?
2. Does it break an instruction in this prompt?
3. Does it repeat work that was already finished earlier? If so, stop at once and reuse the earlier result.

Mind memory use, and close browsers or pages when you are done with them. This machine has <N> GB of memory.
Keep the session length between <lower> and <upper>. *(Only for non-persistent sessions.)*
