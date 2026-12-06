
import os
import smtplib
import sqlite3
import time

from email.message import EmailMessage
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from core import emailfind, emailgen, match, profile as prof


ROOT = Path(__file__).parent
DB = ROOT / "outreach.db"

STATUSES = [
    "drafted",
    "test_sent",
    "contacted",
    "replied",
    "meeting",
    "no_response",
    "closed",
]

app = FastAPI(title="ReachOut")


# ---------------- DATABASE ----------------

def db():
    connection = sqlite3.connect(DB)
    connection.row_factory = sqlite3.Row

    connection.execute("""
        CREATE TABLE IF NOT EXISTS outreach (
            pid TEXT PRIMARY KEY,
            founder TEXT,
            company TEXT,
            subject TEXT,
            body TEXT,
            status TEXT,
            note TEXT DEFAULT '',
            updated REAL
        )
    """)

    return connection


# ---------------- REQUEST MODELS ----------------

class Match(BaseModel):
    profile: dict
    limit: int = 20


class Draft(BaseModel):
    profile: dict
    pid: str


class Send(BaseModel):
    pid: str
    subject: str
    body: str
    my_email: str


class Status(BaseModel):
    status: str
    note: str = ""


# ---------------- HELPERS ----------------

def get_person(pid):
    if pid not in match.BY_ID:
        raise HTTPException(404, "Unknown founder")

    return match.BY_ID[pid]


def save(pid, subject=None, body=None, status=None, note=None):
    person = get_person(pid)

    with db() as connection:
        row = connection.execute(
            "SELECT * FROM outreach WHERE pid = ?",
            (pid,)
        ).fetchone()

        if row:
            connection.execute("""
                UPDATE outreach
                SET subject = ?,
                    body = ?,
                    status = ?,
                    note = ?,
                    updated = ?
                WHERE pid = ?
            """, (
                subject if subject is not None else row["subject"],
                body if body is not None else row["body"],
                status if status is not None else row["status"],
                note if note is not None else row["note"],
                time.time(),
                pid
            ))

        else:
            connection.execute("""
                INSERT INTO outreach
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                pid,
                person["founder"],
                person["startup"]["name"],
                subject,
                body,
                status or "drafted",
                note or "",
                time.time()
            ))


# ---------------- PROFILE ----------------

@app.post("/api/profile/parse")
async def parse(
    file: Optional[UploadFile] = File(None),
    text: str = Form("")
):
    if file is not None:
        text = prof.read_text(file.filename, await file.read())

    if len(text.strip()) < 20:
        raise HTTPException(
            400,
            "Paste your CV text or upload a PDF, DOCX or TXT file."
        )

    return prof.extract(text)


# ---------------- MATCHING ----------------

@app.post("/api/match")
def do_match(req: Match):
    return match.rank(req.profile, req.limit)


# ---------------- FOUNDER PROFILE ----------------

@app.get("/api/person/{pid}")
def person(pid: str):
    p = get_person(pid)

    others = [
        item["founder"]
        for item in match.PEOPLE
        if item["startup"]["id"] == p["startup"]["id"]
        and item["pid"] != pid
    ]

    return {
        **p,
        "cofounders": others
    }


# ---------------- EMAIL DISCOVERY ----------------

@app.get("/api/emails/{pid}")
def emails(pid: str, smtp: bool = False):
    p = get_person(pid)

    return emailfind.find(
        p["founder"],
        p["startup"]["domain"],
        smtp=smtp
    )


# ---------------- EMAIL DRAFTING ----------------

@app.post("/api/draft")
def draft(req: Draft):
    p = get_person(req.pid)

    _, reasons = match.score(req.profile, p)

    generated = emailgen.draft(
        req.profile,
        p,
        reasons
    )

    save(
        req.pid,
        generated["subject"],
        generated["body"],
        status="drafted"
    )

    return generated


# ---------------- TEST EMAIL ----------------

@app.post("/api/send")
def send(req: Send):
    """
    Test email is sent ONLY to the user's own email address.

    If SMTP is not configured, save an EML file locally.
    Never send to the founder.
    """

    p = get_person(req.pid)

    if "@" not in req.my_email:
        raise HTTPException(
            400,
            "Add your own email address in step 1 first."
        )

    msg = EmailMessage()

    msg["Subject"] = f"[TEST for {p['founder']}] {req.subject}"
    msg["From"] = os.getenv("SMTP_USER", req.my_email)
    msg["To"] = req.my_email

    msg.set_content(req.body)

    host = os.getenv("SMTP_HOST")

    # SMTP configured: send only to the user's own email.
    if host:
        try:
            smtp_user = os.getenv("SMTP_USER")
            smtp_pass = os.getenv("SMTP_PASS")

            if not smtp_user or not smtp_pass:
                raise HTTPException(
                    500,
                    "SMTP_USER or SMTP_PASS is missing."
                )

            with smtplib.SMTP(
                host,
                int(os.getenv("SMTP_PORT", 587)),
                timeout=20
            ) as server:

                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)

            message = f"Test email sent to {req.my_email}"

            # Only mark test_sent after successful delivery.
            save(
                req.pid,
                req.subject,
                req.body,
                status="test_sent"
            )

        except HTTPException:
            raise

        except Exception as error:
            raise HTTPException(
                502,
                f"SMTP failed: {error}"
            )

    else:
        # SMTP unavailable: save a local EML file.
        outbox = ROOT / "outbox"
        outbox.mkdir(exist_ok=True)

        file_path = outbox / f"{req.pid}.eml"
        file_path.write_bytes(bytes(msg))

        message = (
            "SMTP not configured. "
            f"Test email saved locally to outbox/{req.pid}.eml. "
            "It was NOT delivered."
        )

        # Keep status as drafted, not test_sent.
        save(
            req.pid,
            req.subject,
            req.body,
            status="drafted"
        )

    return {
        "ok": True,
        "message": message
    }


# ---------------- OUTREACH TRACKER ----------------

@app.get("/api/outreach")
def outreach():
    with db() as connection:
        rows = connection.execute("""
            SELECT *
            FROM outreach
            ORDER BY updated DESC
        """).fetchall()

        return [dict(row) for row in rows]


@app.post("/api/outreach/{pid}/status")
def set_status(pid: str, s: Status):
    get_person(pid)

    if s.status not in STATUSES:
        raise HTTPException(
            400,
            "Invalid outreach status"
        )

    save(
        pid,
        status=s.status,
        note=s.note
    )

    return {"ok": True}


# ---------------- APP METADATA ----------------

@app.get("/api/meta")
def meta():
    return {
        "startups": len({
            p["startup"]["id"]
            for p in match.PEOPLE
        }),
        "people": len(match.PEOPLE),
        "statuses": STATUSES,
        "ollama": bool(os.getenv("OLLAMA_MODEL")),
        "smtp": bool(os.getenv("SMTP_HOST"))
    }


# ---------------- FRONTEND ----------------

@app.get("/")
def index():
    return FileResponse(
        ROOT / "static" / "index.html"
    )


app.mount(
    "/static",
    StaticFiles(directory=ROOT / "static"),
    name="static"
)
