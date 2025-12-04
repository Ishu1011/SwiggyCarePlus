# canonical/canonical_utils.py
import hashlib, re, unicodedata

def clean_name(name: str) -> str:
    name = name.encode("ascii","ignore").decode()
    name = unicodedata.normalize("NFKD", name)
    name = re.sub(r"[^a-z0-9\s]", " ", name.lower())
    return re.sub(r"\s+", " ", name).strip()

def canonical_slug(n: str) -> str:
    import re
    n = re.sub(r"[^a-z0-9\s]", " ", n.lower())
    return re.sub(r"\s+", "_", n).strip("_")

def sha1_hash(t: str) -> str:
    return hashlib.sha1(t.encode()).hexdigest()
