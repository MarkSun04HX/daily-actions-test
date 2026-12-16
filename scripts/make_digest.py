import datetime
import os
import urllib.request
import xml.etree.ElementTree as ET
import zoneinfo

FEEDS = [
    ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("Hacker News", "https://hnrss.org/frontpage"),
]

tz = zoneinfo.ZoneInfo("Asia/Hong_Kong")
now_hkt = datetime.datetime.now(tz)
date_str = now_hkt.strftime("%Y-%m-%d")
time_str = now_hkt.strftime("%Y-%m-%d %H:%M %Z")

lines = [f"# Daily Digest — {time_str}\n"]

for source, url in FEEDS:
    lines.append(f"## {source}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "GitHubActionsDigest/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
        for item in root.findall(".//item")[:5]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            lines.append(f"- [{title}]({link})")
    except Exception as e:
        lines.append(f"- Error fetching feed: `{e}`")
    lines.append("")

report = "\n".join(lines)

os.makedirs("digests", exist_ok=True)
with open("digests/latest.md", "w", encoding="utf-8") as f:
    f.write(report)
with open(f"digests/{date_str}.md", "w", encoding="utf-8") as f:
    f.write(report)

summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
if summary_path:
    with open(summary_path, "a", encoding="utf-8") as s:
        s.write(report + "\n")
