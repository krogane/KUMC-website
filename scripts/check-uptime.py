"""Check the public Pages deployment, independently of build status."""
import time
from http.client import HTTPException
from urllib.request import urlopen

HOME = "https://www.kumc-club.net/"
TITLE = "京大マインクラフト同好会KUMC"
CHECKS = [
    (HOME, HOME, TITLE),
    (HOME + "faq/", HOME + "faq/", "よくある質問 | " + TITLE),
    ("https://kumc-club.net/", HOME, TITLE),
]


def check(url, target, title):
    with urlopen(url, timeout=12) as response:
        print(f"{url} -> {response.url} HTTP {response.status}", flush=True)
        if response.status != 200 or response.url.rstrip("/") != target.rstrip("/"):
            raise ValueError("unexpected status or destination")
        if f"<title>{title}</title>".encode() not in response.read(256 * 1024):
            raise ValueError("unexpected page title")


if __name__ == "__main__":
    pending = CHECKS.copy()
    for attempt in range(3):
        if attempt:
            time.sleep(10)
        for item in pending.copy():
            try:
                check(*item)
            except (OSError, HTTPException, ValueError) as error:
                print(f"{item[0]} attempt {attempt + 1}: {error}", flush=True)
            else:
                pending.remove(item)
        if not pending:
            break
    for url, _, _ in pending:
        print(f"::error::Public site check failed for {url}")
    raise SystemExit(bool(pending))
