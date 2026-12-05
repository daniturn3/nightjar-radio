#!/usr/bin/env python3
"""Weekly: read the official UK Sanctions List and keep sanctions/hosts.json up to date.
- hosts: website addresses of every entity under "Internet Services Sanctions" (the app hides stations whose stream/homepage is on them).
- media: names of NEW designated entities that look like broadcasters/media (any sanctions) -> a GitHub issue so Daniel/Claude can check
  whether any of their radio stations need adding by hand."""
import csv, io, json, os, re, subprocess, urllib.request, datetime, pathlib
URL = "https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.csv"
REPO = os.environ.get("GITHUB_REPOSITORY", "daniturn3/nightjar-radio")
raw = urllib.request.urlopen(URL, timeout=120).read().decode("utf-8-sig", "replace").splitlines()
hi = next(i for i, l in enumerate(raw[:10]) if "Unique ID" in l)
rows = list(csv.DictReader(io.StringIO("\n".join(raw[hi:]))))
if len(rows) < 1000: raise SystemExit("list looks wrong, not updating")
SKIP = re.compile(r"(^|\.)(t\.me|telegram\.(org|me)|youtube\.com|youtu\.be|vk\.com|facebook\.com|x\.com|twitter\.com|instagram\.com|google\.com|ok\.ru|tiktok\.com|linkedin\.com|github\.com)$", re.I)
def hosts(w):
    out = set()
    for tok in re.split(r"[\s;,]+", w or ""):
        tok = tok.strip().strip("/")
        if not tok or "@" in tok: continue
        m = re.match(r"^(?:https?://)?([^/:?#]+)", tok, re.I)
        if m and "." in m.group(1):
            h = m.group(1).lower().lstrip(".")
            h = h[4:] if h.startswith("www.") else h
            if not SKIP.search(h): out.add(h)
    return out
H, names = set(), {}
MEDIA = re.compile(r"radio|televi|\btv\b|broadcast|media|news|press|телерадио|радио|телевид|вещан|медиа|новост", re.I)
for r in rows:
    if r.get("Designation Type") != "Entity": continue
    uid = r.get("Unique ID", "")
    if "Internet Services" in (r.get("Sanctions Imposed") or ""): H |= hosts(r.get("Website"))
    n = (r.get("Name 6") or "").strip()
    if n and MEDIA.search(n + " " + (r.get("Name non-latin script") or "")): names.setdefault(uid, n)
p = pathlib.Path("sanctions/hosts.json"); old = json.loads(p.read_text()) if p.exists() else {}
new_media = {u: n for u, n in names.items() if u not in (old.get("media") or {})}
data = {"updated": datetime.date.today().isoformat(), "source": URL, "hosts": sorted(H), "media": names}
failed = []
if old and new_media:
    body = ("New entities on the UK Sanctions List that look like broadcasters or media:\n\n" +
            "\n".join(f"- {n} ({u})" for u, n in sorted(new_media.items())) +
            "\n\nTheir websites (if any) are already hidden automatically. Ask Claude to check whether any of their radio stations need blocking too.")
    if subprocess.run(["gh", "api", f"repos/{REPO}/issues", "-f", "title=Sanctions list: new media entities to check", "-f", f"body={body}"]).returncode != 0:
        # Alert not sent: keep the hosts update (it protects people) but don't mark these names as seen, so next week alerts again.
        failed.append("could not open the GitHub issue")
        data["media"] = {u: n for u, n in names.items() if u not in new_media}
changed = sorted(H) != old.get("hosts") or data["media"] != old.get("media")
if changed:
    p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(data, ensure_ascii=False, indent=0) + "\n")
    print("updated:", len(H), "hosts,", len(data["media"]), "media-like entities")
else:
    print("no change")
if changed:
    for c in (["git", "config", "user.name", "github-actions"], ["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"],
              ["git", "add", str(p)], ["git", "commit", "-qm", "Sanctions list update"]): subprocess.run(c)
    for _ in range(3):
        subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"])
        if subprocess.run(["git", "push", "-q", "origin", "HEAD:main"]).returncode == 0: break
    else:
        failed.append("could not save sanctions/hosts.json")
if failed: raise SystemExit("FAILED: " + "; ".join(failed))
