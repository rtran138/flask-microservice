import hashlib
import string

BASE62_ALPHABET = string.digits + string.ascii_letters  # 0-9, a-z, A-Z (62 chars)

def base62_encode(num: int) -> str:
    """Convert a non-negative integer to a base62 string."""
    if num == 0:
        return BASE62_ALPHABET[0]

    chars = []
    while num > 0:
        num, remainder = divmod(num, 62)
        chars.append(BASE62_ALPHABET[remainder])
    return "".join(reversed(chars))


def hash_url(url: str, length: int = 7) -> str:
    """Hash a URL with SHA-256 and return a short base62 code."""
    digest = hashlib.sha256(url.encode("utf-8")).digest()  # 32 raw bytes
    num = int.from_bytes(digest, "big")                    # bytes -> one big integer
    return base62_encode(num)[:length]                     # encode, then truncate


if __name__ == "__main__":
    urls = [
        "https://www.example.com/some/very/long/path?with=params",
        "https://www.example.com/some/very/long/path?with=params",  # same URL
        "https://www.example.com/some/very/long/path?with=param",   # 1 char different
    ]
    for u in urls:
        print(hash_url(u), u)