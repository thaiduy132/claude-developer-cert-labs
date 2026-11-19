"""Build source_by_domain.html: the saved practice page, with questions split into the 8 exam domains.

The page is a Next.js app whose question data lives in the embedded `self.__next_f.push(...)`
payload, not in the visible HTML. This script edits that payload:
  - replaces the single topic with one topic per domain (shown in the "All topics" filter)
  - sets each question's topicId from domain_map.json
  - with --reorder: also reorders the questions so each domain's questions are contiguous

The page numbers questions by POSITION, so the default keeps the original order: "Question 9"
on the page stays Q9 in CCDV-F_Questions_by_Domain.md, domain_map.json and the study guide.
With --reorder, the page numbers no longer match those references.

source.html is left untouched (export scripts parse it).

Usage: python build_domain_view.py [--reorder]
"""
import sys
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "source.html"
OUT = HERE / "source_by_domain.html"

DOMAINS = {
    1: ("Agents and Workflows", "14.7%", "Agent architecture, Agent SDK, subagents, workflow patterns, frameworks."),
    2: ("Applications and Integration", "33.1%", "Claude API mechanics, application design, software engineering, configuration, requirements, life cycle."),
    3: ("Claude Code", "3.1%", "Settings and permissions, CLAUDE.md hierarchy, headless mode, sessions."),
    4: ("Eval, Testing, and Debugging", "2.6%", "Testing strategy, traces, failure modes."),
    5: ("Model Selection and Optimization", "16.8%", "LLM fundamentals, model choice, cost and token management, caching."),
    6: ("Prompt and Context Engineering", "11.0%", "Prompt engineering, context engineering, output handling."),
    7: ("Security and Safety", "8.1%", "Prompt injection, PII, secrets, guardrails, hooks."),
    8: ("Tools and MCPs", "10.6%", "Tool design, built-in vs custom tools, Skills, MCP servers, plugins."),
}
ORDER = [2, 5, 1, 6, 8, 7, 3, 4]  # highest exam weight first

PUSH_RE = re.compile(r"<script>self\.__next_f\.push\((.*?)\)</script>", re.S)


def topic_id(d: int) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", DOMAINS[d][0].lower()).strip("-")
    return f"d{d}-{slug}"


def find_array(payload: str, key: str) -> tuple[int, int, list]:
    """Return (start, end, value) of the JSON array that follows `"key":` (must occur once)."""
    marker = f'"{key}":'
    assert payload.count(marker) == 1, f"{marker} found {payload.count(marker)} times"
    start = payload.index(marker) + len(marker)
    value, end = json.JSONDecoder().raw_decode(payload, start)
    assert isinstance(value, list)
    return start, end, value


def main() -> None:
    html = SRC.read_text(encoding="utf-8")
    domain_map = json.loads((HERE / "domain_map.json").read_text(encoding="utf-8"))

    pushes = list(PUSH_RE.finditer(html))
    chunks = [json.loads(m.group(1)) for m in pushes]
    assert pushes and all(c[0] == 1 and isinstance(c[1], str) for c in chunks), "unexpected push format"
    payload = "".join(c[1] for c in chunks)

    # --- questions: reassign topicId and reorder (values like "$1a" are payload references; kept as-is)
    q_start, q_end, questions = find_array(payload, "questions")
    assert len(questions) == len(domain_map) == 110
    rank = {d: i for i, d in enumerate(ORDER)}
    for q in questions:
        q["topicId"] = topic_id(domain_map[q["id"]]["domain"])
    if "--reorder" in sys.argv:
        questions.sort(key=lambda q: (rank[domain_map[q["id"]]["domain"]], int(q["id"][-3:])))
    new_questions = json.dumps(questions, ensure_ascii=False, separators=(",", ":"))

    # --- topics: one per domain, in the same order
    t_start, t_end, topics = find_array(payload, "topics")
    assert len(topics) == 1
    counts = Counter(domain_map[q["id"]]["domain"] for q in questions)
    new_topics = json.dumps(
        [
            {
                "id": topic_id(d),
                "title": f"D{d}. {DOMAINS[d][0]} ({DOMAINS[d][1]})",
                "description": f"{counts[d]} questions. {DOMAINS[d][2]}",
            }
            for d in ORDER
        ],
        ensure_ascii=False,
        separators=(",", ":"),
    )

    assert t_end < q_start  # topics come before questions in the payload
    payload = payload[:t_start] + new_topics + payload[t_end:q_start] + new_questions + payload[q_end:]
    assert "\n" not in new_questions and "\n" not in new_topics  # JSON rows must stay on one line

    # --- write the whole payload back as one push, in place of the original pushes
    script_body = json.dumps([1, payload], ensure_ascii=False).replace("<", "\\u003c")
    first, last = pushes[0], pushes[-1]
    between = html[first.start():last.end()]
    others = PUSH_RE.sub("", between)  # keep any non-push markup that sat between the pushes
    new_html = (
        html[:first.start()]
        + f"<script>self.__next_f.push({script_body})</script>"
        + others
        + html[last.end():]
    )
    OUT.write_text(new_html, encoding="utf-8")

    for d in ORDER:
        print(f"{topic_id(d):42} {counts[d]:3} questions")
    print(f"Wrote {OUT.name} ({len(new_html):,} bytes)")


if __name__ == "__main__":
    main()
