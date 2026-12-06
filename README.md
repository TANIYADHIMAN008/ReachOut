# ReachOut – Founder Discovery & Cold Email Outreach

ReachOut is a web application built for discovering relevant founders at Indian startups, ranking them based on a candidate's background, generating personalized cold-email drafts, and tracking outreach activity.

The project was developed for the Proofr Full-Stack Tech Internship assignment.

**Key principle:** ReachOut helps prepare and organize outreach. It does not automatically send emails to real startup founders.

## Features

- **CV and profile extraction:** Upload a PDF, DOCX, or TXT CV, or enter profile information manually.
- **Editable profile:** Review and edit extracted skills, education, companies, interests, and preferred cities.
- **Founder discovery:** Explore a custom dataset of 30 Indian startups and 65 founder records.
- **Transparent matching:** Rank founders with a score from 0–100 and human-readable matching reasons.
- **Founder profiles:** View startup information, founder background notes, and possible email patterns.
- **Email discovery:** Generate candidate email addresses using common naming conventions and check domain MX records.
- **Personalized email drafts:** Generate concise emails using the user's profile and relevant startup information.
- **Optional AI polishing:** Use a local Ollama model to improve email wording.
- **Outreach tracker:** Save outreach statuses and notes in SQLite.
- **Safe test-email workflow:** Send test emails only to the user's own address when SMTP is configured. Otherwise, save them locally as `.eml` files without delivery.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main application logic |
| FastAPI | Backend and API endpoints |
| Uvicorn | Application server |
| HTML, CSS, JavaScript | Frontend |
| SQLite | Outreach tracking |
| CSV | Startup and founder dataset |
| pypdf | PDF CV text extraction |
| python-docx | DOCX CV text extraction |
| dnspython | DNS and MX-record lookup |
| Ollama (optional) | Local AI email polishing |

The application does not require paid API keys for profile extraction, matching, or basic email generation.

## Project Structure

```text
ReachOut/
│
├── app.py
├── requirements.txt
├── README.md
├── Dockerfile
├── .env.example
├── .gitignore
│
├── core/
│   ├── __init__.py
│   ├── profile.py
│   ├── match.py
│   ├── emailfind.py
│   └── emailgen.py
│
├── data/
│   └── startups.csv
│
├── scripts/
│   └── find_emails.py
│
└── static/
    └── index.html
```

The SQLite database and local test-email output are generated during application use and are not included in the repository.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/TANIYADHIMAN008/ReachOut.git
cd ReachOut
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the application

```bash
uvicorn app:app --reload
```

### 5. Open ReachOut

Visit:

```text
http://127.0.0.1:8000
```

You can use the sample profile or upload your own CV to explore the application.

## How It Works

### 1. Profile Extraction

The profile module (`core/profile.py`) extracts text from supported CV formats and identifies information such as:

- Skills
- Educational institutions
- Degrees
- Companies and work experience
- Interests
- Email addresses
- Cities

The extraction process uses predefined keywords, aliases, and regular expressions. Extracted information can be edited before matching.

### 2. Founder Matching

The matching engine (`core/match.py`) compares the candidate's profile against founder records.

The scoring system uses the following factors:

| Matching factor | Points |
|---|---:|
| Shared education or company background | +35 each |
| Related institute network | +12 |
| Matching sector or interest | +30 |
| Matching skills | +8 each, maximum four |
| Preferred city | +10 |
| Lead founder tie-breaker | +2 |

The final score is capped at 100.

Each match includes an explanation of the factors contributing to its score.

The score is a rule-based relevance heuristic, not a probability of receiving a reply or interview.

### 3. Email Discovery

The email-finding module (`core/emailfind.py`) generates possible professional email addresses using common naming conventions, such as:

- `firstname@domain.com`
- `firstname.lastname@domain.com`
- `firstnamelastname@domain.com`
- `firstname + last initial`
- `first initial + lastname`

The module also performs DNS MX-record lookup to check whether a domain has mail-routing records.

An optional SMTP recipient probe can inspect a mail server's response without sending an email. However, mail servers may block probes, accept all addresses, or return inconclusive responses.

**Important:** A generated email pattern or successful MX lookup does not confirm that a mailbox exists. Email candidates are treated as unverified.

### 4. Personalized Email Generation

The email-generation module (`core/emailgen.py`) creates personalized drafts using:

- Candidate background and skills
- Founder name
- Startup information
- Relevant matching reasons
- Available education and experience details

An optional local Ollama integration can polish the wording. Basic validation checks are applied, and the original template is used as a fallback when polishing fails validation.

The user reviews and edits the generated draft before using it.

### 5. Outreach Tracking

The application uses SQLite to store outreach records.

Users can update statuses and add notes through the tracker interface. Changes persist after refreshing the application.

### 6. Test Email Workflow

The application supports testing the email workflow without contacting real founders.

- When SMTP is configured, test emails are restricted to the user's own email address.
- When SMTP is not configured, the application saves an `.eml` file in the local `outbox/` directory.
- Saving an `.eml` file does not mean the email was delivered.

## Email Discovery: Cost and Limitations

The project uses free DNS-based checks and pattern generation.

| Method | Approximate cost | Limitation |
|---|---:|---|
| Pattern generation | ₹0 | Generates possible addresses only |
| DNS MX lookup | ₹0 | Confirms domain mail routing, not mailbox existence |
| Optional SMTP probing | Infrastructure-dependent | Responses may be blocked or inconclusive |
| Paid verification services | Depends on provider | Not used in this project |

The current implementation does not use a paid email-verification API and does not claim verified founder mailboxes.

Any infrastructure or third-party verification costs would depend on the provider, usage, and current pricing.

## Running the Email Discovery Script

The repository includes a helper script:

```bash
python scripts/find_emails.py
```

Review the script's options and output before running it. Generated email candidates should be treated as unverified.

## Optional: Local AI Email Polishing

ReachOut can optionally use Ollama for local email wording improvements.

For example:

```bash
ollama pull llama3.2:3b
```

Configure the model using the environment variables supported by the application:

```text
OLLAMA_MODEL=llama3.2:3b
```

Without Ollama, the basic template-based email generation continues to work.

## Security and Responsible Use

- Do not commit real API keys, passwords, or `.env` files.
- Use `.env.example` as a configuration reference.
- Do not treat generated email candidates as verified addresses.
- Review founder information and email drafts before use.
- Test emails are restricted to the user's own address.
- Do not send unsolicited messages to real founders without appropriate consent and compliance with applicable laws and provider policies.

## Limitations

- The dataset is small and manually assembled.
- Founder information does not currently include source URLs or verification timestamps for every record.
- CV extraction is rule-based and may miss information in unusual document formats.
- Matching scores are heuristic and not statistically calibrated.
- Email patterns and MX records cannot establish mailbox existence.
- SMTP probing may return unreliable or inconclusive results.
- Optional AI polishing can still produce unsuitable wording.
- The current application is a single-user prototype without authentication.
- Outreach tracking is manually updated.

## Future Improvements

Potential improvements include:

1. Add source URLs and last-verified dates to startup and founder records.
2. Expand the Indian startup and founder dataset.
3. Improve CV extraction for more document formats and layouts.
4. Introduce stronger email verification through an appropriate provider.
5. Add shared-connection discovery for warm introductions.
6. Include startup funding and hiring signals.
7. Add reply detection and follow-up reminders.
8. Introduce authentication, PostgreSQL, background jobs, and production deployment infrastructure.
9. Explore embeddings-based matching while preserving explainable matching reasons.

## Assignment Context

**Project:** ReachOut  
**Assignment:** Proofr Full-Stack Tech Internship  
**Developer:** Taniya Dhiman  
**GitHub:** https://github.com/TANIYADHIMAN008/ReachOut

ReachOut demonstrates an end-to-end workflow for founder discovery, profile-based matching, email candidate generation, personalized outreach drafting, and outreach tracking using a lightweight Python-based stack.
