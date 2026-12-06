# ReachOut: cold emails to Indian startup founders

Add your background, get a ranked list of Indian startup founders with the reason each is relevant, review a personal email for each, test-send it to yourself, and track outreach. Built for the Proofr assignment: no API keys, free tools only.

## Run it (2 minutes)
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload
# open http://localhost:8000
```
Click **Use a sample profile**, or upload a CV (PDF, DOCX, TXT). Docker: `docker build -t reachout . && docker run -p 8000:8000 reachout`. Works on Render, Railway or Fly.io free tiers (start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`).

## Flow
| Screen | What happens | Code |
|---|---|---|
| Your background | CV text becomes education, companies, skills, interests, cities using a rule-based lexicon. You can edit every field. | `core/profile.py` |
| People | Each founder is scored 0-100 with visible reasons. | `core/match.py` |
| Profile view | Company, founder background note, and guessed email patterns. | `app.py` |
| Emails | Template built only from your facts and the dataset. Optional local LLM polish with fallback. | `core/emailgen.py` |
| Test send | Always goes to **your own address**. The founder is never the recipient. Without SMTP it saves `outbox/*.eml`. | `app.py` `/api/send` |
| Tracker | SQLite table; change status and add notes. | `outreach.db` |

## Matching (transparent, no model)
Shared background with the founder (+35), sector interest (+30), skills overlap (+8 each, max 4), same city (+10), same institute family such as IIT (+12). Every point produces a reason chip, and the email hook is chosen from the strongest reason, so emails stay true.

## Database
`data/startups.csv`: 30 startups, 65 founders, hand-curated from public knowledge (company sites, public profiles) with no scraping. Tags use the same vocabulary as the matcher. Founder background notes are left blank unless confident. **Verify before relying on it**, and extend it with more rows in the same format.

## Founder emails: approach and cost per 1,000
1. **Patterns**: generate candidates (`first@`, `first.last@`, `firstl@` …) ranked by how common each pattern is (`core/emailfind.py`).
2. **MX check**: confirm the domain accepts mail (free, DNS).
3. **SMTP RCPT probe** (`--smtp`): ask the mail server if the address exists, without sending a message. Detect catch-all domains with a random address and mark them "unverifiable". Run from a VPS because port 25 is blocked on most home networks. Many large providers (Google Workspace, M365) give ambiguous answers, so treat results as confidence, not proof.
4. **Cross-check** with public sources the company publishes (press kits, talks, GitHub commits, "contact" pages) that follow each site's terms.
5. **Bounce-safe rollout**: when finally sending for real, send in small batches and stop on any bounce.

Cost per 1,000 founders (estimates, check current prices):
- Free stack above: about ₹0 plus a small VPS, roughly ₹400-600 per month, and about 1-2 hours of runtime at 2 sec per probe.
- Paid verification APIs typically charge a few US dollars per 1,000 checks, so roughly $3-10 per 1,000 founders.
- Paid finder tools for a hit-rate boost are the most expensive option, tens of dollars per 1,000.

Run `python scripts/find_emails.py` to produce `data/founder_emails.csv` for the whole sample.

## Optional: local LLM polish
Install [Ollama](https://ollama.com), `ollama pull llama3.2:3b`, set `OLLAMA_MODEL=llama3.2:3b`. The output is rejected and the template used if it drops the founder or company name or runs long.

## Security and ethics
No keys in the repo (`.env` is git-ignored; see `.env.example`). Test sends are hard-wired to the user's own address. Do not use this to email real founders without consent and compliance with applicable law.

## Limitations
Rule-based CV parser misses unusual formats. Dataset is small and static. Email guesses are unverified in this repo's sample. Single-user, no auth. Tracker is manual.

## Ideas beyond Mapped
Reply detection via IMAP, follow-up reminders, warm-intro paths through shared connections, a founder-hiring-signal feed (new funding, open roles), and embeddings-based matching once the dataset grows.
