# Example 2: job-matching lane, a discussion round before building

All numbers in this example are illustrative numbers, replaced for publication. Names of lanes, sessions and files are generic.

## Background

The first round on reading job requirements correctly scored very high on the development set and much lower on the held-out set, and it stopped at a pre-agreed stopping point. The second round was an offline diagnosis on a new sample. The owner then decided to discuss direction with the agent before building, and only afterwards to do the work in one go, allowing several methods to be tried.

## Prompt excerpt (translated and shortened)

> The round 2 diagnosis report has been reviewed and accepted. Next, discuss direction only; do not start yet. This round is discussion only: no code changes, no model calls, no new samples, no opening the first held-out set. Read-only statistics on existing material are allowed.
>
> Our current views are below. Comment on each one, agreeing, disagreeing or modifying, with reasons and evidence:
> 1. The ceiling of the standard itself. If agreement between labellers is itself below the target, the target is above the ceiling. Estimate labelling agreement from existing material.
> 2. Division of work between rules and a model. ...
> 3. Attach a source quote to every output and check it by program, deleting outputs whose quote cannot be found. Is this feasible, and could it delete correct outputs?
> ...
> 8. Your own other ideas. Think independently, even if your ideas differ completely from ours.
>
> Write a discussion memo, commit it locally, do not push. Mark every statement as verified this round, from an earlier record, or inference. List the questions that need a decision, each with background and your recommendation. Then stop and wait for discussion.

## Review findings

| Check | Finding |
|---|---|
| Focus and scope | On target. Discussion only; no code change, no model call, no new sample, held-out set not opened. |
| Repeated earlier work | Actively avoided. The agent found an earlier model experiment by the previous team and did not rerun it. |
| Overreach | None. Local commit only. |
| Numbers | A reported confidence interval was recomputed by the reviewer with the Wilson formula and matched. |
| The agent corrected the coordinator | The coordinator had proposed requiring a source quote for every output to suppress unsupported outputs. The agent checked the previous round's unsupported outputs and found that every one of them could be located in the source text, including page text such as "Follow us on social media". A source check alone is not enough; the system also has to judge whether the quoted sentence states a requirement for the applicant. |
| A misread number | A figure the coordinator had read as a labelling-agreement ceiling turned out to measure something else: how many answers kept their score after the reference labels changed. Direct comparison of the two label sets gave a different agreement level. |
| Unsupported assumption | The memo estimated daily running cost with a daily volume that had no stated source. The owner corrected it with the actual daily volume, and the next prompt asked for the cost to be recalculated at two realistic volumes. |

## Follow-up

- The owner approved the memo's decisions.
- The next prompt turned the decisions into an execution round: two mutually invisible sessions label independently and blind, a third session arbitrates, labels are sealed before program output is seen, the formal evaluation set is used once, and the budget and stop line are restated.

## Lessons

- Separate a discussion round from a building round when the direction is not settled. A memo is cheap compared with a build in the wrong direction.
- Ask the agent to criticize the coordinator's proposals and to add its own ideas. In this round the agent corrected the coordinator with data.
- Ask for the source of every volume or price assumption used in a cost estimate.
