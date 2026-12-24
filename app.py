from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

import database
from agent import run_agent_on_text
from privacy import hide_personal_info

app = FastAPI(title="Capacity Notes Agent")


# What the web page has to send us
class Case(BaseModel):
    note: str
    names: list[str] = []


# Shows the web page
@app.get("/", include_in_schema=False)
def home():
    return FileResponse("index.html")


# Takes a note, runs the agent, saves the report and sends it back
@app.post("/reports")
def create_report(case: Case):
    note = hide_personal_info(case.note, case.names)  # only the hidden version is saved
    report = run_agent_on_text(note)
    if report is None:
        raise HTTPException(502, "The agent could not write a report for this note.")
    report_id = database.save_report(note, report)
    return {"id": report_id, "report": report}


# Lists every saved report
@app.get("/reports")
def all_reports():
    return database.list_reports()


# Shows one saved report
@app.get("/reports/{report_id}")
def one_report(report_id: int):
    saved = database.get_report(report_id)
    if saved is None:
        raise HTTPException(404, "No report with that id.")
    return saved
