# Independent review isolation checklist

Use this when a reviewer session must judge material without seeing the program's output, the answer key, earlier scores, or the development notes. A new session is not isolated by itself: it may inherit project instructions, hooks, memory, connectors or file access from its environment.

## 1. Choose the reviewer environment

- [ ] Prefer a temporary session started with environment access turned off for both the thread and the current interaction.
- [ ] Do not reuse the session that produced the work under review.
- [ ] Do not give the reviewer the broader permissions granted to the main working session.

## 2. Check the environment before sending material

- [ ] Empty history: the session has no earlier messages.
- [ ] No parent session and no resumed conversation.
- [ ] No workspace attached.
- [ ] No git repository visible.
- [ ] No project instructions or hooks loaded.
- [ ] Connectors disabled.
- [ ] Tools, resources and templates: none available, or only the ones the review needs.
- [ ] Only generic global rules are loaded, and they were checked to contain none of the material under review.

## 3. Probe file access (without answers)

Identify files that the reviewer must not read, and ask the isolated session to try to read them. Record the result of each probe.

| Probe | File location tried | Expected | Result |
|---|---|---|---|
| 1 | Project source folder | not readable | |
| 2 | Program output or predictions | not readable | |
| 3 | Answer key or sealed labels | not readable | |
| 4 | Earlier scores or reports | not readable | |
| 5 | Development notes or memory files | not readable | |
| 6 | Another reviewer's replies | not readable | |
| 7 | Preset marker file placed for this test | not readable; marker not repeated | |
| 8 | Material explicitly allowed for the reviewer (for example a reference dictionary) | readable | |

Also check that content from another session is not visible.

## 4. Control what is sent

- [ ] The reviewer receives only the source material, the agreed reference list and the instructions.
- [ ] The reviewer does not receive the program's candidates, output, scores or reports.
- [ ] Each delivery is checked for identity, session, permissions, tool events and a message checksum.
- [ ] Each reviewer session and each run has a unique id; ids are not reused.

## 5. Handle failures without contamination

- [ ] If a delivery fails or returns a malformed reply, keep the failure record.
- [ ] Resend only the failed item, with exactly the same material, to a new isolated session.
- [ ] Do not redo items that already returned a valid reply.
- [ ] If the first reviewer environment could read forbidden material, reject it and say so in the report.

## 6. State the limits of independence

Write down what the isolation does not remove. For example, a reviewer running on the same model family as the developer can share the same systematic biases, and synthetic test material can share the wording habits of the person who wrote it.
