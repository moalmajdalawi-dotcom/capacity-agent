import json
import anthropic

client = anthropic.Anthropic()  # reads your key from ANTHROPIC_API_KEY
MODEL = "claude-haiku-5-5"

with open("case_02.txt", encoding="utf-8") as file:
    note = file.read()


# 1. TOOLS: normal Python functions the agent is allowed to use
def read_case():
    return note


def save_report(findings, missing_info):
    for finding in findings:
        if not isinstance(finding, dict) or "point" not in finding or "quote" not in finding:
            return "ERROR: findings must be a list of objects, each with a point and a quote."
        if finding["quote"] not in note:
            return "ERROR: this quote is not in the note: " + finding["quote"]

    report = {"findings": findings, "missing_info": missing_info}
    with open("report.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
    return "Report saved."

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

# 4. LOOP: Claude asks for a tool, we run it, we send the result back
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
            print("Agent uses:", block.name)
            if block.name == "read_case":
                output = read_case()
            else:
                output = save_report(**block.input)
            print("   Result:", output[:80])
            results.append(
                {"type": "tool_result", "tool_use_id": block.id, "content": output}
            )
    messages.append({"role": "user", "content": results})

for block in response.content:
    if block.type == "text":
        print(block.text)
