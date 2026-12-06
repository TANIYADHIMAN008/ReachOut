
"""
ReachOut personalized email generator.

Emails are generated using facts from the user's profile
and the founder/startup dataset.

Optional: polish with a local Ollama model.
If Ollama is unavailable or produces suspicious output,
the original template is used.
"""

import json
import os
import re
import urllib.request


def clean(value):
    """Convert values into safe, clean strings."""
    if value is None:
        return ""

    if isinstance(value, list):
        return ", ".join(str(x).strip() for x in value if x)

    return str(value).strip()


def get_first_name(founder):
    """Extract the founder's first name."""
    name = clean(founder)
    return name.split()[0] if name else "there"


def _hook(profile, p, reasons):
    """
    Create a personalized opening using verified dataset information.
    Never claim the user and founder attended the same institution.
    """

    startup = p.get("startup", {})
    startup_name = clean(startup.get("name")) or "your company"

    # Shared background: mention the connection without exaggerating it.
    for reason in reasons or []:
        reason = clean(reason)

        if reason.startswith("Shared background"):
            return (
                f"I noticed a shared background connection, "
                f"which made me interested in your journey at {startup_name}."
            )

    # IIT connection: do not imply the same IIT.
    for reason in reasons or []:
        reason = clean(reason)

        if reason.startswith("Founder is also from"):
            education = profile.get("education", [])
            user_education = clean(education[0]) if education else ""

            if user_education:
                return (
                    f"As someone studying at {user_education}, "
                    f"your journey caught my attention."
                )

            return (
                f"Your educational background caught my attention, "
                f"and I wanted to learn more about your work."
            )

    # Match based on interests.
    for reason in reasons or []:
        reason = clean(reason)

        if reason.startswith("Matches your interest in"):
            interest = reason.split("in ", 1)[-1].strip()

            if interest:
                return (
                    f"I'm particularly interested in {interest}, "
                    f"so {startup_name} caught my attention."
                )

    # Default opening.
    what = clean(startup.get("what"))

    if what:
        return (
            f"I came across {startup_name} and found your work "
            f"in {what[0].lower() + what[1:]} interesting."
        )

    return (
        f"I came across {startup_name} and wanted to learn "
        f"more about your work."
    )


def template(profile, p, reasons):
    """Generate a professional email using profile and dataset facts."""

    startup = p.get("startup", {})

    founder = clean(p.get("founder"))
    startup_name = clean(startup.get("name")) or "your company"

    first = get_first_name(founder)

    # Only use skills actually provided in the profile.
    skills = profile.get("skills") or []
    skills = [clean(x) for x in skills if clean(x)]
    skills = skills[:3]

    # Only include previous companies if explicitly provided.
    companies = profile.get("companies") or []
    companies = [clean(x) for x in companies if clean(x)]

    # Education comes directly from the user's profile.
    education = profile.get("education") or []
    education = [clean(x) for x in education if clean(x)]

    # User's name.
    user_name = clean(profile.get("name")) or "Your name"

    # Personalized opening.
    opening = _hook(profile, p, reasons)

    # Build experience section.
    details = []

    if skills:
        details.append(
            f"My technical skills include {', '.join(skills)}."
        )

    if companies:
        details.append(
            f"My previous professional experience includes "
            f"{', '.join(companies)}."
        )

    if education:
        details.append(
            f"I'm studying at {', '.join(education)}."
        )

    experience = " ".join(details)

    # Build email body.
    paragraphs = [
        f"Hi {first},",
        opening,
    ]

    if experience:
        paragraphs.append(experience)

    paragraphs.append(
        f"I would love to explore whether there might be "
        f"an opportunity to contribute to {startup_name} "
        f"as an intern."
    )

    paragraphs.append(
        "Would you be open to a brief conversation, "
        "or could you point me to the right person to contact?"
    )

    paragraphs.append(
        f"Thanks,\n{user_name}"
    )

    body = "\n\n".join(paragraphs)

    # Subject line.
    goal = clean(profile.get("goal")) or "Internship"

    subject = f"{goal} interest at {startup_name}"

    body = re.sub(r"\n{3,}", "\n\n", body)

    return subject, body


def ollama_polish(profile, p, subject, body):
    """
    Optionally improve the email using a local Ollama model.

    Reject output that appears to introduce unsupported claims.
    Fall back to the original template if validation fails.
    """

    model = os.getenv("OLLAMA_MODEL")

    if not model:
        return body, False

    companies = profile.get("companies") or []
    education = profile.get("education") or []

    prompt = f"""
Rewrite this cold outreach email to sound natural,
professional, concise and warm.

STRICT RULES:
1. Keep the same founder and company.
2. Do not invent employment, internships or achievements.
3. Do not claim the sender attended the founder's institution.
4. Do not invent projects, numbers, experience or qualifications.
5. Do not introduce facts absent from the original email.
6. Keep all factual claims unchanged.
7. Keep the greeting and sign-off.
8. Keep the email below 120 words.
9. Return only the rewritten email body.

Previous companies explicitly listed: {companies}
Education explicitly listed: {education}

Original email:

{body}
"""

    try:
        url = os.getenv(
            "OLLAMA_URL",
            "http://localhost:11434"
        ).rstrip("/") + "/api/generate"

        request = urllib.request.Request(
            url,
            data=json.dumps({
                "model": model,
                "prompt": prompt,
                "stream": False
            }).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            }
        )

        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.loads(response.read())

        output = clean(result.get("response"))

        # Basic output validation.
        if not output:
            return body, False

        if len(output.split()) > 140:
            return body, False

        founder_name = get_first_name(p.get("founder"))

        startup_name = clean(
            p.get("startup", {}).get("name")
        )

        if founder_name.lower() not in output.lower():
            return body, False

        if "worked at" in output.lower() and not companies:
            return body, False

        if "previously worked" in output.lower() and not companies:
            return body, False

        if "interned at" in output.lower() and not companies:
            return body, False

        # Accept only output that retains the important recipient context.
        if startup_name and startup_name.lower() not in output.lower():
            return body, False

        return output, True

    except Exception:
        return body, False


def draft(profile, p, reasons):
    """
    Main function called by the ReachOut backend.
    Returns subject, body and polishing status.
    """

    subject, body = template(profile, p, reasons)

    body, polished = ollama_polish(
        profile,
        p,
        subject,
        body
    )

    return {
        "subject": subject,
        "body": body,
        "polished": polished
    }
