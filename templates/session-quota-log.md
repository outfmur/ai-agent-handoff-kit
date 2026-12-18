# Session and quota log

Quota behaviour depends on the model, the mode, the session length and the plan. A quota figure without these four is hard to compare or reuse, so record them for every round.

## One row per round

| Date | Lane and round | Model | Mode or effort | Plan | Session (new or continued) | Active run time | Pauses (network, breaks) | Context window used | Weekly quota at start | Weekly quota at end | Other sessions running at the same time | Paid project calls and cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| <date> | <lane, round> | <model name> | <for example Persistent, high> | <plan name> | <new / continued> | <hours and minutes> | <duration and cause> | <used / total> | <%> | <%> | <none / which> | <count, cost> |

## Rules for reading the numbers

1. Subtract pauses from the clock time to get active run time, and say how the pause length was found.
2. If another session ran in parallel on the same account, the quota meter shows both. Say so, and give the share you attribute to this session only as an estimate.
3. Cumulative token counts often include repeated cached input. Do not present them as new text or as cost.
4. Quota meter readings are rough readings from one account. Say this when publishing them.
5. Do not generalise from one model and mode to others.

## Example (one project's observations, December 2026)

| Lane and round | Model | Mode | Plan | Active run time | Weekly quota change |
|---|---|---|---|---|---|
| Research lane, long continuous session | GPT-6.3-Astra | Persistent | $200/month ChatGPT plan | about 22 hours | about 57 percentage points |
| Research lane, next stage | GPT-6.3-Astra | Persistent | $200/month ChatGPT plan | about 3 hours 12 minutes | 6 percentage points (35% to 29%) |
| Question-reading lane, parallel with the long session | GPT-6.3-Astra | high | $200/month ChatGPT plan | about 50 minutes | about 2 percentage points, not separable from the parallel session |

These are readings from one account. The long session's consumption grew with its length, which is specific to GPT-6.3-Astra in Persistent mode.
