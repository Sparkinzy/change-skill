import hashlib


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
