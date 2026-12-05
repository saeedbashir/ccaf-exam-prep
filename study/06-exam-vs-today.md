# Exam guide vs today's products

The exam is written against version 1.0 of the exam guide, and Claude's products have moved on since then. Some tools were renamed, some settings changed meaning, and new API features now do what the guide solves another way. On the exam, give the guide's answer: that is what is scored. In real work, use what the current docs say. This page lists the differences I found, one section per item, with "On the exam", "Today" and a link to the doc that backs the "Today" part. Every "Today" fact was checked against Anthropic's docs on 5 December 2026. Products keep changing, so check the linked page before you rely on a detail.

## Contents

| # | Item | Area |
|---|---|---|
| 1 | [Task tool renamed Agent](#1-task-tool-renamed-agent) | Agents |
| 2 | [Subagent isolation and fork subagents](#2-subagent-isolation-and-fork-subagents) | Agents |
| 3 | [Hub-and-spoke and nested subagents](#3-hub-and-spoke-and-nested-subagents) | Agents |
| 4 | [Resume and fork_session](#4-resume-and-fork_session) | Sessions |
| 5 | [Stop reasons beyond end_turn and tool_use](#5-stop-reasons-beyond-end_turn-and-tool_use) | Agent loop |
| 6 | [Hook output fields](#6-hook-output-fields) | Hooks |
| 7 | [Forced tool_choice](#7-forced-tool_choice) | Tools |
| 8 | [Prefilling the response](#8-prefilling-the-response) | Structured output |
| 9 | [Structured outputs](#9-structured-outputs) | Structured output |
| 10 | [Strict tool use](#10-strict-tool-use) | Structured output |
| 11 | [How many tools an agent can handle](#11-how-many-tools-an-agent-can-handle) | Tools |
| 12 | [Batches and server tools](#12-batches-and-server-tools) | Batch |
| 13 | [Skill frontmatter](#13-skill-frontmatter) | Claude Code |
| 14 | [/memory and /context](#14-memory-and-context) | Claude Code |
| 15 | [Reads outside the working directory](#15-reads-outside-the-working-directory) | Claude Code |
| 16 | [Headless runs: permissions and bare mode](#16-headless-runs-permissions-and-bare-mode) | Claude Code |
| 17 | [Context editing and compaction](#17-context-editing-and-compaction) | Context |

---

## 1. Task tool renamed Agent

**On the exam:** The tool a coordinator uses to start subagents is the **Task** tool. The coordinator's `allowedTools` must include `"Task"`. Answer "Task" even where an option says "Agent".

**Today:** In Claude Code v2.1.63 the Task tool was renamed **Agent**. Old `Task(...)` references in settings and agent definitions still work as aliases. Agent SDK examples list `"Agent"` in `allowedTools`. In the SDK message stream the tool appears as `"Agent"` in `tool_use` blocks but still as `"Task"` in the `system:init` tools list, so code that detects subagent calls should match both names.

**Source:** https://code.claude.com/docs/en/sub-agents and https://code.claude.com/docs/en/agent-sdk/subagents

## 2. Subagent isolation and fork subagents

**On the exam:** Subagents are isolated. Each one starts with a fresh context and sees only the prompt the coordinator gives it. Earlier findings reach it only if the coordinator puts them in that prompt.

**Today:** That is still true for normal subagents, custom ones included. The exception is a **fork**: a subagent that starts with a copy of the parent conversation. It inherits the parent's model, tools, system prompt and message history. Its own tool calls stay inside the fork, and only its final result goes back. Fork mode is on by default from Claude Code v2.1.302 (in an interactive terminal from v2.1.232). From v2.1.302, Claude in an Agent SDK app can start a fork with nothing configured, by calling the Agent tool with `subagent_type: "fork"`. An `Agent(fork)` deny rule stops that. In Claude Code, setting `CLAUDE_CODE_FORK_SUBAGENT=0` turns fork mode off.

Don't confuse a fork with `fork_session` (item 4) or with `context: fork` in a skill (item 13). A skill with `context: fork` runs in a subagent that starts with no conversation history.

**Source:** https://code.claude.com/docs/en/sub-agents#fork-the-current-conversation and https://code.claude.com/docs/en/agent-sdk/subagents#forked-subagents

## 3. Hub-and-spoke and nested subagents

**On the exam:** One orchestration pattern: hub-and-spoke. The coordinator sits in the middle, and subagents never talk to each other directly. Reject options that let subagents call each other, even when they promise speed.

**Today:** In Claude Code a subagent can start subagents of its own, up to three layers below the main conversation by default. `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` changes the limit, and `1` turns nesting off. Named agents can also send each other messages with the `SendMessage` tool. So strict hub-and-spoke is an exam simplification, not a hard product limit.

**Source:** https://code.claude.com/docs/en/sub-agents#let-subagents-spawn-their-own-subagents and https://code.claude.com/docs/en/agent-sdk/subagents

## 4. Resume and fork_session

**On the exam:** Two session controls: `--resume` to carry on a session, and `fork_session` to branch off it and try another approach. When old tool results are stale, start a new session from a structured summary.

**Today:** The same ideas, with more precise names:
- CLI: `--continue` (`-c`) opens the most recent session in the directory. `--resume` (`-r`) takes a session ID or name. `--fork-session`, used with `--resume` or `--continue`, creates a new session ID instead of reusing the original.
- Agent SDK options: `resume` (a session ID), `continue_conversation=True` in Python or `continue: true` in TypeScript (most recent session in the directory), and `fork_session=True` / `forkSession: true` together with `resume`.
- A separate helper, `fork_session()` in Python (`forkSession()` in TypeScript), copies a transcript into a new session and returns its ID. Nothing runs until you pass that ID as `resume`.

A fork branches the conversation, not the files. Edits made by a forked agent are real for every session in that directory.

**Source:** https://code.claude.com/docs/en/agent-sdk/sessions , https://code.claude.com/docs/en/agent-sdk/python#fork_session and https://code.claude.com/docs/en/cli-reference

## 5. Stop reasons beyond end_turn and tool_use

**On the exam:** The loop keeps going on `stop_reason: "tool_use"` and stops on `"end_turn"`. Those two are what is tested.

**Today:** The Messages API can also return `max_tokens`, `stop_sequence`, `pause_turn`, `refusal` and `model_context_window_exceeded`. `pause_turn` means a server-tool loop reached its iteration limit and paused; send the assistant content back to continue it. `refusal` arrives as a normal HTTP 200 response, not an error. Production code should treat any value other than `end_turn` as "not finished yet" and check the reason, not assume it is `tool_use`.

**Source:** https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons

## 6. Hook output fields

**On the exam:** Hooks enforce rules in code. A hook that runs before a tool call (PreToolUse) blocks a policy-breaking call. A PostToolUse hook cleans up or normalizes a tool's result before the model sees it. A PostToolUse hook can't stop an action, because the action has already happened. The guide's hooks scope is PostToolUse and intercepting tool calls; other events, such as `SubagentStart` and `SubagentStop`, are extra reading.

**Today:** The concepts hold. The current output fields are:
- **PreToolUse:** return `hookSpecificOutput` with `permissionDecision` (`allow`, `deny`, `ask` or `defer`) and `permissionDecisionReason`. Claude reads the reason, so name the tool or workflow it should use instead. Exit code 2 also blocks the call, with stderr as the message.
- **PostToolUse:** the tool already ran, so it can't be blocked. A hook can return a top-level `decision: "block"` with a `reason`, or `hookSpecificOutput.additionalContext`, which is added next to the tool result.
- **Replacing a result:** `updatedToolOutput` replaces the output of any tool, built-in or MCP. The older `updatedMCPToolOutput` works only for MCP tools.
- Matching hooks run in parallel, and their completion order is not fixed. A matcher is tested against the tool name only, so conditions on arguments go in the hook code (`tool_input`).

**Source:** https://code.claude.com/docs/en/hooks and https://code.claude.com/docs/en/hooks#posttooluse-decision-control

## 7. Forced tool_choice

**On the exam:** Three modes. `auto` lets the model choose. `any` guarantees that some tool is called. `{"type": "tool", "name": ...}` forces one named tool. For guaranteed structured output, the answer is `any` (or a forced tool when one tool must run first).

**Today:** There is a fourth mode, `none`, which stops tool calls and is the default when no tools are passed. Forcing is no longer always available:
- With manual extended thinking (`thinking: {type: "enabled"}`), `any` and `tool` fail on every model.
- Claude Fable 5.2, Mythos 5.2, Opus 5.5, Sonnet 5.5, Fable 5.1 and Mythos 5.1 reject `any` and `tool` with a 400 error, whatever the thinking setting.
- On models that do accept forcing, a forced call skips thinking: the response starts with the `tool_use` block. To let the model think first, use `auto` and ask for the tool in the prompt.
- Where forcing isn't supported, the docs say to use `auto` with strict tool use (item 10), or structured outputs (item 9) when the response itself must have a fixed JSON shape. Older models such as Claude Opus 5 and Sonnet 5 still accept `any` and `tool`.

**Source:** https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools#forcing-tool-use

## 8. Prefilling the response

**On the exam:** The structured-output lessons are built on tool use with a JSON schema and `tool_choice`. That is the route that guarantees structure. Prefilling the assistant turn, for example starting Claude's reply with `{`, is an older prompting trick and not part of that hierarchy.

**Today:** Starting with Claude 4.6 models and Claude Mythos Preview, a prefilled response on the last assistant turn is not supported, and the request returns a 400 error. Earlier models still accept it, and assistant messages elsewhere in the conversation are not affected. Prefill is also incompatible with JSON outputs (structured outputs). The docs' replacements: structured outputs for a fixed format; tools with an `enum` field, or structured outputs, for classification; a system prompt instruction such as "respond directly without preamble" to skip intro text; and, for an interrupted reply, a user message that quotes where the last answer ended.

**Source:** https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#migrating-away-from-prefilled-responses and https://platform.claude.com/docs/en/build-with-claude/structured-outputs

## 9. Structured outputs

**On the exam:** Structured output is a two-tier story: tool use with a JSON schema removes syntax errors, and your own validation plus a retry loop catches semantic errors. When validation fails, retry with the document, the failed extraction and the exact validation error.

**Today:** The API can constrain the response itself. You send the schema in `output_config.format` with `type: "json_schema"`. In the Python SDK, `client.messages.parse(..., output_format=Model)` takes a Pydantic model, sends its schema as `output_config.format`, validates the reply and gives back the model instance in `parsed_output`. In TypeScript, `client.messages.parse()` takes a Zod schema wrapped in `zodOutputFormat()`. The old top-level `output_format` request parameter is deprecated: it now needs the `structured-outputs-2025-11-13` beta header, or the API returns 400. Structured outputs don't work with citations or with prefilling. The output can still miss the schema on a refusal (`stop_reason: "refusal"`) or a cut-off (`"max_tokens"`). Semantic validation is still your job.

**Source:** https://platform.claude.com/docs/en/build-with-claude/structured-outputs

## 10. Strict tool use

**On the exam:** Tool use with a JSON schema fixes the shape of the output but not the meaning. The guide's appendix mentions a strict mode for removing syntax errors, and that is all the exam needs.

**Today:** Setting `strict: true` on a tool definition makes the API guarantee tool names and inputs that match the schema. It uses the same grammar-constrained sampling as structured outputs. You can combine strict tools with `output_config.format` in one request. Limits apply, for example at most 20 strict tools per request. On models that accept forcing, `tool_choice: {"type": "any"}` plus strict tools guarantees both a tool call and a valid input. You still need your own checks that the values make business sense.

**Source:** https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use and https://platform.claude.com/docs/en/build-with-claude/structured-outputs

## 11. How many tools an agent can handle

**On the exam:** The guide contrasts an agent with 18 tools against agents with 4 or 5 tools each, scoped by role. More tools make selection less reliable. Treat the numbers as an example, not a fixed limit.

**Today:** The current docs say tool selection accuracy degrades once an agent has more than 30 to 50 available tools, and they offer the tool search tool for large tool sets. The design advice is the same: scope tools by role and write detailed descriptions.

**Source:** https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool

## 12. Batches and server tools

**On the exam:** A batch request can't run a tool loop. If a workflow must call tools while it runs, that step needs the synchronous Messages API. Blocking work stays synchronous; work that can wait goes to batch.

**Today:** The docs treat tools differently by type. Server tools, which Anthropic runs (web search, web fetch, code execution, MCP connectors, advisor and tool search), run the same server-side loop inside a batch request as in a synchronous call. A result can come back with `stop_reason: "pause_turn"`, and you continue it with a follow-up request. For tools your own code runs (an internal lookup, a database query), the guide and the docs agree: the batch item stops at `tool_use`, and you need a new request to go on. Other batch facts are unchanged: 50% lower cost, most batches done within an hour, a 24-hour expiry, results in any order matched by `custom_id`.

**Source:** https://platform.claude.com/docs/en/build-with-claude/batch-processing

## 13. Skill frontmatter

**On the exam:** The guide lists three skill frontmatter options. `allowed-tools` **restricts** which tools the skill can use. `argument-hint` **prompts** the developer for needed parameters when the skill is started with no arguments. `context: fork` runs the skill in an isolated subagent. Give these answers.

**Today:** `context: fork` works as described. The other two differ:
- `allowed-tools` **pre-approves** tools, so Claude can use them without asking once the skill is invoked. Tools not on the list stay available under the normal permission settings.
- `disallowed-tools` is the field that **removes** tools from Claude's pool while the skill is active.
- `argument-hint` is a hint shown during autocomplete. It doesn't ask for anything.
- Other fields include `disable-model-invocation` (only a person can start the skill), `user-invocable: false` (only Claude can) and `paths` (files that activate the skill).

**Source:** https://code.claude.com/docs/en/skills

## 14. /memory and /context

**On the exam:** `/memory` is the diagnostic command that shows which memory files are in use. Neither it nor any other command loads configuration; a file loads because of where it sits.

**Today:** `/memory` opens your `CLAUDE.md` files for editing and manages auto memory. To see which memory files actually loaded, run `/context all` and look under "Memory files". Answer `/memory` on the exam; use `/context all` at work.

**Source:** https://code.claude.com/docs/en/memory and https://code.claude.com/docs/en/commands

## 15. Reads outside the working directory

**On the exam:** Plan mode lets Claude read and explore freely; it only blocks edits until you approve the plan. Reading files is not a sign that the mode changed.

**Today:** Read-only work runs without a prompt only inside the working directories, plus directories added with `--add-dir` or `permissions.additionalDirectories`. The setting `permissions.blockReadsOutsideWorkingDirectories` makes the file tools (Read, Grep, Glob, LSP) refuse reads outside those directories in every mode, `bypassPermissions` included. Shell commands are handled differently. A `true` value for this key is honored from any settings scope, even when managed settings say `false`.

**Source:** https://code.claude.com/docs/en/permissions , https://code.claude.com/docs/en/settings-reference and https://code.claude.com/docs/en/settings

## 16. Headless runs: permissions and bare mode

**On the exam:** `-p` is the fix for a CI job that waits for input. Pair it with the right tool permissions and `--output-format json`. Use `--append-system-prompt` to add instructions without replacing Claude Code's defaults.

**Today:** All of that still holds, with a few newer details:
- From Claude Code v2.1.302, a `claude -p` run starts in Manual permission mode when nothing sets a mode. A call that needs approval is denied unless something approves it.
- `--permission-prompts none` denies anything that would otherwise wait on a permission host, such as an Agent SDK `canUseTool` callback.
- `--bare` skips auto-discovery of hooks, skills, commands, subagents, MCP servers, auto memory and `CLAUDE.md`. The docs recommend it for scripted calls that don't need hooks and say it will become the default for `-p` in a future release. If that happens, a `-p` run will no longer pick up `CLAUDE.md` on its own; you would pass rules with `--append-system-prompt-file` and servers with `--mcp-config`.

**Source:** https://code.claude.com/docs/en/headless and https://code.claude.com/docs/en/cli-reference

## 17. Context editing and compaction

**On the exam:** Keep exact facts (amounts, dates, IDs) in a persistent case-facts block that every request carries. Trim tool results in code to the fields you need. Dropping history ad hoc loses facts, because the API is stateless.

**Today:** That advice still holds, and the API now has tools for managing a long context:
- **Context editing** (beta, header `context-management-2025-06-27`) uses the `context_management` request parameter. The `clear_tool_uses_20250919` strategy clears old tool results once the context passes a threshold you set. `clear_thinking_20251015` clears thinking blocks from earlier turns.
- **Server-side compaction** (the `compact_20260112` edit in `context_management`) is what the docs call the primary strategy for long conversations. Context editing is for finer control.
- In Claude Code, sessions compact automatically near the limit, and `/compact` takes focus instructions.

A summary can still drop an exact value. Keep the case-facts block either way.

**Source:** https://platform.claude.com/docs/en/build-with-claude/context-editing and https://code.claude.com/docs/en/costs

---

[← Study guide](README.md)
