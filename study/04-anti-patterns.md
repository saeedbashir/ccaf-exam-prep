# Anti-patterns

This is a catalogue of moves that look reasonable but are wrong on the exam. There is one table per domain, with rows in task statement order. Each row says what not to do, why it fails, and what to pick instead. Use it as a last pass before the exam: cover the "Do instead" column and see whether you can supply it. Where the exam guide (v1.0) and the current product differ, the row gives the exam answer and says so.

## Domain 1: Agentic Architecture & Orchestration

| Don't | Why it fails | Do instead | Task |
|---|---|---|---|
| End the loop on text, "done" or `max_turns`; or reject a first-turn `end_turn` | Text can sit beside `tool_use`; a cap hit (`error_max_turns`) is a failure | Branch on `stop_reason`: continue on `tool_use`, stop on `end_turn`, even on turn one | 1.1 |
| Append only the assistant's text to history | Claude can't see results and repeats the call | Full assistant message, then a user message with `tool_result` blocks | 1.1 |
| Assume a subagent sees the coordinator's earlier turns | Every subagent starts fresh | Put needed choices and findings in the spawn prompt | 1.2, 1.3 |
| Blame subagents for missing coverage | They cover only what they were given | Fix the coordinator's decomposition | 1.2 |
| Let subagents message each other directly | Loses the coordinator's visibility and control | Route all traffic through the coordinator (exam rule) | 1.2 |
| Leave `tools` unset and say "don't edit" in the prompt | Unset means every tool; a prompt only guides | List only the allowed tools | 1.3 |
| Spawn independent subagents one per turn | Each waits for the last | Several Task calls in one coordinator response | 1.3 |
| Pass plain content to the synthesis agent | It can't cite sources it never got | Structured findings with source metadata | 1.3 |
| Rely on a prompt rule or a routing classifier for a hard limit | The model may ignore a prompt; routing only picks the agent | A hook or prerequisite gate that blocks every time | 1.4, 1.5 |
| Mark "verified" in the lookup's `PreToolUse`, or reverse a refund in `PostToolUse` | `PreToolUse` fires even if the lookup fails; `PostToolUse` can't undo | Record success in `PostToolUse`; block in `PreToolUse` | 1.4 |
| Rely on hooks running in a set order | Matching hooks run in parallel | Each gate checks the state it needs | 1.4 |
| Match `.*refund`, or filter arguments in the matcher | Matchers are unanchored and test the tool name only | `^process_refund$`; check `tool_input` in the callback; `mcp__billing__.*` for a server | 1.4, 1.5 |
| Hand off without customer ID or recommended action | The human can't see the transcript | A self-contained summary with every required field | 1.4 |
| Deny with a vague reason | Claude may retry the same call | Name the escalation tool or workflow | 1.5 |
| Clean results in `PreToolUse`, or leave it to the model | No result yet; model clean-up is inconsistent | Transform in `PostToolUse` (`updatedToolOutput` covers any tool) | 1.5 |
| Review a big diff in one pass, or in batches with no integration pass | Attention thins; cross-file issues missed | Per-file passes plus one integration pass | 1.6, 4.6 |
| Use `--continue` for a specific session | Takes the most recent in the directory | `--resume` with the stored name or ID | 1.7 |
| Resume after code changes without saying what changed | Old tool results load as saved | Name changed files; if most are stale, start fresh from a summary | 1.7 |
| Fork to continue one line of work, or to escape stale context | Splits the task; the fork is just as stale | `--resume` to continue; fresh session plus summary for stale data | 1.7 |

## Domain 2: Tool Design & MCP Integration

| Don't | Why it fails | Do instead | Task |
|---|---|---|---|
| Fix misrouting by reordering tools, few-shot, a classifier or a merge | Claude picks from descriptions; these skip the cause | Fuller descriptions that say when to use each tool | 2.1 |
| Return a protocol error, or a bare "Operation failed" | May never reach the model; no recovery path | `isError: true` with a category and `isRetryable` | 2.2 |
| Mark validation, permission or business errors retryable | The same request fails every time | `isRetryable: false`; fix input, change credential or escalate | 2.2 |
| Flag no matches as an error, or retry them | The query worked | Empty result, no error flag | 2.2, 5.3 |
| Use `tool_choice` to stop role misuse | It controls whether, not which tools exist | Remove tools a role doesn't need; keep `auto` | 2.3 |
| Expect `any` to pick a specific tool | It only forces some tool | `{"type": "tool", "name": ...}` | 2.3, 4.3 |
| Give one agent 18 tools, or a general `fetch_url` | Selection degrades; invites misuse | Small role-based sets; constrained tools like `load_document` | 2.3 |
| Put team servers in `~/.claude.json`, or a raw token in `.mcp.json` | Not shared; every clone keeps the secret | `.mcp.json` at project scope with `${VAR}` | 2.4 |
| Build a custom server for a common integration | Duplicates existing work | Evaluate community servers first | 2.4 |
| Remove Grep so the agent uses an MCP search tool | Loses Grep where it fits | A detailed MCP tool description | 2.4 |
| Use Glob to find callers, or Grep to find missing test files | Glob matches paths; Grep reads contents | Grep for callers; Glob for files by name | 2.5 |
| Use `replace_all` for one of several matches, or Write only the fixed line | Changes all matches; Write replaces the file | Longer `old_string`; else Read, then Write the full file | 2.5 |
| Default to Read + Write, or read all of `src` up front | Wastes context | Edit first; Grep for the entry point, Read the call chain | 2.5 |

## Domain 3: Claude Code Configuration & Workflows

| Don't | Why it fails | Do instead | Task |
|---|---|---|---|
| Keep team conventions in `~/.claude/CLAUDE.md` | Not in git | Project `CLAUDE.md` or `./.claude/CLAUDE.md` | 3.1 |
| Rely on a committed CLAUDE.md for mandatory rules | Developers can edit it | Managed CLAUDE.md; managed settings for hard limits | 3.1 |
| Expect `/memory` to load config | Location loads files, not commands | Exam answer: `/memory` shows which files are loaded | 3.1 |
| Keep shared skills or commands in `~/.claude/` | Not in the repo | Commit `.claude/skills/<name>/SKILL.md` or `.claude/commands/<name>.md` | 3.2 |
| Run a noisy skill inline, or use `disable-model-invocation` to contain it | Fills the main context; that flag only controls who starts it | `context: fork` | 3.2 |
| Put task procedures in CLAUDE.md, or always-on conventions in a skill | CLAUDE.md always loads; skills load on demand | Procedures in skills; conventions in CLAUDE.md or `.claude/rules/` | 3.2 |
| Put one file type's conventions in the root CLAUDE.md, an `@` import or one CLAUDE.md per folder | Always loaded (imports too), or many files to maintain | One rule in `.claude/rules/` with a `paths` glob | 3.1, 3.3 |
| Scope a rule with `include:`, or use `src/api/*.ts` for any depth | Only `paths` is read; `*` is one level | `paths` with `src/api/**/*.ts` | 3.3 |
| Skip plan mode for a small diff, or until complexity shows | Mode follows the decision; stated complexity found late means rework | Plan mode when there are several approaches, then direct execution | 3.4 |
| Plan a one-function fix with a clear stack trace | Overhead | Direct execution | 3.4 |
| Rewrite a misread description in more words | Inconsistency stays | Concrete input/output examples, edge cases included | 3.5 |
| Let Claude set expected outputs for its own tests | Tests mirror its misreading | Expected outputs from you or another checker | 3.5 |
| Use `CLAUDE_HEADLESS=true`, `--batch` or stdin tricks | Not real, or not a proper fix | `-p` | 3.6 |
| Use `-p` alone for a job that edits and tests | Unapproved tool calls are denied | `--allowedTools`, `permissions.allow`, a hook or `acceptEdits` | 3.6 |
| Read `.result` with `--json-schema` | Schema data is elsewhere | `jq '.structured_output'` | 3.6 |
| Diff only the new commit, or resume the first run | Hides open findings, or carries stale results | Fresh run on the full PR with prior findings | 3.6 |

## Domain 4: Prompt Engineering & Structured Output

| Don't | Why it fails | Do instead | Task |
|---|---|---|---|
| Ask for "conservative", "high-confidence only" or "serious" findings | Doesn't define a real issue; each run picks its own bar | Concrete categories; each severity level defined by consequences, named patterns and a code sample | 4.1 |
| Keep noisy categories on while tuning | One noisy category erodes trust in all | Pause them, fix, re-enable | 4.1 |
| Add more field rules when the format still drifts | Rules already failed | Examples in the exact target format | 4.2 |
| Add one example per edge case | Teaches matching, not judgment | A few varied examples that explain the reasoning | 4.2 |
| Drop examples that cause regressions | Usually an accidental shared feature | Make the examples more varied | 4.2 |
| Show only tidy examples, or make every field required | The model learns to invent values | Nullable fields; examples that report missing values | 4.2, 4.3 |
| Expect `auto` to guarantee a call | It may reply in text | Exam answer: `any` for unknown document types | 4.3 |
| Treat a strict schema pass as correct | Only structure is checked | Your own semantic checks (sums, cross-field links) | 4.3, 4.4 |
| Retry without the exact error or the document | Same error; nothing to compare | Send document, failed extraction and the precise error | 4.4 |
| Keep retrying a value missing from the source, or pick one of two conflicting values | No retry can fix the source | Mark optional or capture both; route to a person | 4.4 |
| Use batches for blocking work or client tool loops | 24 hours is an expiry; each request runs once | Synchronous API | 4.5 |
| Use `/` or spaces in `custom_id`, or match by line order | Only letters, digits, `-`, `_`; order not kept | Valid IDs; match by `custom_id` | 4.5 |
| Resend the whole batch, or edit it after submitting | Failures are per request; batches are fixed | New batch with only the corrected failures | 4.5 |
| Use more thinking or self-critique, or resume the author, as review | Same context, same reasoning | A fresh session with no author context | 4.6 |
| Ask the finding pass for high-severity only | Lowers recall | Find all with a confidence each; filter separately | 4.6 |

## Domain 5: Context Management & Reliability

| Don't | Why it fails | Do instead | Task |
|---|---|---|---|
| Send only the latest message, or drop history ad hoc | The Messages API is stateless | Send what must survive every time | 5.1 |
| Fix lost amounts with a bigger window or rolling summary | Loss is delayed, not prevented | A case-facts block outside summarized history | 5.1 |
| Truncate, model-summarize or keep whole tool output | Loses, blurs or bloats | Parse in code; keep the needed fields | 5.1 |
| Try a quick fix when a human is requested | The customer has stated what they want | Hand off at once | 5.2 |
| Refuse or approve when policy is silent | Invents a rule or binds the company | Escalate to someone with authority | 5.2 |
| Escalate on sentiment or self-reported confidence | Neither measures complexity | Explicit criteria plus few-shot examples | 5.2 |
| Pick the newest of several matching records | No rule finds the right person | Ask for another identifier | 5.2 |
| Return an empty success, or a bare status code, on failure | Fakes coverage; no recovery info | Category, query, partial results, alternatives | 5.3 |
| Halt the whole workflow on one failure | Throws away good results | Return the failure, keep finished work | 5.3 |
| Retry everything, or escalate everything | 429/529 are transient; 401 is not | Local backoff for transient; escalate the rest | 5.3 |
| Fix "typical patterns" drift with a bigger model | Recall drops as context grows | Notes files the agent rereads; subagents for noisy work | 5.4 |
| Run a huge search in main then compact, or trust `/compact` with exact values | Context already flooded; a summary drops details | Search in a subagent; write exact values to a notes file | 5.4 |
| Rerun everything after a crash, or restart without saving | Wastes or loses work | Save state; resume from the manifest | 5.4 |
| Cut review on overall accuracy, or stop checking auto-accepts | Common types hide weak segments; calibration drifts | Per-type, per-field accuracy; stratified sampling | 5.5 |
| Use raw model confidence as a threshold | Not calibrated | Calibrate on a labeled validation set | 5.5 |
| Give a list of documents read as provenance | Can't tie a claim to a source | Map each claim to a source and excerpt | 5.6 |
| Average, or keep only the newest, of conflicting figures | Invents or loses facts | Keep both with attribution and dates | 5.6 |

[← Study guide](README.md)
