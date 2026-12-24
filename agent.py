import json
import sys

import anthropic

from privacy import hide_personal_info
from search import search_guidelines

client = anthropic.Anthropic()  # reads your key from ANTHROPIC_API_KEY
MODEL = "claude-haiku-5-5"


# 1. CHECK: is this report safe to save? Returns an error message, or None if it is fine
def find_problem(note, findings):
    if not findings:
        return "ERROR: findings is empty."
    for finding in findings:
        if not isinstance(finding, dict) or "point" not in finding or "quote" not in finding:
            return "ERROR: findings must be a list of objects, each with a point and a quote."
        if finding["quote"] not in note:
            return "ERROR: this quote is not in the note: " + finding["quote"]
    return None


# Every page the agent cites must be one it really looked up
def find_bad_page(guidelines, pages_seen):
    for item in guidelines:
        if not isinstance(item, dict) or "page" not in item or "advice" not in item:
            return "ERROR: guidelines must be a list of objects, each with a page and advice."
        if item["page"] not in pages_seen:
            return "ERROR: you never looked up page " + str(item["page"])
    return None


# The assessor is busy, so never allow more than 5 questions
def find_too_many(missing_info):
    if len(missing_info) > 5:
        return "ERROR: give at most 5 questions, you gave " + str(len(missing_info))
    return None


# 2. MENU: describes the tools so Claude knows what it can ask for
tools = [
    {
        "name": "read_case",
        "description": "Read the interview note for this case.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_guidelines",
        "description": "Search Ontario's official guidelines for conducting capacity assessments. "
        "Returns the closest passages with their page numbers.",
        "input_schema": {
            "type": "object",
            "properties": {"question": {"type": "string"}},
            "required": ["question"],
        },
    },
    {
        "name": "save_report",
        "description": "Save the final report. Every quote must be copied exactly from the note.",
        "input_schema": {
            "type": "object",
            "properties": {
                "findings": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "point": {"type": "string"},
                            "quote": {"type": "string"},
                        },
                        "required": ["point", "quote"],
                    },
                },
                "missing_info": {"type": "array", "items": {"type": "string"}},
                "guidelines": {
                    "type": "array",
                    "description": "Advice from the guidelines that fits this case. "
                    "Only cite pages returned by search_guidelines.",
                    "items": {
                        "type": "object",
                        "properties": {
                            "page": {"type": "integer"},
                            "advice": {"type": "string"},
                        },
                        "required": ["page", "advice"],
                    },
                },
            },
            "required": ["findings", "missing_info", "guidelines"],
        },
    },
]

# 3. RULES: what the agent should and should not do
RULES = """You help a capacity assessor organize interview notes about finances.
Read the case, then save a report with:
- findings: what the client understands or is unsure about, each with an exact quote
- missing_info: only the 5 most important questions the assessor still needs to ask, each one short
Put the finding with the most serious money or safety risk first.
Report only what the note says. Do not guess the reasons behind it.
Never say whether the client has or lacks capacity. The assessor decides that.
Never show results about unrelated topics just say there is no enough info about it.
Search the guidelines about the main concerns.
Put the useful advice in the report with the page number."""


# 4. AGENT: runs the loop on one note and returns the report (None if it never saved one)
def run_agent_on_text(text, names=()):
    note = hide_personal_info(text, names)
    report = None
    pages_seen = set()
    messages = [{"role": "user", "content": "Please prepare the report for this case."}]

    for step in range(12):
        response = client.messages.create(
            model=MODEL, max_tokens=4000, system=RULES, tools=tools, messages=messages
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            break

        results = []
        for block in response.content:
            if block.type == "tool_use":
                if block.name == "read_case":
                    output = note
                elif block.name == "search_guidelines":
                    found = search_guidelines(block.input.get("question", ""))
                    pages_seen.update(result["page"] for result in found)
                    output = json.dumps(found) if found else "Nothing relevant found."
                else:
                    findings = block.input.get("findings", [])
                    guidelines = block.input.get("guidelines", [])
                    output = find_problem(note, findings) or find_bad_page(guidelines, pages_seen) or find_too_many(block.input.get("missing_info", []))
                    if output is None:
                        report = {
                            "findings": findings,
                            "missing_info": block.input.get("missing_info", []),
                            "guidelines": guidelines,
                        }
                        output = "Report saved."
                print("  ", block.name, "->", output[:70])
                results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": output}
                )
        messages.append({"role": "user", "content": results})

    return report


# Same thing, but reads the note from a file
def run_agent(case_file, names=()):
    with open(case_file, encoding="utf-8") as file:
        return run_agent_on_text(file.read(), names)


# 5. START: only runs when you type "py agent.py case_01.txt"
if __name__ == "__main__":
    report = run_agent(sys.argv[1], sys.argv[2:])
    with open("report.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
    print(json.dumps(report, indent=2))
