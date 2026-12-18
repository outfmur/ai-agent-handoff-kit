# Example 4: research lane, independent review in an isolated environment

Names of lanes, sessions and files are generic. The pattern comes from a real round; identifying details are removed.

## Background

A research round needed an independent reference judgement for a set of items that the program had left undecided. The reference had to read only the source text and an agreed reference list, without seeing the program's candidates, its output, its scores, or the report.

## What happened

1. The first ordinary review session was checked and turned out to be able to read two areas that were off limits. It was rejected before any material was sent.
2. The review was moved to a temporary session of the coding agent's client, with environment access turned off. Before use, the session was checked for empty history, no parent session, no workspace, no git repository, no project instructions or hooks, disabled connectors, and no tools, resources or templates. Only generic global rules were loaded, and they were checked to contain none of the material.
3. Probes without answers tried to read eight file locations and a preset marker, and checked that content from other sessions was not visible. The one reference list the reviewer was allowed to use was confirmed readable.
4. Each delivery was checked for identity, session, permissions, tool events and a message checksum.
5. One delivery stopped at a format check without a final answer. The failure record was kept, and only that item was resent, with exactly the same material, to a new isolated session. Items that had already returned a valid reply were not redone.
6. The report stated the limit of the isolation: the reviewer ran on the same subscription and model family as the developer, so the setup removed access to forbidden material but did not remove shared model biases.

## Lessons

- "New session" does not mean "isolated session". Check what the session can read before trusting its independence.
- Test isolation with probes that contain no answers, and write down the result of each probe.
- Keep failed deliveries as records. Resending only the failed item avoids silently changing the set of answers.
- Say what the isolation does not cover.

The checklist based on this round is [checklists/independent-review-isolation.md](../../checklists/independent-review-isolation.md).
