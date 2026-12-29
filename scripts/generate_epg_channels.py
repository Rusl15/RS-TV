#!/usr/bin/env python3
"""Build a safe custom XMLTV channel list from RS-TV.m3u and iptv-org/epg data."""
from __future__ import annotations
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import quoteattr

ROOT = Path(__file__).resolve().parents[1]
PLAYLIST = ROOT / "RS-TV.m3u"
OUTPUT = ROOT / "epg-channels.xml"
SOURCE = ROOT / "epg-engine" / "sites" / "epg.iptvx.one" / "epg.iptvx.one.channels.xml"
EPG_URL = "https://raw.githubusercontent.com/Rusl15/RS-TV/main/epg.xml"

def norm(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold().replace("ё", "е")
    # Ignore common broadcast-quality suffixes when matching channel names.
    value = re.sub(r"\b(?:hd|fhd|uhd|4k|sd|hevc|hdr)\b", " ", value)
    return " ".join(re.sub(r"[^\w]+", " ", value, flags=re.UNICODE).split())

def xml_escape(value: str) -> str:
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def read_source():
    root = ET.parse(SOURCE).getroot()
    by_site, by_xmltv, by_name = defaultdict(list), defaultdict(list), defaultdict(list)
    for node in root.findall("channel"):
        site_id = node.get("site_id", "").strip()
        xmltv_id = node.get("xmltv_id", "").strip()
        name = (node.text or "").strip()
        if not site_id or node.get("site") != "epg.iptvx.one":
            continue
        item = {"site_id": site_id, "xmltv_id": xmltv_id, "name": name, "lang": node.get("lang", "ru") or "ru"}
        by_site[site_id.casefold()].append(item)
        if xmltv_id:
            by_xmltv[xmltv_id.casefold()].append(item)
        if name:
            by_name[norm(name)].append(item)
    return by_site, by_xmltv, by_name

def main():
    if not PLAYLIST.exists() or not SOURCE.exists():
        raise SystemExit("Required playlist or iptv-org channel database is missing.")
    by_site, by_xmltv, by_name = read_source()
    lines = PLAYLIST.read_text(encoding="utf-8-sig").splitlines()
    entries, ambiguous = [], 0
    for index, line in enumerate(lines):
        if not line.startswith("#EXTINF:"):
            continue
        title = line.rsplit(",", 1)[-1].strip()
        id_match = re.search(r'\btvg-id="([^"]*)"', line)
        old_id = id_match.group(1).strip() if id_match else ""
        match = None
        if old_id:
            hits = by_site.get(old_id.casefold(), [])
            if len(hits) == 1:
                match = hits[0]
            elif len(hits) > 1:
                ambiguous += 1
                continue
            if match is None:
                hits = by_xmltv.get(old_id.casefold(), [])
                if len(hits) == 1:
                    match = hits[0]
                elif len(hits) > 1:
                    ambiguous += 1
                    continue
        if match is None:
            hits = by_name.get(norm(title), [])
            if len(hits) == 1:
                match = hits[0]
            elif len(hits) > 1:
                ambiguous += 1
        if match:
            entries.append({"line_index": index, "old_id": old_id, "source": match})

    grouped = defaultdict(list)
    for entry in entries:
        grouped[entry["source"]["site_id"]].append(entry)

    used_ids, mapping = set(), {}
    for site_id, group in sorted(grouped.items()):
        source_item = group[0]["source"]
        candidate = source_item["xmltv_id"]
        if not candidate:
            existing = sorted({entry["old_id"] for entry in group if entry["old_id"]})
            candidate = existing[0] if existing else "RS-TV-" + re.sub(r"[^A-Za-z0-9._-]+", "-", site_id) + "@epg"
        if candidate.casefold() in used_ids:
            candidate = "RS-TV-" + re.sub(r"[^A-Za-z0-9._-]+", "-", site_id) + "@epg"
        if candidate.casefold() in used_ids:
            raise SystemExit(f"XMLTV ID collision for source channel {site_id}: {candidate}")
        used_ids.add(candidate.casefold())
        mapping[site_id] = candidate

    for entry in entries:
        index = entry["line_index"]
        xmltv_id = mapping[entry["source"]["site_id"]]
        line = lines[index]
        if re.search(r'\btvg-id="[^"]*"', line):
            line = re.sub(r'\btvg-id="[^"]*"', lambda _: f'tvg-id={quoteattr(xmltv_id)}', line, count=1)
        else:
            line = re.sub(r"^(#EXTINF:[^ ]+)", lambda m: m.group(1) + f' tvg-id={quoteattr(xmltv_id)}', line, count=1)
        lines[index] = line

    if lines and lines[0].startswith("#EXTM3U") and "url-tvg=" not in lines[0]:
        lines[0] += f' url-tvg="{EPG_URL}"'
    PLAYLIST.write_text("\n".join(lines) + "\n", encoding="utf-8")

    out = ['<?xml version="1.0" encoding="UTF-8"?>', "<channels>"]
    for site_id, xmltv_id in sorted(mapping.items()):
        item = grouped[site_id][0]["source"]
        out.append("  <channel" + f' site="epg.iptvx.one" site_id={quoteattr(site_id)}' +
                   f' lang={quoteattr(item["lang"])} xmltv_id={quoteattr(xmltv_id)}>' +
                   f"{xml_escape(item['name'])}</channel>")
    out.append("</channels>")
    OUTPUT.write_text("\n".join(out) + "\n", encoding="utf-8")

    print(f"Playlist channels matched: {len(entries)}")
    print(f"Unique EPG source channels: {len(mapping)}")
    print(f"Ambiguous matches skipped: {ambiguous}")
    print(f"Playlist tvg-id values written: {len(entries)}")
    print(f"Custom channel file: {OUTPUT.name}")
    if len(mapping) < 20:
        raise SystemExit("Too few safe EPG mappings; refusing to continue.")

if __name__ == "__main__":
    main()
