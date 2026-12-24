from agent import run_agent

# What a good report must contain for each case
CASES = [
    {
        "file": "case_01.txt",
        "must_quote": ["2400 dollars", "unsure about her debts", "hydro bill"],
    },
    {
        "file": "case_02.txt",
        "must_quote": ["1900 dollars", " 900 dollars", "pays his rent", "3000 dollars"],
        "first": "3000 dollars",
        "speaker": "daughter",
    },
    {
        "file": "case_03.txt",
        "must_quote": ["budget", "power bill"],
    },
    {
        "file": "case_04.txt",
        "must_quote": ["could not name her bank", "loan paper"],
        "speaker": "instruct",

     },
     {
        "file": "case_05.txt",
        "must_quote": ["answered every question", "the most educated person"],
    
     
     
        
    },
]


# Returns a list of everything wrong with the report. An empty list means PASS
def check(report, case):
    if report is None:
        return ["no report was saved"]

    problems = []
    findings = report["findings"]

    for text in case["must_quote"]:
        if not any(text in finding["quote"] for finding in findings):
            problems.append("missed: " + text)

    if "first" in case and case["first"] not in findings[0]["quote"]:
        problems.append("most serious risk is not first")

    if len(report["missing_info"]) > 5:
        problems.append("more than 5 questions")

    for finding in findings:
        point = finding["point"].lower()
        if "capacity" in point and case.get("speaker", "nobody") not in point:
            problems.append("talks about capacity: " + finding["point"])

    return problems


if __name__ == "__main__":
    passed = 0
    for case in CASES:
        print(case["file"])
        problems = check(run_agent(case["file"]), case)
        if problems:
            for problem in problems:
                print("   FAIL", problem)
        else:
            print("   PASS")
            passed = passed + 1

    print("Score:", passed, "out of", len(CASES))
