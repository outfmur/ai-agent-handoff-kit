# AI Agent Handoff Kit

A practical method for handing long-running work on a large software project to an AI coding agent, one round at a time, and reviewing each round before the next one starts.

It contains a round prompt template, a kickoff document template, a review checklist, a small checker script that verifies the status table at the end of each report, and four sanitized examples from real rounds.

## The problem

Handing a small, self-contained task to a coding agent is easy: describe it, let the agent work, read the result. Taking over a project that has grown for months is different:

- A lot of work has already been done by earlier people or agents. An agent that does not look for it will redo it, or undo decisions that were made for good reasons.
- The work is split into lanes that run in parallel, so one round's output becomes another round's input.
- Sessions are long. As a session grows, the agent drifts from the goal, forgets constraints, or repeats itself, and each step costs more quota.
- The agent's report describes what the agent believes happened. Numbers can be right and still misleading, for example an average pulled up by one unusual day.
- Some actions are hard to undo or cost money: pushing and deploying, calling paid models, writing to a production database, logging into a console.

The method below treats each round as a contract: a complete prompt states the goal, the limits and the acceptance criteria; the agent reports against that contract; a coordinator reviews the report against the original prompt; and the open items are carried into the next round in a written list.

## Roles

| Role | Does |
|---|---|
| Owner | Sets goals and makes rulings; approves paid calls, and anything the rules say must be asked. |
| Coordinator | Writes the complete round prompt, reviews each report against it, keeps the round log, and prepares the next round. Can be a person or an assistant. |
| Coding agent | Does the work in its lane, reports, and writes the next kickoff document. |
| Independent reviewer | After a change round, reruns and checks the result in a new session or subagent. |

## The round loop

```mermaid
flowchart TD
    A[Collect open items from previous report, kickoff and review] --> B[Coordinator writes one complete round prompt]
    B --> C[Agent lists previous open items with status and states this round's focus]
    C --> D{Owner or coordinator confirms focus?}
    D -- no, adjust --> B
    D -- yes --> E[Agent works, running the three checks before each step]
    E --> F{Stop-and-ask situation?}
    F -- yes --> G[Agent stops and writes what it found]
    F -- no --> H[Agent writes report and next kickoff document, each ending with the status table]
    G --> H
    H --> I[check_round.py: is every task in the status table?]
    I --> J[Coordinator reviews report against the original prompt with the checklist]
    J --> K{Change round?}
    K -- yes --> L[Independent review in a new session]
    K -- no --> M[Decision: accept, accept with follow-ups, or send back]
    L --> M
    M --> N[Append entry to the round log]
    N --> A
```

## How each step works, and why

### 1. Write one complete prompt per round

Every round prompt is one self-contained block that can be pasted as is. Building a prompt out of several fragments leads to missing or duplicated instructions. Save longer prompts to a file as well, so the exact text that was sent is still available when the report comes back for review. The template is [templates/round-prompt.md](templates/round-prompt.md).

A round prompt has these parts:

| Part | Purpose |
|---|---|
| Previous round: handoff task status | Forces the agent to account for every open item before starting. |
| Goal and scope | One main goal, what is in scope, and what is out of scope even if it looks related. |
| Inputs and off-limits areas | What to read first, where earlier work is recorded, which folders are read-only, which files must not be read. |
| Deliverables | What to produce and where to put it. |
| Acceptance criteria | Metrics with denominators and a named baseline, a no-regression rule, an overfitting guard, and an attempt limit with revert. |
| Limits and forbidden actions | Paid calls, network, database writes, pushes, console logins. |
| Stop and ask | The situations where the agent must stop and wait. |
| Report | Format, evidence labels, where to write it, and the status table at the end. |
| Standard tail | The three checks and the resource reminders, identical in every round. |

Two kinds of rounds are useful:

- **Discussion rounds.** When the direction is not settled, run a round that only discusses: no code changes, no model calls. Ask the agent to comment on each proposal with evidence and to add its own ideas. Example 2 shows a discussion round in which the agent corrected the coordinator with data.
- **Execution rounds.** When the direction is settled, one round can be allowed to run straight through to the acceptance criteria, trying several methods, with stopping conditions written in advance.

### 2. Start each round by accounting for the previous one

At kickoff the agent lists every task and suggestion from the previous round's prompt, kickoff document, report and review comments, and marks each one done (with commit or file), doing this round, carried over, or dropped (with reason). It then states the round's focus in a few sentences and waits for confirmation before starting, unless the prompt allows it to run straight through.

Why: open items get lost between rounds, especially suggestions made in review comments. A written list at the start makes the loss visible.

### 3. Three checks before every step

The standard tail asks the agent, before each step, to check against the confirmed focus, the memory and the project rules:

1. Has the work drifted from this round's focus?
2. Does it break an instruction in this prompt?
3. Does it repeat work that was already finished earlier? If so, stop at once and reuse the earlier result.

Why: the third check matters most when an agent takes over work from an earlier team. Without it, the new agent tends to rebuild what already exists, and progress is slow.

### 4. Keep lanes and sessions separate

Each lane works in its own git worktree and commits only its own files, by path. Other lanes' worktrees are read-only.

An independent review of a code change runs in a new session or an independent subagent, not in the session that wrote the code. A session that wrote a fix tends to check it the way it built it.

### 5. Report with evidence labels

Reports mark every statement as **verified this round**, **from an earlier record**, or **inference**. Every number comes with its denominator and with raw examples next to it. Each paid call is listed separately with its tokens and cost, so retries do not hide spending.

Both the report and the next kickoff document end with the **handoff task status table**: every task from the prompt, the kickoff document and the review comments, marked done, not done, carried over or dropped, with nothing left out. Done rows name a commit or file; dropped rows give a reason.

### 6. Check the status table mechanically

`tools/check_round.py` reads the numbered tasks from the prompt (and optionally from kickoff documents) and checks the status table at the end of the report:

```bash
python tools/check_round.py prompt.md report.md
python tools/check_round.py prompt.md report.md --kickoff kickoff.md
```

It reports a gap when a task has no row, a status is empty or not one of the four allowed values, a "done" row has no commit or file, or a "dropped" row has no reason. Exit code 0 means no gaps, 1 means gaps were found, 2 means a file could not be read.

The script only checks that records are complete. It cannot tell whether the work drifted from the focus, whether the evidence is real, or whether earlier work was found. That is why every round is still reviewed by the coordinator.

Expected format: section headings are numbered Markdown headings ("## 3. Deliverables") or Chinese section headings ("三、..."), and tasks are numbered or bulleted items under them. Task ids are "section.item", for example "3.2". Files with a UTF-8 byte order mark are read correctly.

### 7. Review the report against the original prompt

The coordinator reads the report next to the exact prompt that was sent, using [checklists/review-checklist.md](checklists/review-checklist.md). The main points:

- Compare item by item with the prompt, the kickoff document and the review comments, and check the status table item by item.
- Recompute important numbers a second way: from raw counts, with an independent formula, or by rerunning. Look at derived numbers such as daily averages and cost projections.
- Keep observations separate from conclusions, and check the evidence labels.
- Check for overreach: pushes, model switches, paid calls, database writes, console logins.
- Confirm external facts, such as a merged pull request, on the service itself.
- For fixes, look for regressions and for fixes that went too far, such as the opposite phrasing of the fixed case now handled wrongly.

After each review, add an entry to a round log: drift from focus, prompt violations, repeated earlier work, overreach, spot-checked numbers, problems found, follow-up, model and quota used. Over time the log shows which instructions work and becomes a record of how the method developed.

### 8. Carry open items into the next round

The next prompt lists the open items from the review, and the next kickoff must account for each of them. Follow-up work that checks a fix goes to a new session.

## Additions from later rounds

In the days after the first release, more rounds added these practices.

### 9. Write stop points and forbidden actions as a checklist

Long sessions lose limits before they lose goals. Put the forbidden actions and the stop-and-ask situations in the prompt as an explicit list, and restate the scope whenever a confirmation uses broad words such as "keep going". See [checklists/stop-and-forbidden-checklist.md](checklists/stop-and-forbidden-checklist.md).

### 10. Test isolation before trusting an independent review

A new session can still inherit project instructions, hooks, connectors or file access. Before sending review material, check the reviewer environment and probe the files it must not read. In one round, the first ordinary review session could read two off-limits areas and was rejected; a temporary session with environment access turned off passed checks and eight file probes. See [checklists/independent-review-isolation.md](checklists/independent-review-isolation.md) and [example 4](examples/rounds/04-isolated-independent-review.md).

### 11. Let the advisor rule and the agent write the next prompt

Once the format is stable, the advisor can send short rulings and suggestions, and the coding agent writes the complete next-round prompt in the agreed format. The advisor then checks the draft against the rulings, because formatting can quietly widen or narrow a ruling. See [templates/rulings-and-next-prompt.md](templates/rulings-and-next-prompt.md).

### 12. Record model, mode, session length and plan with every quota figure

See [templates/session-quota-log.md](templates/session-quota-log.md).

## Sessions, quota and model choice

- **Later observations (same setup: GPT-6.3-Astra in Persistent mode, $200/month ChatGPT plan, one account).** One long continuous session on a research lane ran for about 22 hours of active time, after subtracting a network outage, and used about 57 percentage points of the weekly quota. The next stage on the same lane, started in a fresh session, ran for about 3 hours 12 minutes and used 6 percentage points (from 35% to 29% remaining). These are rough meter readings, and the effect of session length is specific to this model and mode.

- **Session length.** Long sessions drift and cost more. Set a target range for session length in the prompt tail for normal sessions, and start a new session for a new round or an independent review. One project's observations, December 2026, Codex CLI 0.177.3 in VS Code on the $200/month ChatGPT plan, model GPT-6.3-Astra in its Persistent mode (released a few days earlier; it lets one turn keep working for up to a 24-hour time budget): by the time a session had grown to about 800k (the session length Codex shows), it had used only about 1% of the weekly quota, but consumption sped up steadily as the session grew longer; one long first round on a research lane, run start to finish in a single Persistent session over roughly 10 hours, used about 20% of the weekly quota. These are rough readings of the quota meter from one account, not measurements, and other models or modes behave differently. Practical consequence: use Persistent only for a lane that truly needs long unattended work, keep it to one such session at a time, and start a fresh session once it gets long.
- **Machine resources.** If the agent runs on a machine with limited memory, remind it in every prompt to close browsers and pages after use.
- **Model and effort level.** Use a lower effort level or a cheaper model for routine rounds such as small reviews, and keep the stronger setting for hard rounds. Let the agent that does the work look up model prices and earlier model comparisons, and have it report the denominator and basis of each cost figure.
- **Paid calls.** Require approval of the exact amount before any paid call, set a total budget and a lower stop line for each goal, and say that changing sessions does not reset the budget. Start comparisons with the cheapest model, and move to a more expensive one only after the cheap one has been shown to fail on a specific kind of case.
- **Pace.** When progress is slow because rounds are small, merge consecutive small steps into one round, or use a discussion round followed by one execution round.

## What did not work well, and why

| Attempt | What happened | What replaced it |
|---|---|---|
| Relying on the coding agent's built-in memory | The built-in memory held nothing useful for the project, so the agent started rounds without the project's history. | Project memory kept as files in the repository or a separate memory repository, with an index per lane, and a prompt instruction to read it at kickoff. |
| Adding a memory tool on top of file search | A small local trial gave a memory tool several hundred copied notes and a few reworded questions. The group with the tool and the group with plain file search both answered every question correctly, so the tool showed no gain and was not adopted. The trial folder was kept in case plain search later misses earlier work. | Plain search over the memory files, plus the instruction to check earlier work before each step. |
| Rules tuned until the development set looked solved | One round scored almost perfectly on the development set and far lower on the held-out set, and did not improve over its last stages. The development score overstated real performance. | A new sample with one item per source, labelled independently and sealed before the program output is viewed, plus a diagnosis round that attributed each error. |
| Requiring a source quote for every output to suppress unsupported outputs | The agent checked and found that the unsupported outputs could all be located somewhere in the source text, including unrelated page text. A quote check alone did not show that the sentence states a requirement. | Also judge whether the quoted sentence actually states a requirement. |
| Letting the coordinator define metrics from memory | A metric name was restated in a handoff with a narrower meaning than the original, and the narrower version left out part of what the metric measured. The agent found this when asked to review the kickoff document. | Let the agent review the handoff document, and check metric names against what the scoring code actually measures. |
| Trusting a process verdict | An automated pass or fail from a process checker only shows whether process rules were followed, not whether the content is right. | Read the reasons behind a verdict, and review the content against the prompt. |
| Leaving console access unspecified | An agent that could not finish a blocked item tried to log into a hosting console, which had not been authorized. | Write "do not log into consoles unless asked; stop and tell the owner when a login is needed" into the prompt. |

## How to judge whether a round succeeded

1. The status table covers every task, checked with `check_round.py`.
2. The review checklist finds no drift from the focus, no prompt violation, no repeated earlier work and no overreach, or the report itself disclosed them.
3. Acceptance criteria are met on the named baseline, with no regression, and the key numbers were recomputed.
4. Open items are written down for the next round.

A round that stops at a stopping condition and reports it honestly can be accepted even if the target was not reached.

## Quick start

1. Copy [templates/round-prompt.md](templates/round-prompt.md) and fill it in for your next round. Send it as one block and save a copy.
2. Ask the agent to start with the previous round's status list and its statement of focus, and to wait for confirmation.
3. When the report comes back, run `python tools/check_round.py <prompt> <report>` and paste the output into your review notes.
4. Review with [checklists/review-checklist.md](checklists/review-checklist.md) and write a round log entry.
5. Have the agent write the next kickoff document with [templates/kickoff-doc.md](templates/kickoff-doc.md), and use it to write the next prompt.
6. Run the tests: `python -m unittest discover -s tests -v`.

## Contents

| Path | What it is |
|---|---|
| [templates/round-prompt.md](templates/round-prompt.md) | Round prompt template with all parts and the standard tail. |
| [templates/kickoff-doc.md](templates/kickoff-doc.md) | Template for the next round's kickoff document. |
| [templates/rulings-and-next-prompt.md](templates/rulings-and-next-prompt.md) | How the advisor gives rulings and the agent writes the next-round prompt. |
| [templates/session-quota-log.md](templates/session-quota-log.md) | Log template for model, mode, session length, plan and quota. |
| [checklists/review-checklist.md](checklists/review-checklist.md) | Checklist for reviewing one round report, plus a push checklist. |
| [checklists/stop-and-forbidden-checklist.md](checklists/stop-and-forbidden-checklist.md) | Forbidden actions and stop-and-ask situations to put in every prompt. |
| [checklists/independent-review-isolation.md](checklists/independent-review-isolation.md) | Checklist and file probes for isolating an independent reviewer. |
| [tools/check_round.py](tools/check_round.py) | Status-table checker, Python standard library only. Optional checks for duplicate rows and a missing model or quota record. |
| [tests/test_check_round.py](tests/test_check_round.py) | Unit tests for the checker. |
| [examples/synthetic-pass](examples/synthetic-pass) | Synthetic prompt and report with a complete status table (exit code 0). |
| [examples/synthetic-gaps](examples/synthetic-gaps) | Synthetic prompt and report with several gaps (exit code 1). |
| [examples/rounds](examples/rounds) | Four sanitized real rounds: prompt excerpt, report, review findings, follow-up, lessons. |

## About the author

Jeffrey Yang works on AI products, including SerendiPath, a job-application assistant. This kit describes how work on a long-running project was handed to AI coding agents and reviewed round by round.

## License

MIT. See [LICENSE](LICENSE).

## 中文摘要

这份作品讲的是：把一个长期大项目的工作分轮交给 AI 编程代理，并在每轮之后审核。和交接一个小任务不同，接手做了几个月的项目时，代理容易重做前人已经完成的工作，长会话容易跑偏，报告里的数字也可能有误导。做法是每轮给代理一份完整的提示词，写清目标、范围、验收标准和禁止事项；开工时先列出上一轮所有待办的状态；每一步前做三项自查（是否偏离本轮重点、是否违背提示词、是否与已有工作重复）；报告和下一轮开工文档末尾附交接任务完成状态表；审核方对照原提示词逐项审核，数字用第二种方法复算，并检查有没有越权。后来补充了停止点和禁止事项清单、独立审核的空环境隔离检查与文件探针、由审核方给裁定和执行方按格式写下一轮提示词的分工，以及记录模型、模式、会话长度和套餐的额度日志。目录里有提示词模板、开工文档模板、审核清单、检查状态表的脚本和四段脱敏的真实轮次实例。
