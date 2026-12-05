# Why wrong answers tempt

Most wrong options on this exam are not silly. They are things a reasonable engineer might try first, and each one fails for a reason that repeats across domains. This page sorts those reasons into nine types. Learn the types, then practice naming the type of each wrong option you meet in practice questions. Once you can say "that's a polite request" or "that's a bigger hammer", you can drop an option in seconds and spend your time on the two that are left. The examples are wrong beliefs taken from our trap notes, with the task statement in brackets.

## 1. The polite request

**What it is.** The option asks the model to behave, through a prompt, where the requirement needs code to enforce it.

**How to spot it.** "Add a rule to the system prompt", "tell the agent to…", "instruct it to be careful", "with examples". The scenario uses words like *never*, *always*, *every time*, *compliance*, money or security.

**Usual better answer.** A hook, a prerequisite gate, a tools list or managed settings: something that runs every time. Prompts guide; code guarantees.

**Examples.**
- "A strongly worded system-prompt rule with examples guarantees the agent will never refund more than the limit." [1.5]
- "A read-only subagent with no tools set is safe, provided its prompt tells it not to edit files." [1.3]
- "If I commit one identical CLAUDE.md to each repository, every developer is forced to follow compliance rules they can't delete." [3.1]

**Close cousin: the late gate.** The guard is real code, but it runs after the action. "A `PostToolUse` hook on `process_refund` can serve as a safety net that re-checks verification and reverses a bad refund." [1.4] `PostToolUse` cannot undo anything. Block in `PreToolUse`.

## 2. The bigger hammer

**What it is.** The option throws more capacity at the problem: a larger model, a bigger context window, a higher token limit, more retries.

**How to spot it.** "Upgrade to", "a model with a larger context window", "raise the limit", "a more powerful tier".

**Usual better answer.** Change the structure. Split the work into passes, keep facts outside the summarized history, save notes to files, or route the record to a person. Anthropic says recall drops as context grows, in all models to different degrees (context rot). More room does not bring back attention.

**Examples.**
- "A bigger context window fixes the cross-file issues missed in a large review, since the whole diff now fits." [1.6]
- "Switching to a model with a bigger context window solves summaries that drop amounts and dates, since summarizing can begin far later." [5.1]
- "If a required field is still blank after many retries, a tighter schema, a clearer scan or a larger model will fill it in the end." [4.4]

## 3. The new moving part

**What it is.** The option adds a component (a classifier, an orchestrator, a merged tool, a custom server, more subagents) when a small change to what already exists fixes the cause.

**How to spot it.** "Build", "add a routing layer", "introduce a classifier", "write a custom server", "run all subagents for every request". The option sounds like an architecture upgrade.

**Usual better answer.** The cheap fix at the cause: write fuller tool descriptions, reuse a community MCP server, let the coordinator call only what it needs, use a fixed chain when the steps never vary.

**Examples.**
- Adding a routing classifier as the first fix for tool selection. [2.1]
- Offering a routing classifier as the fix for a compliance problem inside one agent. [1.4]
- "An orchestrator that plans subtasks for every input is always the sturdier design, even if the steps never vary." [1.6]

## 4. The handy proxy

**What it is.** The option reads a signal that is easy to check but is not the signal that matters.

**How to spot it.** The deciding signal is text content, a turn counter, mood, recency, the most common style, or one overall number.

**Usual better answer.** Read the real signal: `stop_reason`, the customer's explicit request, a unique identifier, the written standard, per-segment accuracy.

**Examples.**
- "Once the assistant's reply includes some text, the task is finished and the loop may end." [1.1]
- "An obviously angry or annoyed customer should be escalated, since negative sentiment proves a human is needed." [5.2]
- "A high overall accuracy, such as 97%, proves we can cut human review across the entire pipeline." [5.5]

## 5. The false all-clear

**What it is.** The option treats "no error" as "correct". It either hides a failure so the pipeline looks healthy, or trusts a structural pass as proof that the content is right.

**How to spot it.** "Return an empty result so the pipeline continues", "catch and log", "mark the job done", "the output passed schema validation". Also its mirror: flagging a valid empty result as an error.

**Usual better answer.** Report failures with context (category, what was tried, partial results, alternatives). Treat schema checks as structure only and add your own semantic checks. Accept a valid empty result as an answer.

**Examples.**
- "If a source is unreachable, returning an empty success is the safe option, because the pipeline keeps going without errors." [5.3]
- "Putting a try/except around a failing transformation, and logging the bad records, is a fine way to deal with an edge case." [3.5]
- "If all extracted records pass strict schema validation, the extraction must be right." [4.3]

## 6. The author grades the work

**What it is.** The option asks the same session, or the same reasoning, that produced the work to check it.

**How to spot it.** "Ask the session to re-examine its design", "raise extended thinking", "resume the subagent that wrote it and ask for a review", "Claude writes the tests too".

**Usual better answer.** A reviewer with a fresh context: a new session or subagent that never saw the author's reasoning. Expected outputs come from you, not from the agent that wrote the code.

**Examples.**
- "Raising extended thinking, or telling the session that wrote the code to critically re-examine its design choices, is as good as an independent review." [4.6]
- "The session that wrote the code makes the best reviewer, since it already knows the change." [3.6]
- "I get independent verification if Claude writes the code and also its own unit tests, using expected outputs from my prompt." [3.5]

## 7. The self-reported score

**What it is.** The option filters, routes or escalates on the model's own confidence, or asks the model to "be confident" or "be conservative".

**How to spot it.** "Only report high-confidence findings", "escalate when confidence is below X", "use the 0.9 score as the threshold".

**Usual better answer.** Explicit criteria with concrete examples. If you route by score, calibrate thresholds against a labeled set first, and keep sampling what gets auto-accepted.

**Examples.**
- "Telling a noisy reviewer to be conservative, or to report only findings it is highly confident about, will lower its false positives." [4.1]
- "If the model reports 0.9 confidence, the field is right 90% of the time, so I can use the score as a threshold as is." [5.5]
- Confidence scores the model reports about itself are a reliable signal for escalation. [5.2]

## 8. The lossy shortcut

**What it is.** The option saves tokens or simplifies output by squeezing exact facts into something fuzzier: a summary, a truncation, an average, a reworded voice, a bare reference list.

**How to spot it.** "Summarize the history", "keep the first N characters", "have a model summarize the result", "average the two figures", "restate in one voice", "list the documents read", "/compact with focus instructions".

**Usual better answer.** Keep exact values in structure: a case-facts block, fields parsed by code, a notes file, claim-to-source mappings, both conflicting values with dates.

**Examples.**
- "Keeping just the first 1,000 characters of each long tool output, or having another model summarize it, trims as well as picking fields does." [5.1]
- "Averaging two credible figures that conflict and citing both sources gives a fair middle ground." [5.6]
- "Running /compact with focus instructions is enough to keep an exact configuration value safe." [5.4]

## 9. The reset button

**What it is.** The option overreacts: it throws away good work, starts everything over, or removes a useful thing because part of it misbehaved.

**How to spot it.** "Halt the workflow", "rerun all subagents", "resubmit the whole batch", "re-explore the whole codebase", "remove the tool", "drop the examples", "restart the session".

**Usual better answer.** Keep what worked and fix only the broken part: resume from the manifest, resubmit just the failed `custom_id`s, name the changed files, make the examples more varied, improve the description.

**Examples.**
- "Since hiding errors is wrong, the careful fix is to stop the whole workflow the moment any single subagent fails." [5.3]
- "After the coordinator crashes, the safest way to recover is to rerun all subagents from the start." [5.4]
- "If a few requests fail, I should send the whole batch again, or change the failed requests inside the existing batch." [4.5]

## Elimination checklist

1. Does the requirement say *never* or *always*, or involve money or security? Drop any option that only changes the prompt.
2. Does the option add capacity (model, window, retries) or a new component? Check whether a cheaper fix at the cause exists first.
3. Does the deciding signal match the real one (`stop_reason`, an explicit request, a unique ID, a written standard)? Drop proxies.
4. Does the option hide a failure, or treat a schema pass as correctness? Drop it.
5. Does the same context that made the work also check it, or does a raw confidence score decide? Drop it.
6. Does the option lose exact facts or throw away finished work? Prefer the one that keeps both.

[← Study guide](README.md)
