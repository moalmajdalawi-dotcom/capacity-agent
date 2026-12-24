import json
import sys

import anthropic
from privacy import hide_personal_info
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


# 2. MENU: describes the tools so Claude knows what it can ask for
tools = [
    {
        "name": "read_case",
        "description": "Read the interview note for this case.",
        "input_schema": {"type": "object", "properties": {}},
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
            },
            "required": ["findings", "missing_info"],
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
Never say whether the client has or lacks capacity. The assessor decides that."""


# 4. AGENT: runs the loop on one case and returns the report (None if it never saved one)
def run_agent(case_file, names=()):
    with open(case_file, encoding="utf-8") as file:
        note = hide_personal_info(file.read(), names)

    report = None
    messages = [{"role": "user", "content": "Please prepare the report for this case."}]
    

    for step in range(8):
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
                else:
                    findings = block.input.get("findings", [])
                    output = find_problem(note, findings)
                    if output is None:
                        report = {
                            "findings": findings,
                            "missing_info": block.input.get("missing_info", []),
                        }
                        output = "Report saved."
                print("  ", block.name, "->", output[:70])
                results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": output}
                )
        messages.append({"role": "user", "content": results})

    return report


# 5. START: only runs when you type "py agent.py case_01.txt"
if __name__ == "__main__":
    report = run_agent(sys.argv[1], sys.argv[2:])
    with open("report.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
    print(json.dumps(report, indent=2))
