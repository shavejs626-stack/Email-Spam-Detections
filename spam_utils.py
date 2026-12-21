import re, html, email

def parse_email(raw: bytes):
    """Raw email se (subject, body) nikalta hai."""
    msg = email.message_from_bytes(raw)
    subject = str(msg.get("Subject", "") or "")
    parts = []
    for part in msg.walk():
        if part.get_content_maintype() != "text":
            continue
        data = part.get_payload(decode=True) or b""
        try:
            parts.append(data.decode(part.get_content_charset() or "latin-1", errors="ignore"))
        except LookupError:          # unknown charset
            parts.append(data.decode("latin-1", errors="ignore"))
    return subject, " ".join(parts)

def clean_text(text: str) -> str:
    text = html.unescape(str(text).lower())
    text = re.sub(r"<(script|style).*?</\1>|<[^>]+>", " ", text, flags=re.S)
    text = re.sub(r"(https?://|www\.)\S+", " urltoken ", text)
    text = re.sub(r"\S+@\S+", " emailtoken ", text)
    text = re.sub(r"[$£€₹]", " moneytoken ", text)
    text = re.sub(r"\d+", " numbertoken ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def combine(subject, body):
    return f"{subject or ''} {body or ''}"
