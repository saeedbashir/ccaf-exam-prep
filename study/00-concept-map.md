# Concept map: all 30 tasks

Every task statement in the exam guide on one line: what it is about and the ideas the exam checks. Use it as a last read before the exam, or to find which task a mock question was testing. Each task links to its traps.


## Domain 1: Agentic Architecture & Orchestration (27%)

| Task | Topic | Key ideas |
|---|---|---|
| **[1.1](02-traps.md#11)** | The agentic loop: stop_reason control and tool results | Send, run, return: the basic cycle · Choosing the next step from stop_reason · Putting tool results back into the history · Who decides: the model or a fixed script · Wrong ways to end the loop · Claude picks the next tool · Why reply text makes a poor stop signal · Turn limits are guards, not finish signals |
| **[1.2](02-traps.md#12)** | Coordinator and subagents: hub-and-spoke routing, choosing agents, refining | All messages pass through the coordinator · Calling only the subagents a query needs · Splitting the research scope between subagents · How the coordinator refines in rounds |
| **[1.3](02-traps.md#13)** | Starting subagents: Task tool, AgentDefinition and passing context | Starting subagents through the Task tool · Setting up each subagent type in AgentDefinition · A new subagent knows nothing of the parent · Handing over full findings with sources kept · Starting several subagents in one coordinator reply · Delegation prompts built on goals and quality bars · Forking as an alternative to spawning |
| **[1.4](02-traps.md#14)** | Prerequisite gates, parallel checks and handing off to a human | Money steps need enforced order, not instructions · Gate design: PostToolUse records, PreToolUse blocks · Pointing the gate at only the tools that matter · Splitting a request with several concerns into parallel checks · A structured handoff when a human takes over |
| **[1.5](02-traps.md#15)** | Agent SDK hooks: blocking calls and cleaning up results | Guaranteed rules live in code, not the prompt · Where PreToolUse and PostToolUse sit in a tool call · PreToolUse: matcher picks the tool, callback decides · PostToolUse: clean up results before Claude sees them |
| **[1.6](02-traps.md#16)** | Splitting tasks: prompt chains versus adaptive decomposition | Fixed prompt chains for work you can predict · One pass per file, then one cross-file pass · Adaptive decomposition for open-ended problems · Map, rank, then adjust: tests for legacy code · Picking the right pattern for a workflow |
| **[1.7](02-traps.md#17)** | Resuming, forking and starting sessions fresh | Continue, resume, fork: three routes back to a conversation · Naming a session and reopening it with --resume · Resuming a given session by its ID with the Agent SDK · Forking to compare two different approaches · Resume with a note on what changed, or start over with a structured summary |

## Domain 2: Tool Design & MCP Integration (18%)

| Task | Topic | Key ideas |
|---|---|---|
| **[2.1](02-traps.md#21)** | Tool descriptions: how Claude selects a tool and how to prevent wrong picks | Claude selects tools by reading descriptions · Parts of a description that supports selection · Tools that overlap: new names, narrower scope · Breaking one generic tool into focused tools · The system prompt can beat a strong description |
| **[2.2](02-traps.md#22)** | Structured error responses from MCP tools | MCP reports errors in two places · Why a bare "Operation failed" is not enough · The four error categories and retry rules · Deciding retry or escalate with isRetryable · No results is different from no access |
| **[2.3](02-traps.md#23)** | Per-agent tool scoping and tool_choice settings | Fewer tools per agent, better choices · Matching each subagent's tools to its job · Constrained tools and small cross-role tools · Guarantees of auto, any, none and a forced tool · Force the first call, then hand control back |
| **[2.4](02-traps.md#24)** | Claude Code MCP setup: scopes, secret handling, auth | The three scopes and where each is stored · Sharing .mcp.json while keeping secrets out · One server name in two scopes · Static headers, OAuth or dynamic headers · Use community servers first; build for team needs · Describing the MCP tools you publish · All configured servers' tools appear at once · Descriptions that beat Grep · Resources list what data is available |
| **[2.5](02-traps.md#25)** | Picking Grep, Glob, Read, Write, Edit or Bash in Claude Code | Grep looks inside files; Glob matches names · Edit needs one unique match; else Read + Write · Explore step by step: search, then follow imports |

## Domain 3: Claude Code Configuration & Workflows (20%)

| Task | Topic | Key ideas |
|---|---|---|
| **[3.1](02-traps.md#31)** | The CLAUDE.md hierarchy: scopes, imports and rules files | User scope and project scope: who gets each instruction · Loaded at start or loaded later, and what /memory reports · Company-wide instructions that developers can't turn off · Splitting CLAUDE.md into parts with @path imports · Breaking one big CLAUDE.md into topic files under .claude/rules/ |
| **[3.2](02-traps.md#32)** | Custom slash commands and skills | One feature, two file layouts · Project skill or personal skill: who receives it · Two definitions with the same name · Arguments, and asking for them with argument-hint · Limiting tools while a skill runs: allowed-tools · Running a skill in isolation: context: fork · When to use a skill and when to use CLAUDE.md |
| **[3.3](02-traps.md#33)** | Path-scoped rules: .claude/rules/ with paths globs | Why some conventions should load only for matching files · How to write the paths frontmatter · How globs work: *, ** and braces · Glob-scoped rules or a CLAUDE.md per subdirectory |
| **[3.4](02-traps.md#34)** | Plan mode or direct execution | What plan mode lets through and what it blocks · How to choose: plan mode or direct execution · Doing discovery in the Explore subagent, outside the main context · Plan the research first, then build directly |
| **[3.5](02-traps.md#35)** | Iterative refinement: examples, tests and interviews | Why the first try is seldom the final one · Concrete input and output examples for transformations · Test-driven iteration: write tests first, then share what fails · The interview pattern for domains you don't know · Related issues in one message, unrelated issues one by one |
| **[3.6](02-traps.md#36)** | Running Claude Code headless in CI: -p, tool permissions, JSON output | The -p flag: send one prompt, get one answer · Stopping permission prompts in unattended runs · Output a program can read: --output-format json and --json-schema · Calling it from GitHub Actions · CLAUDE.md: the fixed briefing for each CI run · Why the session that wrote the code shouldn't review it · Reviewing again after new commits arrive · Giving existing tests to test generation |

## Domain 4: Prompt Engineering & Structured Output (20%)

| Task | Topic | Key ideas |
|---|---|---|
| **[4.1](02-traps.md#41)** | Clear review criteria that reduce false positives | Why asking for caution leaves a noisy reviewer noisy · Stating what to flag and what to ignore · Giving each category its own criteria · Tying each severity level to a code sample · False positives, trust, and pausing a category |
| **[4.2](02-traps.md#42)** | Few-shot examples for steady output and unclear cases | When written rules fail, show the format · Unclear cases: show why one option won · Setting acceptable code next to real problems · Varied examples, so the model learns the right lesson · Extraction examples for mixed documents and loose values |
| **[4.3](02-traps.md#43)** | Structured output through tool use and JSON schemas | The extraction tool: a schema shaped like a function · Strict mode makes the schema a guarantee · Forcing the extraction tool to be called · Schemas that do not push the model to invent data · What still slips past a valid schema |
| **[4.4](02-traps.md#44)** | Validation, retry loops that show the error, and extraction that corrects itself | Checks that run after the schema passes · What a retry request must contain · When retrying is pointless · Feedback loops that make the reviewer better |
| **[4.5](02-traps.md#45)** | Message Batches API: cost, latency, schedule and resubmitting failures | Batches: what they are, the saving, and how custom_id links things · Keeping a batch inside its limits · Picking the API that meets the workflow's latency need · Why a batch request cannot run a client-side tool loop · Working out how often to submit from an SLA · Reading results and resubmitting just the failures |
| **[4.6](02-traps.md#46)** | Independent reviewers and code review in several passes | Why the session that wrote the code reviews it poorly · Creating a separate review instance · One pass per file, then one pass across files · Finding passes add confidence, verification passes filter |

## Domain 5: Context Management & Reliability (15%)

| Task | Topic | Key ideas |
|---|---|---|
| **[5.1](02-traps.md#51)** | Keeping key facts safe in long conversations | Each request carries the full history · Rolling summaries lose exact details · A case-facts block for transactional data · Cut tool output down early · Lost in the middle: order and label combined inputs · Upstream agents send structured facts, not their reasoning |
| **[5.2](02-traps.md#52)** | When to escalate and how to resolve ambiguity in support agents | Three conditions that warrant a handoff · Asking for a human versus being frustrated · When policy is silent or unclear · Why sentiment and self-rated confidence make weak triggers · Several matches from a lookup: ask for an identifier · Putting escalation rules and examples in the system prompt |
| **[5.3](02-traps.md#53)** | How errors spread in multi-agent systems | The coordinator can only recover from what it hears · Structured error context, not a generic status · Access failures, empty results and hidden errors · Retry locally, pass on what remains · Noting coverage in the final synthesis |
| **[5.4](02-traps.md#54)** | Context management when exploring large codebases | Why long exploration sessions get worse · Handing noisy discovery to subagents · Scratchpad files that survive the context window · Passing findings to the next exploration phase · /compact and /clear in long exploration · Crash recovery using a manifest and exported state |
| **[5.5](02-traps.md#55)** | Routing to human review and calibrating confidence in extraction | How 97% overall can hide a weak segment · Confidence per field, calibrated on labeled validation data · Sending the right items to scarce reviewers · Stratified sampling of output no longer reviewed |
| **[5.6](02-traps.md#56)** | Provenance in multi-source synthesis: mapping claims to sources, conflicts and dates | How attribution gets lost in summaries · What a subagent must return: claim, source, excerpt · Credible sources with conflicting statistics · Publication and collection dates as mandatory fields · Settled vs disputed sections, and formats that fit the content |

[← Study guide](README.md)
