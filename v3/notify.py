"""Send a daily report to ntfy (https://ntfy.sh).

usage: python v3/notify.py daily/<date>/report.txt
report.txt: first line = title (shows as the phone banner), remaining lines = message body.
Env: NTFY_TOPIC (required), NTFY_SERVER (default https://ntfy.sh), NTFY_TOKEN (optional).
Run by .github/workflows/ntfy.yml when a daily run commits report.txt (the cloud workspace can't reach ntfy.sh).
"""
import json, os, sys, urllib.request

DASHBOARD = "https://claude.ai/artifact/MDwaJ4GBcUoJgQWNLZvRRu"

def main(path):
    lines = open(path, encoding="utf-8").read().strip().splitlines()
    title, body = lines[0].strip(), "\n".join(lines[1:]).strip() or lines[0].strip()
    payload = dict(topic=os.environ["NTFY_TOPIC"], title=title[:250], message=body[:4000],
                   tags=["basketball"], click=DASHBOARD)
    server = (os.environ.get("NTFY_SERVER") or "https://ntfy.sh").rstrip("/")
    req = urllib.request.Request(server, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    if os.environ.get("NTFY_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['NTFY_TOKEN']}")
    with urllib.request.urlopen(req, timeout=30) as r:
        print("ntfy", r.status, title)

if __name__ == "__main__":
    main(sys.argv[1])
