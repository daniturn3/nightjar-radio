#!/usr/bin/env python3
"""Daily snapshot of all-time Android app downloads (stats/dl-daily.json: {"YYYY-MM-DD": total}).
The stats page subtracts snapshots to show downloads per month next to the anonymous "new people" figure."""
import json, os, re, subprocess, datetime, pathlib
REPO = os.environ.get("GITHUB_REPOSITORY", "daniturn3/nightjar-radio")
def live(tag):
    r = subprocess.run(["gh", "api", f"repos/{REPO}/releases/tags/{tag}"], text=True, capture_output=True)
    if r.returncode: return 0, 0
    j = json.loads(r.stdout); m = re.search(r"build (\d+)", j.get("name") or "", re.I)
    n = next((a["download_count"] for a in j.get("assets", []) if a["name"] == "nightjar-radio.apk"), 0)
    return (int(m.group(1)) if m else 0), n
sb, sn = live("radio-app"); bb, bn = live("radio-pubbeta")
h = json.loads(pathlib.Path("stats/downloads.json").read_text()) if pathlib.Path("stats/downloads.json").exists() else []
ch = lambda x: x.get("channel") or "stable"
past = sum(x["downloads"] for x in h if not (ch(x) == "stable" and x["build"] == sb) and not (ch(x) == "beta" and x["build"] == bb))
total = past + sn + bn
p = pathlib.Path("stats/dl-daily.json"); d = json.loads(p.read_text()) if p.exists() else {}
d[datetime.date.today().isoformat()] = total
d = dict(sorted(d.items())[-800:])
p.write_text(json.dumps(d, separators=(",", ":")) + "\n")
print("downloads all-time:", total)
subprocess.run(["git", "config", "user.name", "github-actions"]); subprocess.run(["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"])
subprocess.run(["git", "add", str(p)])
if subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode:
    subprocess.run(["git", "commit", "-qm", "Daily download count"])
    for _ in range(3):
        subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"])
        if subprocess.run(["git", "push", "-q", "origin", "HEAD:main"]).returncode == 0: break
