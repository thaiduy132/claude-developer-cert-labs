"""Classify the CCDV-F practice questions into the 8 exam domains.

Reads questions.json, writes:
  - domain_map.json                 (question id -> domain, subdomain)
  - CCDV-F_Questions_by_Domain.md   (questions grouped by domain, answers collapsed)
"""
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent

DOMAINS = {
    1: ("Agents and Workflows", "14.7%"),
    2: ("Applications and Integration", "33.1%"),
    3: ("Claude Code", "3.1%"),
    4: ("Eval, Testing, and Debugging", "2.6%"),
    5: ("Model Selection and Optimization", "16.8%"),
    6: ("Prompt and Context Engineering", "11.0%"),
    7: ("Security and Safety", "8.1%"),
    8: ("Tools and MCPs", "10.6%"),
}

# Display order: highest exam weight first
ORDER = [2, 5, 1, 6, 8, 7, 3, 4]

# question number -> (domain, subdomain)
MAP = {
    1: (7, "Guardrails & safe deployment"),
    2: (7, "Identity, secrets & key management"),
    3: (8, "Agentic customisation"),
    4: (8, "Agentic customisation"),
    5: (6, "Output handling"),
    6: (6, "Prompt engineering"),
    7: (6, "Output handling"),
    8: (1, "Agent patterns & frameworks"),
    9: (2, "Systems life cycle"),
    10: (6, "Output handling"),
    11: (8, "Tool implementation"),
    12: (2, "Claude application design"),
    13: (6, "Context engineering"),
    14: (5, "Cost & token management"),
    15: (6, "Context engineering"),
    16: (7, "AI application security"),
    17: (8, "Tool implementation"),
    18: (7, "Claude hooks"),
    19: (1, "Agent patterns & frameworks"),
    20: (1, "Agent construction with Claude"),
    21: (1, "Agent construction with Claude"),
    22: (4, "Testing"),
    23: (2, "Software engineering foundations"),
    24: (5, "LLM fundamentals"),
    25: (2, "Claude application design"),
    26: (1, "Agent patterns & frameworks"),
    27: (2, "Claude application design"),
    28: (2, "Understanding requirements"),
    29: (2, "Systems life cycle"),
    30: (3, "Settings & permissions"),
    31: (5, "Technical fundamentals"),
    32: (6, "Prompt engineering"),
    33: (2, "Claude API mechanics"),
    34: (1, "Agent architecture (workflows)"),
    35: (2, "Understanding requirements"),
    36: (2, "Configuration management"),
    37: (2, "Claude API mechanics"),
    38: (6, "Context engineering"),
    39: (4, "Debugging"),
    40: (5, "Model selection & trade-offs"),
    41: (2, "Configuration management"),
    42: (6, "Prompt engineering"),
    43: (4, "Debugging"),
    44: (3, "CLAUDE.md hierarchy"),
    45: (1, "Agent architecture"),
    46: (4, "Debugging"),
    47: (5, "Model selection & trade-offs"),
    48: (3, "Headless mode"),
    49: (2, "Software engineering foundations"),
    50: (5, "Cost & token management"),
    51: (6, "Context engineering"),
    52: (8, "MCP server development"),
    53: (5, "LLM fundamentals"),
    54: (2, "Claude API mechanics"),
    55: (7, "AI application security"),
    56: (8, "MCP server development"),
    57: (2, "Software engineering foundations"),
    58: (5, "LLM fundamentals"),
    59: (2, "Claude API mechanics"),
    60: (1, "Agent architecture"),
    61: (8, "Tool implementation"),
    62: (4, "Debugging"),
    63: (5, "Technical fundamentals"),
    64: (6, "Prompt engineering"),
    65: (8, "MCP server development"),
    66: (7, "AI application security"),
    67: (2, "Configuration management"),
    68: (2, "Configuration management"),
    69: (6, "Output handling"),
    70: (1, "Agent architecture (workflows)"),
    71: (7, "AI application security"),
    72: (6, "Prompt engineering"),
    73: (5, "Cost & token management"),
    74: (5, "Model selection & trade-offs"),
    75: (8, "Agentic customisation"),
    76: (1, "Agent construction with Claude"),
    77: (1, "Agent construction with Claude"),
    78: (1, "Agent patterns & frameworks"),
    79: (1, "Agent patterns & frameworks"),
    80: (5, "Model selection & trade-offs"),
    81: (6, "Context engineering"),
    82: (2, "Claude application design"),
    83: (1, "Agent construction with Claude"),
    84: (1, "Agent construction with Claude"),
    85: (1, "Agent construction with Claude"),
    86: (3, "Session management"),
    87: (2, "Claude API mechanics"),
    88: (3, "Settings & permissions"),
    89: (8, "Agentic customisation"),
    90: (5, "Model selection & trade-offs"),
    91: (2, "Claude API mechanics"),
    92: (2, "Claude API mechanics"),
    93: (5, "Cost & token management"),
    94: (2, "Claude API mechanics"),
    95: (5, "LLM fundamentals"),
    96: (5, "Cost & token management"),
    97: (1, "Agent construction with Claude"),
    98: (6, "Prompt engineering"),
    99: (6, "Output handling"),
    100: (8, "Tool implementation"),
    101: (6, "Prompt engineering"),
    102: (1, "Agent construction with Claude"),
    103: (7, "AI application security"),
    104: (7, "AI application security"),
    105: (7, "Guardrails & safe deployment"),
    106: (7, "Claude hooks"),
    107: (7, "Claude hooks"),
    108: (1, "Agent construction with Claude"),
    109: (8, "Tool implementation"),
    110: (8, "Agentic customisation"),
}


def text_of(blocks: list[dict]) -> str:
    return "\n\n".join(b.get("text", "").strip() for b in blocks if b.get("text"))


def main() -> None:
    questions = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    by_num = {int(q["id"].rsplit("q", 1)[1]): q for q in questions}

    missing = sorted(set(by_num) - set(MAP))
    extra = sorted(set(MAP) - set(by_num))
    if missing or extra:
        raise SystemExit(f"Mapping mismatch. Unmapped: {missing}  Unknown: {extra}")

    # domain_map.json
    domain_map = {
        q["id"]: {"domain": MAP[n][0], "domain_name": DOMAINS[MAP[n][0]][0], "subdomain": MAP[n][1]}
        for n, q in sorted(by_num.items())
    }
    (HERE / "domain_map.json").write_text(json.dumps(domain_map, indent=2) + "\n", encoding="utf-8")

    grouped: dict[int, list[int]] = defaultdict(list)
    for n in sorted(by_num):
        grouped[MAP[n][0]].append(n)

    out = ["# CCDV-F Practice Questions by Domain", ""]
    out.append(f"{len(by_num)} questions from `questions.json`, grouped into the 8 exam domains "
               "(highest exam weight first). Answers are collapsed: try each question before opening it.")
    out += ["", "## Summary", "", "| Domain | Exam weight | Questions | Share of this set | Question numbers |",
            "|---|---|---|---|---|"]
    for d in ORDER:
        name, weight = DOMAINS[d]
        nums = grouped[d]
        anchor = f"domain-{d}"
        out.append(f"| [D{d}. {name}](#{anchor}) | {weight} | {len(nums)} | "
                   f"{len(nums) / len(by_num):.0%} | {', '.join(map(str, nums))} |")
    out += ["", "> Some questions touch two domains (e.g. caching is both API mechanics and cost). "
            "Each one is filed under the domain its question stem is mainly testing.", ""]

    for d in ORDER:
        name, weight = DOMAINS[d]
        nums = grouped[d]
        out += ["---", "", f'<a id="domain-{d}"></a>', "", f"## Domain {d}: {name} ({weight}) - {len(nums)} questions", ""]

        by_sub: dict[str, list[int]] = defaultdict(list)
        for n in nums:
            by_sub[MAP[n][1]].append(n)
        out.append("Subdomains: " + "; ".join(f"**{s}** ({len(v)})" for s, v in by_sub.items()))
        out.append("")

        for sub, sub_nums in by_sub.items():
            out += [f"### {sub}", ""]
            for n in sub_nums:
                q = by_num[n]
                inter = q["interaction"]
                kind = " *(select all that apply)*" if inter["type"] == "multiple_choice" else ""
                out += [f"#### Q{n}{kind}", "", text_of(q["prompt"]), ""]
                for o in inter["options"]:
                    out.append(f"- **{o['id'].upper()}.** {o['label']}")
                correct = ", ".join(i.upper() for i in inter["correctOptionIds"])
                expl = text_of(q.get("explanation", []))
                out += ["", "<details><summary>Answer</summary>", "", f"**Correct: {correct}**", ""]
                if expl:
                    out += [expl, ""]
                out += ["</details>", ""]

    (HERE / "CCDV-F_Questions_by_Domain.md").write_text("\n".join(out), encoding="utf-8")

    for d in ORDER:
        print(f"D{d} {DOMAINS[d][0]:34} {len(grouped[d]):3}  (exam {DOMAINS[d][1]})")


if __name__ == "__main__":
    main()
