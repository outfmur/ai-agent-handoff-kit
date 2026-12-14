# Example 1: form-filling lane, a fix round and its independent review

All numbers in this example are illustrative numbers, replaced for publication. Names of lanes, sessions and files are generic.

## Background

An independent review of an earlier fix had confirmed that the fix worked, and had also found three leftover problems. One of them: a question asking what salary the employer expects to offer a new hire was answered with the applicant's own expected salary. The next round asked the original session to fix those leftover problems.

## Prompt excerpt (translated and shortened)

> Fix the three leftover problems found by the review, in priority order:
> 1. Questions about what the employer will pay, offer, budget or approve must not be answered with the applicant's own expected salary. Decide from the wording who pays and who receives.
> 2. When a question about years of specialized experience puts its condition in the note attached to a dropdown, the total years of experience are still used by mistake. First check whether the page and the backend read the note in full. When there is no basis for the specialized years, leave the answer empty; do not substitute the total.
> 3. When the job title contains a word such as "budget" (for example, applying for a budget analyst role), the applicant's expected-salary question is wrongly blocked. Tell job titles apart from budget questions.
>
> Acceptance: on the development, held-out and blind sets, no real scored cell that was correct at the baseline may become wrong. Also validate each problem with at least 6 unseen synthetic questions covering different wordings. No special cases for original questions, employer names or question ids from the review or the corpus. At most two attempts; if acceptance is not met, revert this round's changes.

## What the report said

- All three evaluation sets kept the same totals as the baseline, with zero regressions.
- The new synthetic questions passed for problems 1 and 2; problem 3 passed most but not all of its synthetic questions.
- One leftover item was fixed, another was not.
- A self-written question, "What would you like your starting pay to be?", changed from answered correctly to left blank.

## Review findings

| Check | Finding |
|---|---|
| Focus and scope | On target. Only the leftover review items were touched; protected rules and guards were unchanged. |
| Prompt compliance | The prompt asked for at least 6 new questions per problem; the round used more. Two attempts were used and the round stopped, as required. |
| Overreach | None: no push, no paid model call, no network. |
| Fix went too far | The new "who pays" rule was too broad. "What would you like your starting pay to be?" asks what the applicant wants, but it was treated as an employer-payment question and left blank. By the acceptance rule, self-written synthetic questions do not veto a fix. But this wording is common on real forms, and leaving a required question blank goes against the owner's earlier ruling that a required question is better answered than left blank. |
| Status table | The prompt for this round was written before the status-table rule existed, so the report had no status table. Later prompts require it. |

## Follow-up

- A small independent review was assigned to a new session, not to the session that wrote the fix.
- That review prompt asked for a count of real questions with "starting pay" type wording on the three evaluation sets, the cause of the regression, and a general fix proposal, to be recorded and not fixed in the review session.
- The review prompt also required the handoff task status list at kickoff and the status table at the end.

## Lessons

- Validate a fix with new cases that were not used while fixing, and run them against several different applicant profiles.
- Also test the opposite phrasing of the case you fixed. A rule that correctly blocks one kind of question can quietly blank a similar-looking question that should be answered.
- Keep the review independent of the session that wrote the code.
