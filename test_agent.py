from agent import find_problem
from evaluate import check
from privacy import hide_personal_info 
NOTE = "She is unsure about her debts. Her son helps with banking."


# A real quote should be accepted
def test_real_quote_is_accepted():
    findings = [{"point": "Unsure about debts", "quote": "She is unsure about her debts."}]
    assert find_problem(NOTE, findings) is None


# The bug from day one: Claude sent plain text instead of objects
def test_wrong_format_is_rejected():
    findings = ["She is unsure about her debts."]
    assert "ERROR" in find_problem(NOTE, findings)


# More than 5 questions should fail the evaluation
def test_too_many_questions_fails():
    report = {
        "findings": [{"point": "Unsure about debts", "quote": "She is unsure about her debts."}],
        "missing_info": ["q1", "q2", "q3", "q4", "q5", "q6"],
    }
    case = {"must_quote": ["debts"]}
    assert "more than 5 questions" in check(report, case)


# YOUR TURN: write test_made_up_quote_is_rejected here
def test_made_up_quote_is_rejected(): 
 findings = [{"point": "her savings", "quote":"when he asked about her savings"}]
 assert "ERROR" in find_problem(NOTE, findings) 

# Phone numbers should be hidden in every common format
def test_phone_is_hidden():
    for phone in ["905-555-0142", "(905) 555-0142", "9055550142"]:
        assert "[PHONE]" in hide_personal_info("Call " + phone + ".")