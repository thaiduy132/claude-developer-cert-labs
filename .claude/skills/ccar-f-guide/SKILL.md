---
name: ccar-f-guide
description: Answers questions from the Claude Certified Architect – Foundations (CCAR-F) Exam Guide by sending them to five domain subagents (ccar-f-domain-1 … ccar-f-domain-5), each holding one domain in full. Use whenever the user asks about CCAR-F, the "Architect Foundations" exam, a domain or task statement (e.g. "domain 3", "TS 4.3", "Agentic Architecture", "Tool Design & MCP", "Claude Code Configuration", "Prompt Engineering & Structured Output", "Context Management & Reliability"), an exam scenario, a sample question, wants a quiz or explanation on these topics, or asks about exam logistics (fee, passing score, retake, registration, in/out-of-scope topics). Also triggers on Vietnamese phrasing such as "hỏi domain 2", "giải thích task statement 1.4", "ôn domain 5", "cho tôi câu hỏi luyện tập domain 3".
argument-hint: "[domain 1-5 | câu hỏi về CCAR-F]"
---

# CCAR-F Exam Guide: knowledge router

Source: `labs/claude_study/ccar-f/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf`
(v1.1, Nov 2026, 42 pages). Each domain's content is held **in full** by a project subagent in
`.claude/agents/`. Everything outside the domains (exam details, scenarios, scoring, policies,
appendix) is in [references/exam-overview.md](references/exam-overview.md).

Request: $ARGUMENTS

## Domain → subagent

| Domain | Name | Weight | Subagent | Task statements |
|---|---|---|---|---|
| 1 | Agentic Architecture & Orchestration | 27% | `ccar-f-domain-1` | 1.1 agentic loop · 1.2 coordinator-subagent · 1.3 Task tool / context passing · 1.4 enforcement & handoff · 1.5 SDK hooks · 1.6 task decomposition · 1.7 sessions / resume / fork |
| 2 | Tool Design & MCP Integration | 18% | `ccar-f-domain-2` | 2.1 tool descriptions · 2.2 MCP structured errors · 2.3 tool distribution & tool_choice · 2.4 MCP servers in Claude Code · 2.5 built-in tools |
| 3 | Claude Code Configuration & Workflows | 20% | `ccar-f-domain-3` | 3.1 CLAUDE.md hierarchy · 3.2 slash commands & skills · 3.3 path-specific rules · 3.4 plan mode vs direct · 3.5 iterative refinement · 3.6 CI/CD |
| 4 | Prompt Engineering & Structured Output | 20% | `ccar-f-domain-4` | 4.1 explicit criteria / false positives · 4.2 few-shot · 4.3 tool_use + JSON schema · 4.4 validation-retry · 4.5 Message Batches · 4.6 multi-pass / independent review |
| 5 | Context Management & Reliability | 15% | `ccar-f-domain-5` | 5.1 long-context facts · 5.2 escalation · 5.3 error propagation · 5.4 large-codebase context · 5.5 human review & calibration · 5.6 provenance |

## Step 1: Classify the request

Decide in this order:

1. **The domain is named**: a number ("domain 3", "D3"), a task statement ("TS 4.3", "4.3"), or a
   domain name. Use that domain's subagent.
2. **An exam scenario is named**: use the scenario's primary domains:
   | Scenario | Domains |
   |---|---|
   | 1 Customer Support Resolution Agent | 1, 2, 5 |
   | 2 Code Generation with Claude Code | 3, 5 |
   | 3 Multi-Agent Research System | 1, 2, 5 |
   | 4 Developer Productivity with Claude | 2, 3, 1 |
   | 5 Claude Code for Continuous Integration | 3, 4 |
   | 6 Structured Data Extraction | 4, 5 |
   If the question targets one specific concept inside the scenario, use only the domain that owns
   that concept (keyword table below).
3. **An official sample question is named** (Q1–Q12): Q1, Q7 → D1 · Q2, Q9 → D2 · Q4, Q5, Q6,
   Q10 → D3 · Q11, Q12 → D4 · Q3, Q8 → D5.
4. **A topic is mentioned without a domain**: route by keyword:
   | Keywords | Domain |
   |---|---|
   | agentic loop, stop_reason, end_turn, coordinator, hub-and-spoke, Task tool, allowedTools, AgentDefinition, parallel subagents, prerequisite gate, programmatic enforcement, handoff, PostToolUse, hook, prompt chaining, dynamic decomposition, `--resume`, fork_session | 1 |
   | tool description, tool selection / misrouting, rename/split tools, isError, errorCategory, isRetryable, too many tools, scoped tools, verify_fact, tool_choice, `.mcp.json`, `~/.claude.json`, `${ENV}`, MCP resources, community MCP server, Grep vs Glob, Edit vs Read+Write | 2 |
   | CLAUDE.md, user/project/directory level, @import, `.claude/rules/`, `paths:` glob, `/memory`, slash commands, `.claude/commands/`, SKILL.md, context: fork, allowed-tools, argument-hint, plan mode, direct execution, Explore subagent, interview pattern, test-driven iteration, `-p`/`--print`, `--output-format json`, `--json-schema`, CI/CD | 3 |
   | explicit criteria, false positives, severity, few-shot, tool_use for structured output, JSON schema, nullable/optional, enum "other"/"unclear", semantic vs syntax errors, validation-retry, detected_pattern, calculated_total, Message Batches, custom_id, independent reviewer, self-review, multi-pass review | 4 |
   | case facts, progressive summarization, lost in the middle, trimming tool output, escalation triggers, sentiment, multiple matches, error propagation, partial results, coverage gaps, scratchpad, manifest, crash recovery, `/compact`, context degradation, stratified sampling, confidence calibration, provenance, claim-source mapping, conflicting sources, temporal data | 5 |
   A topic that spans several domains goes to each relevant subagent; the overlaps are tool_choice
   (D2 + D4), multi-pass review (D1 1.6 + D4 4.6), error handling (D2 2.2 + D5 5.3), Explore/context
   (D3 3.4 + D5 5.4), and independent review in CI (D3 3.6 + D4 4.6).
5. **Exam logistics or general information** (fee, number of questions, time, passing score 720,
   retake policy, registration, ID, cancel/reschedule, NDA, recertification, appeals, in-scope and
   out-of-scope topics, blueprint, how to prepare): **do not call a subagent**. Read
   [references/exam-overview.md](references/exam-overview.md) and answer directly, citing the
   section number.
6. **Not CCAR-F at all**: don't use this skill. Answer normally.

Pick the domain yourself whenever a reasonable reading points to one. Ask the user only if the
request is truly empty, e.g. just "/ccar-f-guide" with no argument. In that case ask which
domain (1–5) or what question.

## Step 2: Call the subagent

Use the Agent tool with `subagent_type: "ccar-f-domain-N"`. The subagent does **not** see this
conversation, so the prompt must contain:
- The user's question **verbatim**, plus any context from earlier turns that it needs (e.g. the
  practice question being discussed and the answer the user chose).
- The mode:
  - **full**: the **default** whenever the user asks for the knowledge of a domain or a task
    statement ("cung cấp kiến thức domain N", "học domain N", "giải thích TS x.y", "domain tiếp
    theo"). Every Knowledge and Skills bullet is explained in detail: the original wording, its
    meaning, the reasoning, an example, and how the exam tests it. The full sample questions,
    exercises, appendix items, traps and checklist are included. The user explicitly wants
    complete detail, not a summary.
  - **explain**: one specific question about a concept ("khi nào dùng X thay vì Y?").
  - **quiz**: practice questions (state how many and the difficulty).
  - **grade**: the user's answer to a question.
  - **compare**: two concepts side by side.
  - **summarize**: only when the user explicitly asks for a summary, cheat sheet or short
    version ("tóm tắt", "ngắn gọn", "cheat sheet").
- **"Domain tiếp theo" / "next domain"** means the domain after the last one covered in this
  conversation, in full mode. After domain 5, say that all five are done and offer a quiz.
- The language to reply in (the user's language, usually Vietnamese).
- For a multi-domain question: which part of it this subagent should cover.

When several domains are involved, send **all Agent calls in one message** so they run in
parallel. Once a domain subagent has been called in this conversation, send follow-up questions on
that same domain to it with SendMessage (its context is kept) instead of starting a new one.

Example prompt for full mode:
```
Mode: full. Answer in Vietnamese, keeping technical terms in English.
Question from the user: "cung cấp kiến thức cần thiết cho domain 2"
Follow your "Full mode" section exactly: every task statement, every Knowledge and Skills bullet
(the original quote, Ý nghĩa, Vì sao, Ví dụ, Đề thi hỏi thế nào), the sample questions in full,
exercises, appendix items, traps, cross-domain links, and a checklist. Do not summarize.
```

Example prompt for explain mode:
```
Mode: explain. Answer in Vietnamese.
Question from the user: "Khi nào dùng tool_choice any thay vì forced tool?"
Cover the Domain 4 angle (structured extraction, TS 4.3). The Domain 2 angle is handled separately.
Cite task statements and sample questions; flag anything that is not in the Exam Guide.
```

## Step 3: Give the answer to the user

- **Full mode: give the subagent's answer to the user in full.** Don't trim, shorten, merge or
  restructure it, because the user asked for complete detail. Only fix broken formatting.
  - A full answer is usually far too long for one chat message (a whole domain runs to roughly
    50–90 KB). Save it to
    `labs/claude_study/ccar-f/domain_notes/CCAR-F_Domain<N>_Full.md`, or `..._TS<x.y>_Full.md`
    for a single task statement.
    - If the harness saved the report to a file, copy that file with Bash and drop the harness
      note lines at the top. Don't retype it.
    - Otherwise, write the report text with Write.
    - Overwrite an existing note for the same domain only if the user asked to redo it.
  - Read the saved file to check that every task statement and bullet is there before you hand
    it over.
  - In chat, give the clickable link, a table of contents (part and task statement headings),
    and 3–5 key exam rules taken from the file. A summary must never stand in for the file.
- Other modes with one domain: pass on the subagent's answer as it is, with light trimming only.
- In every mode, keep the `TS x.y` / `Sample Qn` citations and any "ngoài Exam Guide" (outside
  the guide) labels.
- Several domains: merge them into one answer with a short heading per domain, remove
  repetition, and point out where the domains connect.
- Quiz mode: keep the answer key at the end, as the subagent wrote it.
- Don't add claims of your own that the subagents didn't provide. If something important seems
  missing, ask the subagent again.

## Maintenance

When a new version of the Exam Guide is released, update the matching task statements in
`.claude/agents/ccar-f-domain-N.md` and the non-domain sections in `references/exam-overview.md`
(PDF page map: D1 p5–9 · D2 p9–12 · D3 p12–15 · D4 p16–19 · D5 p20–23 · Exercises p25–27 ·
Sample questions p28–35 · Appendix p39–41).
