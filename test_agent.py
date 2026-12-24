import database
from agent import find_bad_page, find_problem
from evaluate import check
from privacy import hide_personal_info
from search import keep_good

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


# A client's name should never get through
def test_name_is_hidden():
    result = hide_personal_info("Mary Smith called. Mary was upset.", ["Mary Smith", "Mary"])
    assert "Mary" not in result


# The agent may only cite pages it really looked up
def test_made_up_page_is_rejected():
    guidelines = [{"page": 99, "advice": "Ask about bills."}]
    assert "ERROR" in find_bad_page(guidelines, {19, 40})
    assert find_bad_page(guidelines, {99}) is None


# YOUR TURN: write test_weak_results_are_dropped here
# Weak matches like "best pizza in Oshawa" should be dropped
def test_weak_results_are_dropped():
    results = [{"page": 43, "score": 0.45}, {"page": 19, "score": 0.65}]
    assert keep_good(results) == [{"page": 19, "score": 0.65}]

# A saved report should come back the same, and the newest should be listed first
def test_reports_are_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_FILE", str(tmp_path / "test.db"))
    first = database.save_report("note one", {"findings": []})
    second = database.save_report("note two", {"findings": ["x"]})
    assert database.get_report(second)["report"] == {"findings": ["x"]}
    assert database.get_report(999) is None
    assert [row["id"] for row in database.list_reports()] == [second, first]
# Hiding "Ann" should not damage words like "cannot"
def test_name_inside_word_is_kept():
    result = hide_personal_info("Ann cannot pay.", ["Ann"])
    assert result == "[NAME] cannot pay."