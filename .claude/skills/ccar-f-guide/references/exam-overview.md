# CCAR-F Exam Guide — non-domain sections

Source: `labs/claude_study/ccar-f/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf`
(Version 1.1 · Effective November 2026 · Exam code CCAR-F). Section numbers below match the PDF.
Domain objectives (Section 6), sample questions (Section 9) and exercises (Section 8) live in the
domain subagents (`.claude/agents/ccar-f-domain-*.md`).

## 1. About This Certification
Validates that practitioners can make informed decisions about tradeoffs when implementing
real-world solutions with Claude. Tests foundational knowledge across **Claude Code, the Claude
Agent SDK, the Claude API, and Model Context Protocol (MCP)**.
Questions are grounded in realistic customer scenarios: agentic customer support, multi-agent
research pipelines, Claude Code in CI/CD, developer productivity tools, structured data extraction.
Candidates must show practical judgment about architecture, configuration and tradeoffs in
production, not only conceptual knowledge.

## 2. Intended Audience
A solution architect who designs and implements production applications with Claude, with
hands-on experience in:
- Building agentic applications with the Claude Agent SDK (multi-agent orchestration, subagent
  delegation, tool integration, lifecycle hooks)
- Configuring Claude Code for team workflows (CLAUDE.md, Agent Skills, MCP servers, plan mode)
- Designing MCP tool and resource interfaces for backend integration
- Prompts that produce reliable structured output (JSON schemas, few-shot, extraction patterns)
- Managing context windows (long documents, multi-turn, multi-agent handoffs)
- Integrating Claude into CI/CD (automated code review, test generation, PR feedback)
- Escalation and reliability decisions (error handling, human-in-the-loop, self-evaluation)

Typically 6+ months of practical experience with Claude APIs, Agent SDK, Claude Code and MCP.

## 3. Exam Details at a Glance
| Item | Value |
|---|---|
| Credential | Claude Certified Architect – Foundations |
| Exam code | CCAR-F |
| Number of items | 60 |
| Item format | Multiple-choice and multiple-response; each item states how many responses to select |
| Exam structure | 4 scenarios drawn from a bank of 6 |
| Time limit | 120 minutes |
| Delivery | Proctored: online proctored and/or test center |
| Passing score | Scaled 720 on a 100–1,000 scale |
| Exam fee | $125 USD |
| Validity | 12 months from award |
| Result reporting | Pass/fail + scaled score, plus percent-correct by domain |

## 4. Blueprint
| Domain | Content Domain | Weight | Subagent |
|---|---|---|---|
| 1 | Agentic Architecture & Orchestration | 27% | `ccar-f-domain-1` |
| 2 | Tool Design & MCP Integration | 18% | `ccar-f-domain-2` |
| 3 | Claude Code Configuration & Workflows | 20% | `ccar-f-domain-3` |
| 4 | Prompt Engineering & Structured Output | 20% | `ccar-f-domain-4` |
| 5 | Context Management & Reliability | 15% | `ccar-f-domain-5` |

## 5. Exam Scenarios (4 of these 6 appear, at random)
| # | Scenario | Context | Primary domains |
|---|---|---|---|
| 1 | Customer Support Resolution Agent | Agent SDK; returns, billing disputes, account issues; MCP tools `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`; target 80%+ first-contact resolution while knowing when to escalate | 1, 2, 5 |
| 2 | Code Generation with Claude Code | Code generation, refactoring, debugging, docs; custom slash commands, CLAUDE.md, plan mode vs direct execution | 3, 5 |
| 3 | Multi-Agent Research System | Coordinator delegates to web search, document analysis, synthesis, report generation subagents; cited reports | 1, 2, 5 |
| 4 | Developer Productivity with Claude | Agent SDK; explore unfamiliar codebases, legacy systems, boilerplate, automation; built-in tools (Read, Write, Bash, Grep, Glob) + MCP servers | 2, 3, 1 |
| 5 | Claude Code for Continuous Integration | Automated code review, test generation, PR feedback; actionable feedback, minimize false positives | 3, 4 |
| 6 | Structured Data Extraction | Extract from unstructured documents, validate with JSON schemas, high accuracy, edge cases, downstream integration | 4, 5 |

## 7. How to Prepare
- Build an agent with the Agent SDK: complete agentic loop with tool calling, error handling,
  session management; spawn subagents and pass context between them.
- Configure Claude Code for a real project: CLAUDE.md hierarchy, path-specific rules in
  `.claude/rules/`, custom skills with frontmatter (`context: fork`, `allowed-tools`), at least one MCP server.
- Design and test MCP tools: differentiated descriptions, structured errors with categories and
  retryable flags, test selection with ambiguous requests.
- Build a structured extraction pipeline: tool_use + JSON schemas, validation-retry loops,
  optional/nullable fields, Message Batches API.
- Practice prompt engineering: few-shot for ambiguous scenarios, explicit review criteria to reduce
  false positives, multi-pass review architectures.
- Study context management: extract structured facts from verbose tool outputs, scratchpad files,
  subagent delegation for context limits.
- Review escalation and human-in-the-loop: when to escalate (policy gaps, customer requests,
  inability to progress) vs resolve; confidence-based human review routing.

## 8. Preparation Exercises (summary; full steps are in the domain subagents)
| Exercise | Domains |
|---|---|
| 1. Build a Multi-Tool Agent with Escalation Logic | 1, 2, 5 |
| 2. Configure Claude Code for a Team Development Workflow | 3, 2 |
| 3. Build a Structured Data Extraction Pipeline | 4, 5 |
| 4. Design and Debug a Multi-Agent Research Pipeline | 1, 2, 5 |

## 9. Sample Questions: where each lives
| Q | Scenario | Topic | Answer | Subagent |
|---|---|---|---|---|
| 1 | Customer Support | Agent skips get_customer → programmatic prerequisite | A | domain-1 |
| 2 | Customer Support | get_customer vs lookup_order misrouting → better tool descriptions | B | domain-2 |
| 3 | Customer Support | 55% FCR, bad escalation calibration → explicit criteria + few-shot | A | domain-5 |
| 4 | Code Generation | Team /review command → `.claude/commands/` | A | domain-3 |
| 5 | Code Generation | Monolith → microservices → plan mode | A | domain-3 |
| 6 | Code Generation | Conventions for spread-out test files → `.claude/rules/` globs | A | domain-3 |
| 7 | Multi-Agent Research | Reports cover only visual arts → coordinator decomposition too narrow | B | domain-1 |
| 8 | Multi-Agent Research | Web search timeout → structured error context | A | domain-5 |
| 9 | Multi-Agent Research | Synthesis verification round trips → scoped verify_fact tool | A | domain-2 |
| 10 | CI | Job hangs waiting for input → `-p` flag | A | domain-3 |
| 11 | CI | Batch API for both workflows? → batch only for overnight report | A | domain-4 |
| 12 | CI | 14-file PR inconsistent review → per-file + integration passes | A | domain-4 |

## 10. How the Exam Is Scored
Criterion-referenced: measured against a fixed standard, not other candidates. Cut score set by a
formal standard-setting study (SMEs judging a minimally qualified candidate). Scaled range
100–1,000, cut score **720**; scaling equates forms of slightly different difficulty. Report: pass/fail
+ scaled score + percent correct per domain. Section percentages are informational only; pass/fail
is based on the total scaled score.

## 11. Registration and Scheduling (Anthropic Partner Academy + Pearson VUE)
1. Go to your certification page on the Anthropic Partner Academy; review exam details.
2. Download the Exam Guide; review Certification Terms and Conditions and the Exam Policy.
3. Click Register, confirm exam and exam profile, select Continue to Pearson.
4. At Pearson choose online proctoring or a test center, pick date/time, check out (price reflects any partner discount).
5. Already registered: use "Go to my Pearson account" to schedule, take the exam, view results/receipts.
6. Cancel/reschedule: OnVUE up to **1 hour** before; test center up to **48 hours** before. Later
   changes forfeit the fee. Rescheduling keeps your price (incl. discount). Canceling triggers an
   automatic refund of what you paid at Pearson checkout (7–10 business days). If paid through
   Partner Academy before 8 a.m. PT on November 12, 2026, Anthropic refunds after cancel (a few
   extra days). Refund missing after 10 business days → email certifications-support@anthropic.com.

## 12. Exam Policies
- **Identification:** valid, unexpired, government-issued photo ID; name must match registration
  exactly. Fix the name in your Partner Academy exam profile before scheduling. OnVUE syncs in
  near real time; test centers sync once per day (update at least 24 hours ahead). You can change
  the name yourself **once** (locks when you confirm your profile); later changes via
  certifications-support@anthropic.com.
- **Accommodations:** must be requested and approved by Pearson VUE *before* scheduling
  (pearsonvue.com/us/en/test-takers/accommodations).
- **Retake:** waiting period 14 days after 1st fail, 30 days after 2nd, 90 days after 3rd. Max
  4 attempts per exam in a rolling 12 months. Limits are per exam. Fee applies to each attempt.
- **No-show / late arrival:** forfeit the fee and must re-register.

## 13. Exam-Day Rules of Conduct
Stay in view of proctor/webcam (online); clear workspace (no notes, books, phones, second
monitors); no communication with anyone; no capturing/copying exam content. Prohibited: phones,
smart watches, smart glasses, headphones, study materials, recording devices. Permitted items
(e.g. proctor-provided scratch paper) are set by Pearson VUE. Misconduct → result invalidation,
credential revocation, ban from future exams.

## 14. Confidentiality / NDA
Must accept an NDA before the exam; all content (questions, options, scenarios) is Anthropic's
confidential property. Not accepting ends the session with no refund.

## 15. Credential Maintenance and Recertification
Valid 12 months. On-time renewal: review what changed + complete a **free, non-proctored**
assessment on Partner Academy. If it lapses, retake the full exam at full fee. Significant content
changes may require retaking the full exam instead of the renewal assessment. Rules of conduct
still apply to holders.

## 16. Support, Appeals, Privacy
- Name correction: update the Partner Academy exam profile before confirming it.
- certifications-support@anthropic.com: sign-in trouble, reaching Pearson, exam missing from
  Pearson account, missing partner discount, profile details you can't change.
- Pearson support (pearsonvue.com/us/en/anthropic.html): exam-day problems, other checkout issues,
  scheduling/rescheduling/canceling, accommodations, results.
- Appeals: within 14 days of the decision notice, or within 14 days of the exam date for result
  concerns; submit to Pearson VUE. The standard-setting outcome and individual item content
  cannot be appealed.
- Privacy: per Anthropic's and Pearson VUE's privacy policies and applicable law.

## 17. Appendix
### Technologies and Concepts that might appear
- **Claude Agent SDK:** agent definitions, agentic loops, stop_reason handling, hooks (PostToolUse, tool call interception), subagent spawning via Task tool, allowedTools
- **MCP:** servers, tools, resources, isError flag, tool descriptions, tool distribution, `.mcp.json`, env var expansion
- **Claude Code:** CLAUDE.md hierarchy (user/project/directory), `.claude/rules/` with YAML path-scoping, `.claude/commands/`, `.claude/skills/` with SKILL.md frontmatter (context: fork, allowed-tools, argument-hint), plan mode, direct execution, `/memory`, `/compact`, `--resume`, fork_session, Explore subagent
- **Claude Code CLI:** `-p` / `--print`, `--output-format json`, `--json-schema`
- **Claude API:** tool_use with JSON schemas, tool_choice ("auto", "any", forced), stop_reason ("tool_use", "end_turn"), max_tokens, system prompts
- **Message Batches API:** 50% savings, up to 24h window, custom_id, polling, no multi-turn tool calling
- **JSON Schema:** required vs optional, enums, nullable, "other" + detail, strict mode
- **Pydantic:** schema validation, semantic validation errors, validation-retry loops
- **Built-in tools:** Read, Write, Edit, Bash, Grep, Glob
- **Few-shot prompting:** ambiguous scenarios, format demonstration, generalization
- **Prompt chaining:** sequential focused passes
- **Context window management:** token budgets, progressive summarization, lost-in-the-middle, context extraction, scratchpad files
- **Session management:** resumption, fork_session, named sessions, session context isolation
- **Confidence scoring:** field-level confidence, calibration with labeled validation sets, stratified sampling

### In-scope topics → domain
| Topic | Domain |
|---|---|
| Agentic loop implementation (stop_reason control flow, tool results, termination) | 1 |
| Multi-agent orchestration (coordinator-subagent, decomposition, parallel, iterative refinement) | 1 |
| Subagent context management (explicit passing, state persistence, crash-recovery manifests) | 1, 5 |
| Tool interface design (descriptions, split vs consolidate, naming) | 2 |
| MCP tool and resource design (resources for catalogs, tools for actions) | 2 |
| MCP server configuration (project vs user scope, env vars, multi-server) | 2 |
| Error handling and propagation (structured errors, error categories, local recovery) | 2, 5 |
| Escalation decision-making (explicit criteria, customer preference, policy gaps) | 5 |
| CLAUDE.md configuration (hierarchy, @import, `.claude/rules/` globs) | 3 |
| Custom commands and skills (scope, context: fork, allowed-tools, argument-hint) | 3 |
| Plan mode vs direct execution | 3 |
| Iterative refinement (I/O examples, TDD iteration, interview pattern) | 3 |
| Structured output via tool_use (schema, tool_choice, nullable fields) | 4 |
| Few-shot prompting | 4 |
| Batch processing (Message Batches API) | 4 |
| Context window optimization (trimming, fact extraction, position-aware ordering) | 5 |
| Human review workflows (calibration, stratified sampling, segmentation) | 5 |
| Information provenance (claim-source mapping, temporal data, conflicts, coverage gaps) | 5 |

### Out-of-scope topics (will NOT appear)
Fine-tuning/training custom models · API authentication, billing, account management · detailed
language/framework implementation (beyond tool and schema config) · deploying/hosting MCP servers
(infra, networking, containers) · Claude internal architecture, training, weights · Constitutional
AI, RLHF, safety training · embeddings / vector DB details · computer use · vision/image analysis ·
streaming API / SSE · rate limiting, quotas, pricing calculations · OAuth, key rotation, auth
protocols · cloud-provider configs (AWS, GCP, Azure) · benchmarking / model comparison · prompt
caching implementation details (beyond knowing it exists) · token counting / tokenization.

## 18. Document Control
| Version | Change | Date |
|---|---|---|
| 1.0 | Formatting and layout updates | July 2026 |
| 1.1 | Registration, identification, and support updates | November 2026 |
