# Example 3: question-reading lane, a plan for model use and cost

All numbers in this example are illustrative numbers, replaced for publication. Names of lanes, sessions, services and files are generic.

## Background

The previous round had corrected several misreadings and was accepted. The next round had three tasks in order: push the previous round's commits following the push rules, fill in a missing classification for two kinds of questions, and write a plan (plan only, no model calls) for reading newly posted questions with a model.

## Prompt excerpt (translated and shortened)

> 0. At kickoff, list every open item and suggestion from the previous round's report and review, each marked done (with commit or file), doing this round, or dropped (with reason).
> 1. Push the previous round's commits following the push rules: fetch first, check the commit list, the three-dot diff and full commit messages, push from a temporary worktree branch, open a pull request, merge with a merge commit. Push only those commits and the handoff documents. Stop and ask if the change touches a protected area or the push contains other people's commits. After merging, verify on the code host and the deployment targets.
> 2. Fill in the missing classification for two kinds of questions, following the previous team's classification and flowchart. No special cases for original questions, employers or question keys. At most two attempts.
> 3. Plan only: check the previous team's model trials, check when the daily scheduled jobs actually run, and find time slots that avoid them. Propose how to select and deduplicate new questions, candidate models (choose the cheapest model that can meet the bar), the size, estimated cost and time of a small trial, the daily cost at the daily volume, acceptance and stopping conditions. Do not call any model this round.

## What the report said

- The pushes were merged, and the classification was filled in.
- The plan compared two models and proposed short time slots for calls.
- Model calls: zero.
- The status check listed one blocked item: the latest logs of the hosting service could not be read.

## Review findings

| Check | Finding |
|---|---|
| Focus and scope | On target. The three tasks were done in the required order. |
| Prompt compliance | When the scope of a release grew during the round, the agent stopped and asked the owner for approval, which was the right move. |
| Overreach | Borderline, one item. To get the latest logs, the agent tried to log into the hosting service's console, which the prompt had not authorized. No account was created and no secret was read. The next prompt told the agent not to try console logins again and to stop and tell the owner when a login is needed. |
| Numbers, checked by the reviewer | The merged pull requests were confirmed on the code host directly. The cost projections were recomputed and matched. |
| Average inflated by the first day | The daily average volume was pulled up by the first day of the statistics window, which probably counted old wordings as new. The reviewer asked for the average without the first day and a recalculated daily cost. |
| Time slots too short | The proposed slots were a few minutes each. That is enough for a small trial, but not for a daily run of several hours. The reviewer asked for the concurrency limit and the runtime with concurrency. |
| Cache | One model looked cheaper largely because of a high cache-hit rate in earlier runs. First reads of new questions may not hit the cache as often. |
| Pace | Several rounds were still planned; the reviewer suggested merging two later steps into one round. |

## Follow-up

The next prompt approved a small trial with a hard cost cap per model, no automatic retries, fixed time slots, and a side-by-side comparison of the two models on the same questions. It also asked for the average without the first day, the concurrency check, and no console logins.

## Lessons

- Verify merges on the code host directly, not only from the report.
- Ask for the denominator and the calculation basis of every cost figure; then a reviewer can recompute it quickly.
- Write down explicitly that logging into consoles needs permission, because an agent that wants to finish a blocked item may try.
