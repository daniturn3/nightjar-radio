"""Watch the UK's banned-groups lists and open a GitHub issue when they change.

- Terrorism Act 2000 proscribed groups (Home Office list)
- National Security (State Threats) Act 2026 designated bodies (no single list page yet, so we watch the Act's
  collection + guidance pages and Home Office news that mentions designations)

These lists give group names only (no websites), so a change can't be applied automatically: the issue asks
Daniel/Claude to check the radio directory for stations run by any newly listed group.
State is kept in sanctions/watch.json.
"""
import json, os, pathlib, subprocess, urllib.request, urllib.parse

REPO = os.environ.get("GITHUB_REPOSITORY", "daniturn3/nightjar-radio")
API = "https://www.gov.uk/api/content"
PAGES = [
    "/government/publications/proscribed-terror-groups-or-organisations--2",
    "/government/collections/national-security-state-threats-act-2026",
    "/government/publications/understanding-the-national-security-state-threats-act-2026",
    "/government/publications/national-security-state-threats-act-2026-factsheet",
]
SEARCHES = ["designated proscribed"]  # results are newest-first, so this is really "the latest 100 Home Office items"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "nightjar-radio-banned-watch"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def page_state(path):
    j = get(API + path)
    hist = (j.get("details") or {}).get("change_history") or []
    return {"title": j.get("title"), "updated": j.get("public_updated_at"), "note": hist[0].get("note") if hist else ""}


def news():
    out = {}
    for q in SEARCHES:
        u = "https://www.gov.uk/api/search.json?" + urllib.parse.urlencode({
            "q": q, "count": 100, "order": "-public_timestamp", "filter_organisations": "home-office",
            "fields": "title,link,public_timestamp"})
        for r in get(u).get("results", []):
            t = (r.get("title") or "")
            if any(w in t.lower() for w in ("proscri", "designat", "state threat", "banned", "outlaw")):
                out[r["link"]] = {"title": t, "date": r.get("public_timestamp")}
    return out


p = pathlib.Path("sanctions/watch.json")
old = json.loads(p.read_text()) if p.exists() else {}
pages, errors = {}, []
for path in PAGES:
    try:
        pages[path] = page_state(path)
    except Exception as e:  # a moved page shouldn't stop the rest
        errors.append(f"{path}: {e}")
        if path in (old.get("pages") or {}): pages[path] = old["pages"][path]
try:
    items = news()
except Exception as e:
    errors.append(f"search: {e}"); items = old.get("news") or {}

changes = []
if old:
    for path, s in pages.items():
        o = (old.get("pages") or {}).get(path)
        if o and o.get("updated") != s.get("updated"):
            changes.append(f"- [{s['title']}](https://www.gov.uk{path}) updated {s['updated']}: {s.get('note') or '(no note)'}")
        elif not o:
            changes.append(f"- Now watching [{s['title']}](https://www.gov.uk{path})")
    for link, n in items.items():
        if link not in (old.get("news") or {}):
            changes.append(f"- News: [{n['title']}](https://www.gov.uk{link}) ({n['date']})")

if changes:
    body = ("The UK's lists of banned groups (terrorist groups or state-threat bodies) may have changed:\n\n" + "\n".join(changes) +
            "\n\nThese lists only give group names, so nothing was blocked automatically. Ask Claude to check whether any newly "
            "listed group runs radio stations in the directory, and add them to removed/removed.json.")
    if subprocess.run(["gh", "api", f"repos/{REPO}/issues", "-f", "title=Banned groups list changed: check for stations",
                       "-f", f"body={body}"]).returncode != 0:
        # Alert not sent: don't save the new state, so next week spots the change again.
        raise SystemExit("FAILED: could not open the GitHub issue (watch state not saved)")

data = {"pages": pages, "news": items}
if data != {"pages": old.get("pages"), "news": old.get("news")}:
    p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    print("watch state updated")
else:
    print("no change")
if errors: print("errors:", *errors, sep="\n  ")

if subprocess.run(["git", "status", "--porcelain", "--", str(p)], capture_output=True, text=True).stdout.strip():
    for c in (["git", "config", "user.name", "github-actions"], ["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"],
              ["git", "add", str(p)], ["git", "commit", "-qm", "Banned groups watch update"]): subprocess.run(c)
    for _ in range(3):
        subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"])
        if subprocess.run(["git", "push", "-q", "origin", "HEAD:main"]).returncode == 0: break
    else:
        raise SystemExit("FAILED: could not save sanctions/watch.json")
