"""Rule-based CV/profile fact extraction. No models, no API keys."""
import io, re

SKILLS = ["python","java","javascript","typescript","react","node","go","golang","ruby","rust","c++","sql","django","flask","fastapi",
          "android","kotlin","swift","flutter","mobile","backend","frontend","api","graphql","docker","kubernetes","aws","gcp","cloud",
          "ml","machine learning","nlp","llm","deep learning","data","analytics","embedded","iot","hardware","design","haskell","video","speech"]
ALIAS = {"golang":"go","machine learning":"ml","reactjs":"react","node.js":"node","nodejs":"node","react.js":"react"}
INTERESTS = {
    "fintech": ["fintech","payments","banking","trading","upi","investing","finance"],
    "ai": ["ai","artificial intelligence","llm","genai","nlp","deep learning","machine learning"],
    "edtech": ["edtech","education","teaching","ed-tech"],
    "commerce": ["ecommerce","e-commerce","marketplace","retail","quick commerce"],
    "devtools": ["devtools","developer tools","open source","open-source","sdk"],
    "saas": ["saas","b2b"],
    "health": ["health","fitness","wellness","healthtech"],
    "ev": ["ev","electric vehicle","climate","energy","sustainability"],
    "hrtech": ["hiring","recruiting","hr tech","careers","hrtech"],
    "d2c": ["d2c","consumer brand","beauty","fashion"],
    "mobility": ["mobility","logistics","delivery","supply chain"],
    "media": ["media","audio","podcast","content","gaming"],
    "data": ["data engineering","data science","analytics"],
}
CITIES = {"bengaluru":"Bengaluru","bangalore":"Bengaluru","mumbai":"Mumbai","delhi":"Delhi NCR","gurugram":"Delhi NCR","gurgaon":"Delhi NCR",
          "noida":"Delhi NCR","hyderabad":"Hyderabad","chennai":"Chennai","pune":"Pune"}
INSTITUTE = re.compile(r"\b(IIT[ -][A-Z][a-z]+|NIT[ -][A-Z][a-z]+|IIIT[ -][A-Z][a-z]+|BITS Pilani|BITS Goa|BITS Hyderabad|IISc|ISB|Stanford|MIT|"
                       r"VIT|SRM|Manipal|Anna University|Delhi University|DTU|NSIT|NSUT|PES University|Christ University)\b")
DEGREE = re.compile(r"\b(B\.?\s?Tech|B\.?E\.?|B\.?Sc|BCA|M\.?\s?Tech|M\.?Sc|MCA|MBA|BBA|B\.?Com|Ph\.?D)\b", re.I)
COMPANY = re.compile(r"(?:intern(?:ed)?(?:ship)?|engineer|developer|analyst|associate|worked)\s+(?:at|@|with)\s+([A-Z][\w&.\-]*(?:\s[A-Z][\w&.\-]*){0,2})")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

def read_text(filename: str, data: bytes) -> str:
    n = (filename or "").lower()
    if n.endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages)
    if n.endswith(".docx"):
        import docx
        return "\n".join(p.text for p in docx.Document(io.BytesIO(data)).paragraphs)
    return data.decode("utf-8", errors="ignore")

def _has(text: str, term: str) -> bool:
    return re.search(r"(?<![\w+])" + re.escape(term) + r"(?![\w])", text) is not None

def extract(text: str) -> dict:
    low = text.lower()
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    m = EMAIL.search(text)
    email = m.group(0) if m else ""
    name = ""
    for l in lines[:5]:
        if "@" not in l and 1 < len(l.split()) <= 4 and re.fullmatch(r"[A-Za-z .'-]+", l):
            name = l.title() if l.isupper() else l
            break
    skills = []
    for s in SKILLS:
        if _has(low, s):
            s = ALIAS.get(s, s)
            if s not in skills:
                skills.append(s)
    interests = [k for k, kws in INTERESTS.items() if any(_has(low, w) for w in kws)]
    edu = list(dict.fromkeys(m.group(1).replace("-", " ") for m in INSTITUTE.finditer(text)))
    degrees = list(dict.fromkeys(re.sub(r"[\s.]", "", m.group(1)).upper() for m in DEGREE.finditer(text)))
    companies = list(dict.fromkeys(m.group(1).strip() for m in COMPANY.finditer(text)))
    cities = list(dict.fromkeys(v for k, v in CITIES.items() if _has(low, k)))
    return {"name": name, "email": email, "education": edu, "degrees": degrees, "companies": companies,
            "skills": skills, "interests": interests, "cities": cities, "goal": "Software engineering internship"}
