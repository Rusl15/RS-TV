# RS-TV EPG

The EPG is generated automatically from the public epg.iptvx.one source using the iptv-org/epg grabber.

## Output

- epg.xml: XMLTV guide for matched RS-TV channels.
- epg-channels.xml: generated channel mapping used by the grabber.
- RS-TV.m3u: the generator adds/normalizes tvg-id for safely matched channels and sets url-tvg to the published guide.

## Automation

GitHub Actions runs daily at 02:15 UTC and can also be started manually from the Actions tab (Update RS-TV EPG → Run workflow).

The workflow:
1. Matches playlist channels by existing tvg-id (source site_id or xmltv_id) and then by unique exact channel name.
2. Skips ambiguous or unmatched names rather than guessing.
3. Downloads two days of programme data.
4. Validates the XMLTV output before committing it.
5. Keeps the previous guide if the download or validation fails.

Only channels with an exact, unambiguous source match are included. A channel being matched does not guarantee that the provider currently has programme data for it.
