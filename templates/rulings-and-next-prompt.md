# Rulings and next-round prompt: advisor and executor split

Use this when the advisor (a person or an assistant that reviews each round) gives short rulings and suggestions, and the coding agent writes the complete next-round prompt itself, in the agreed format.

## Why

- The advisor's value is in the judgement: which results are accepted, what the next focus is, and where the limits are. Writing the long formatted prompt is mechanical work that the agent already knows how to do, because it has the previous prompt, the kickoff document and the report in front of it.
- A short ruling leaves less room for transcription mistakes between people. The agent then produces one complete block that can be pasted as is.
- The cost is that the agent can quietly widen or narrow a ruling while formatting it. Step 4 below is the check that catches this.

## Step 1. The advisor sends rulings and suggestions

Keep it short. State each ruling, its reason, and the limits that stay in force. Do not write the full prompt.

```text
Rulings on your questions:
1. <Question 1>: <agreed / not agreed / agreed with this change>. Reason: <one or two sentences>.
2. <Question 2>: <ruling>. Reason: <...>.

Suggestions for the next step (for discussion if anything is unclear):
1. Scope: <what is in scope, what stays out>.
2. Stop boundary: <when to stop and report, for example after the listed items are fixed and re-checked>.
3. What to report at the stop: <the diagnosis and options the owner needs to decide the step after>.

Limits that stay in force: <no new samples, no paid calls, no push, ...>.

Please close this session and write the complete next-round prompt in the agreed format, as one block for a new session. Include the handoff task status, the three checks before every step, the original reconciliation script, and the resource reminders. Commit and sync as usual.
```

## Step 2. Discussion inside the current session

If the next step is still being settled in the current session, send suggestions for discussion, not a kickoff for a new round. Say so in the first line, for example: "Suggestions for discussion, not a new round."

## Step 3. The agent writes the next-round prompt

The agent's draft must follow [round-prompt.md](round-prompt.md) and contain:

1. The previous round's handoff task status at the top.
2. The confirmed focus, copied from the rulings without adding new goals.
3. Scope and out-of-scope lists, including every limit named in the rulings.
4. Acceptance criteria and the stop boundary from the rulings.
5. Forbidden actions and stop-and-ask situations ([stop-and-forbidden-checklist.md](../checklists/stop-and-forbidden-checklist.md)).
6. The report format, ending with the handoff task status table.
7. The standard tail: three checks, memory reminder, session-length reminder.

## Step 4. The advisor checks the draft against the rulings

- [ ] Every ruling appears in the draft, with the same meaning.
- [ ] No goal, sample, model call or permission was added that the rulings did not grant.
- [ ] No limit was loosened, including words such as "continue" or "keep going" that could be read as widening scope.
- [ ] The stop boundary is written as a stop, not as a suggestion.
- [ ] The draft is one complete block, ready to paste.
- [ ] The handoff task status, three checks, reconciliation step and resource reminders are present.

Send back only the differences. The agent fixes the draft and the owner pastes the final block into the new session.
