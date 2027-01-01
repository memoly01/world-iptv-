#!/usr/bin/env python3
"""Build WORLD IPTV M3U playlists from IPTV-Org's public metadata."""
from __future__ import annotations
import json, urllib.request, urllib.error, re
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public"
API = "https://iptv-org.github.io/api"
COUNTRIES = json.loads((ROOT / "config/countries.json").read_text(encoding="utf-8"))
OVERRIDES = json.loads((ROOT / "config/channel_overrides.json").read_text(encoding="utf-8"))

CATEGORY_MAP = {
    "movies": "cinema", "movie": "cinema", "animation": "kids",
    "documentary": "documentary", "education": "education",
    "kids": "kids", "children": "kids", "news": "news",
    "sports": "sports", "music": "music", "entertainment": "entertainment",
    "general": "general"
}
ALLOWED_TYPES = {"local", "state", "national", "internet", "unclassified"}
ALLOWED_CATEGORIES = {"cinema", "documentary", "kids", "news", "sports", "music",
                      "education", "entertainment", "general"}

def fetch_json(name):
    req = urllib.request.Request(f"{API}/{name}.json",
        headers={"User-Agent": "WORLD-IPTV-starter/0.1"})
    with urllib.request.urlopen(req, timeout=45) as response:
        return json.loads(response.read().decode("utf-8"))

def safe(value):
    return re.sub(r"[\r\n,]", " ", str(value or "")).strip()

def categories_for(channel):
    raw = channel.get("categories") or []
    found = []
    for item in raw:
        mapped = CATEGORY_MAP.get(str(item).lower())
        if mapped and mapped not in found:
            found.append(mapped)
    return found or ["general"]

def make_entry(channel, stream, country):
    override = OVERRIDES.get(channel["id"], {})
    btype = override.get("broadcast_type", "unclassified")
    if btype not in ALLOWED_TYPES:
        btype = "unclassified"
    cats = override.get("content_categories") or categories_for(channel)
    cats = [c for c in cats if c in ALLOWED_CATEGORIES] or ["general"]
    name = safe(channel.get("name") or channel["id"])
    return {
        "id": channel["id"], "name": name, "country": country,
        "broadcast_type": btype, "categories": cats,
        "url": stream["url"],
        "logo": channel.get("logo") or "",
        "language": ",".join(channel.get("languages") or []),
    }

def m3u(entries, title):
    lines = ["#EXTM3U"]
    for e in entries:
        group = f'{e["country"]["name"]} | {e["broadcast_type"].title()}'
        # Category-specific exports use a category-specific group title.
        if e.get("_category"):
            group += f' | {e["_category"].title()}'
        attrs = [f'tvg-id="{safe(e["id"])}"',
                 f'tvg-name="{safe(e["name"])}"',
                 f'group-title="{safe(group)}"']
        if e["logo"]:
            attrs.append(f'tvg-logo="{safe(e["logo"])}"')
        lines.append("#EXTINF:-1 " + " ".join(attrs) + "," + safe(e["name"]))
        lines.append(e["url"])
    return "\n".join(lines) + "\n"

def main():
    OUT.mkdir(exist_ok=True)
    channels = fetch_json("channels")
    streams = fetch_json("streams")
    by_id = defaultdict(list)
    for s in streams:
        if s.get("channel") and s.get("url", "").startswith(("http://", "https://")):
            by_id[s["channel"]].append(s)

    country_map = {c["code"]: c for c in COUNTRIES}
    entries = []
    for ch in channels:
        code = ch.get("country")
        if code not in country_map or not ch.get("id"):
            continue
        for s in by_id.get(ch["id"], []):
            entries.append(make_entry(ch, s, country_map[code]))

    # Remove duplicate stream URLs per channel while preserving order.
    unique, seen = [], set()
    for e in entries:
        key = (e["id"], e["url"])
        if key not in seen:
            unique.append(e); seen.add(key)
    entries = unique

    (OUT / "playlists").mkdir(exist_ok=True)
    (OUT / "playlists/all.m3u").write_text(m3u(entries, "WORLD IPTV"), encoding="utf-8")

    for code, country in country_map.items():
        subset = [e for e in entries if e["country"]["code"] == code]
        (OUT / f"playlists/{code}.m3u").write_text(m3u(subset, country["name"]), encoding="utf-8")
        for category in sorted({cat for e in subset for cat in e["categories"]}):
            cat_entries = []
            for e in subset:
                if category in e["categories"]:
                    item = dict(e); item["_category"] = category
                    cat_entries.append(item)
            dest = OUT / f"playlists/categories/{code}-{category}.m3u"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(m3u(cat_entries, f"{country['name']} {category}"), encoding="utf-8")

    summary = {
        "project": "WORLD IPTV",
        "source": "IPTV-Org public API",
        "countries": len(country_map),
        "channels_with_stream_entries": len({e["id"] for e in entries}),
        "stream_entries": len(entries),
        "note": "Metadata build only; stream playback and redistribution rights are not guaranteed."
    }
    (OUT / "status.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
