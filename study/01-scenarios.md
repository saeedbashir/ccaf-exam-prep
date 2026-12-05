# The six scenarios

The exam groups its questions under six scenarios. Each scenario is a short story about a system, followed by several questions on it. The scenario tells you which task statements are likely in play, so you can load the right rules before you read the options. Use this page in two ways. Before the exam, read each scenario's table and make sure every "think…" line makes sense to you. During practice, when you see a scenario name, recall its main tasks first, then read the question. The task counts below come from our own 132-question mock set, tagged by scenario and task statement. They show where each scenario tends to draw from. They are not official weights.

## Summary

| Scenario | Main tasks (most questions first) | Mock questions |
|---|---|---|
| [Customer support agent](#customer-support-agent) | 1.4 gates and handoff, 2.2 MCP errors, 5.2 escalation, 1.5 hooks, 5.1 long conversations | 20 |
| [Code generation with Claude Code](#code-generation-with-claude-code) | 1.7 sessions, 3.4 plan mode, 2.4 MCP setup, 2.5 built-in tools, 3.2 commands and skills, 3.3 path rules, 5.4 large codebases | 30 |
| [Multi-agent research system](#multi-agent-research-system) | 1.2 coordinator, 5.6 provenance, 1.3 spawning subagents, 5.3 error spread | 17 |
| [Developer productivity tools](#developer-productivity-tools) | 2.4 MCP setup, 1.1 agentic loop, 3.1 CLAUDE.md, 3.2 commands and skills, then a wide spread | 21 |
| [Claude Code in CI/CD](#claude-code-in-cicd) | 3.6 headless CI, 4.1 review criteria, 4.6 independent review | 23 |
| [Structured data extraction](#structured-data-extraction) | 4.2 few-shot, 4.3 tool use and schemas, 4.4 validation and retry, 5.5 human review | 21 |

Task statement names used on this page:

| Code | Task statement | Code | Task statement |
|---|---|---|---|
| 1.1 | Agentic loop and `stop_reason` | 3.1 | CLAUDE.md hierarchy |
| 1.2 | Coordinator and subagents | 3.2 | Slash commands and skills |
| 1.3 | Spawning subagents and passing context | 3.3 | Path-scoped rules |
| 1.4 | Prerequisite gates and human handoff | 3.4 | Plan mode or direct execution |
| 1.5 | Agent SDK hooks | 3.5 | Iterative refinement |
| 1.6 | Prompt chains or adaptive decomposition | 3.6 | Headless Claude Code in CI |
| 1.7 | Resume, fork or start fresh | 4.1 | Review criteria |
| 2.1 | Tool descriptions | 4.2 | Few-shot examples |
| 2.2 | Structured MCP errors | 4.3 | Tool use and JSON schemas |
| 2.3 | Tool scoping and `tool_choice` | 4.4 | Validation and retry |
| 2.4 | MCP setup in Claude Code | 4.5 | Message Batches API |
| 2.5 | Grep, Glob, Read, Write, Edit, Bash | 4.6 | Independent and multi-pass review |
| 5.1 | Key facts in long conversations | 5.4 | Large codebase context |
| 5.2 | Escalation and ambiguity | 5.5 | Human review and calibration |
| 5.3 | Error spread in multi-agent systems | 5.6 | Provenance in synthesis |

## Customer support agent

An agent talks to customers and acts on their accounts: it looks up orders, issues refunds and hands hard cases to people. Money and policy are involved, so the exam keeps asking where code must enforce a rule and where the model may decide. Questions also cover tool errors, when to escalate and how to keep exact facts across a long chat.

Mostly draws on 1.4 (4 questions), 2.2 (3), 5.2 (3), 1.5 (2) and 5.1 (2), with single questions from 1.1, 1.7, 2.1, 2.3, 4.2 and 4.5.

| If the question says… | Think… | Task |
|---|---|---|
| "must never", "every time", a refund limit, identity check before money moves | Enforce in code: a `PreToolUse` hook or prerequisite gate, not a system prompt rule | 1.4, 1.5 |
| A hook records "verified" or tries to undo a refund | Record success in `PostToolUse`; block in `PreToolUse`. `PostToolUse` cannot undo an action | 1.4 |
| The customer asks for a human | Hand off at once, even if the issue looks easy | 5.2 |
| The customer is angry but the issue is simple | Acknowledge, solve it, offer a human. Sentiment is not a trigger | 5.2 |
| Policy does not cover the request | Neither refuse nor approve: escalate to someone with authority | 5.2 |
| A lookup returns several matching customers | Ask for another identifier; never pick the newest or fullest record | 5.2 |
| Amounts or dates go missing after the chat is summarized | Keep a persistent case-facts block outside the summarized history | 5.1 |
| A tool fails, or a search finds nothing | Return `isError: true` with a category and `isRetryable`; a valid empty result is a success, not an error | 2.2 |

## Code generation with Claude Code

A developer uses Claude Code day to day on a real repository: planning changes, editing files, resuming work and sharing setup with the team. This is the largest scenario in our mock set and the most spread out. Expect questions on which mode, which tool, which config file and which session to use.

Mostly draws on 1.7 (4 questions), 3.4 (4), 2.4 (3), 2.5 (3), 3.2 (3), 3.3 (3) and 5.4 (3), then 3.1 (2), 3.5 (2) and single questions from 1.3, 4.1 and 4.6.

| If the question says… | Think… | Task |
|---|---|---|
| A restructure, several valid approaches, many files | Plan mode first, then direct execution once the plan is approved | 3.4 |
| A one-function fix with a clear stack trace | Direct execution; plan mode is overhead | 3.4 |
| Files changed since the session you want to resume | Name the changed files when you resume; if most old tool results are stale, start fresh from a summary | 1.7 |
| Get back to a specific earlier session | `--resume` with its name or ID; `--continue` only takes the most recent | 1.7 |
| Find callers vs find files by name | Grep searches contents; Glob matches paths | 2.5 |
| Edit fails because the anchor is not unique | Add context to `old_string`; if it still matches more than once, Read then Write the full file | 2.5 |
| Conventions for one file type, or test files spread across folders | A path-scoped rule in `.claude/rules/` with a `paths` glob such as `**/*.test.tsx` | 3.3 |
| Recall drifts to "typical patterns" in a long session | Notes files the agent rereads, and subagents for noisy exploration; not a bigger model | 5.4 |

## Multi-agent research system

A coordinator splits a research question across subagents (web search, document analysis, synthesis) and combines what comes back. Questions test the hub-and-spoke pattern, what a subagent can and cannot see, how failures travel, and how claims keep their sources.

Mostly draws on 1.2 (5 questions), 5.6 (3), 1.3 (2) and 5.3 (2), with single questions from 2.1, 2.3, 4.6, 5.1 and 5.4.

| If the question says… | Think… | Task |
|---|---|---|
| The report misses whole parts of the topic, but each subagent did its job | The coordinator split the topic too narrowly; fix the decomposition | 1.2 |
| A subagent ignores a choice the user made earlier | Subagents start fresh; the coordinator must put it in the spawn prompt | 1.2, 1.3 |
| Simple queries are slow because every subagent runs | The coordinator calls only the subagents a query needs | 1.2 |
| Independent subtasks run one after another | Several Task calls in one coordinator response run in parallel | 1.3 |
| The synthesis has claims without citations | The coordinator dropped source metadata; pass findings as structured data with sources kept | 1.3, 5.6 |
| A source is unreachable or a subagent times out | Return a structured error with category, query, partial results and alternatives; no empty success, no halting everything | 5.3 |
| Two sources give different numbers | Keep both with attribution and dates; never average or keep only the newest | 5.6 |
| Subagents should talk to each other directly | No. All traffic goes through the coordinator | 1.2 |

## Developer productivity tools

Internal tools built on Claude for engineers: code search helpers, release-notes bots, team-wide Claude Code setup. Questions range widely, but MCP configuration, the agent loop and shared configuration come up most.

Mostly draws on 2.4 (3 questions), 1.1 (2), 3.1 (2) and 3.2 (2), with single questions from twelve other tasks (1.3, 1.5, 1.6, 1.7, 2.1, 2.3, 3.4, 4.1, 4.3, 4.5, 4.6, 5.1).

| If the question says… | Think… | Task |
|---|---|---|
| A team MCP server needs a token | `.mcp.json` at project scope with `${VAR}`; never commit the token | 2.4 |
| A standard integration such as an issue tracker | Evaluate community MCP servers before building your own | 2.4 |
| The agent prefers Grep over a better MCP tool | Write a fuller MCP tool description; do not remove Grep | 2.4 |
| The first reply is plain text with `end_turn` | That is a valid finish; do not demand a tool call | 1.1 |
| Code sets the tool order | That is a workflow, not an agent | 1.1 |
| A new teammate gets different behavior | The conventions sit in someone's `~/.claude/CLAUDE.md`; move them to the project | 3.1 |
| A shared command or skill does not reach teammates | Commit it under the project's `.claude/commands/` or `.claude/skills/<name>/SKILL.md` | 3.2 |
| A skill floods the main conversation with output | `context: fork` runs it in a separate subagent | 3.2 |

## Claude Code in CI/CD

Claude Code runs without a person in a pipeline: reviewing pull requests, generating tests, posting comments. The exam focuses on headless flags, on review prompts that keep false positives low, and on keeping the reviewer independent of the author.

Mostly draws on 3.6 (7 questions), 4.1 (6) and 4.6 (4), with single questions from 1.1, 1.6, 3.1, 4.3, 4.4 and 4.5.

| If the question says… | Think… | Task |
|---|---|---|
| The CI job hangs waiting for input | `-p`. `CLAUDE_HEADLESS` and `--batch` do not exist | 3.6 |
| A `-p` run must edit files or run tests | Also approve the tools: `--allowedTools`, a `permissions.allow` rule, a hook or `acceptEdits` | 3.6 |
| Output must follow a schema | `--json-schema`, then read `.structured_output`, not `.result` | 3.6 |
| A re-run repeats old findings | A fresh run on the whole PR, given earlier findings, reporting only new or still-open issues | 3.6 |
| Too many false positives | Concrete categories with code samples, not "only report high-confidence findings"; pause noisy categories while you fix them | 4.1 |
| The same session that wrote the code reviews it | Use a fresh session or subagent with no author context | 4.6 |
| A big PR reviewed in one pass gets shallow toward the end | One pass per file plus one cross-file integration pass | 4.6, 1.6 |
| A blocking pre-merge check on the Batches API | Blocking work stays on the synchronous API; batch only what can wait | 4.5 |

## Structured data extraction

A pipeline pulls fields out of documents such as invoices or contracts and feeds them to other systems. Questions test how to force a structured shape, what schemas can and cannot guarantee, how to retry, and how to route doubtful records to people.

Mostly draws on 4.2 (3 questions), 4.3 (3), 4.4 (3) and 5.5 (2), with single questions from 1.1, 1.3, 1.5, 1.6, 2.1, 2.2, 2.3, 2.5, 3.5 and 4.5.

| If the question says… | Think… | Task |
|---|---|---|
| Output format wanders despite detailed rules | Few-shot examples in the exact target format | 4.2 |
| The model invents values for fields the document lacks | Make those fields optional or nullable; show examples that report missing values | 4.3, 4.2 |
| Document type unknown, output must be structured | Exam answer: `tool_choice` `any`. To force one tool, name it with `{"type": "tool"}` | 4.3 |
| Every record passes strict schema validation, yet totals are wrong | Schemas check structure only; add your own semantic checks | 4.3, 4.4 |
| A retry repeats the same mistake | Send the document, the failed extraction and the exact validation error | 4.4 |
| The value is not in the source, or the source contradicts itself | Stop retrying; capture both values or mark the field missing, and route to a person | 4.4 |
| 97% overall accuracy, so cut human review | Measure per document type and field; keep sampling auto-accepted output | 5.5 |
| Use the model's 0.9 confidence as a threshold | Calibrate against a labeled validation set first | 5.5 |

[← Study guide](README.md)
