"""List a channel's videos without an API key.

Combines three public sources, newest first:
  - the RSS feed (latest 15 uploads, with publish dates)
  - the channel's Videos tab (long-form)
  - the channel's Shorts tab
Used by build_home.py --refresh-videos. Build-time only; the site never calls YouTube from the browser.
"""
import html, json, re, urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US"})
    return urllib.request.urlopen(req, timeout=25).read().decode("utf-8")


def _tab(channel_id, tab):
    try:
        h = _get(f"https://www.youtube.com/channel/{channel_id}/{tab}")
        m = re.search(r"var ytInitialData = (\{.*?\});</script>", h, re.S)
        data = json.loads(m.group(1))
    except Exception as e:
        print(f"  ({tab} tab unavailable: {e.__class__.__name__})")
        return []
    out = []

    def walk(o):
        if isinstance(o, dict):
            if "videoId" in o and isinstance(o.get("title"), dict):
                t = o["title"]
                out.append((o["videoId"], t.get("simpleText") or "".join(r.get("text", "") for r in t.get("runs", []))))
            if "lockupViewModel" in o:
                try:
                    l = o["lockupViewModel"]
                    out.append((l["contentId"], l["metadata"]["lockupMetadataViewModel"]["title"]["content"]))
                except (KeyError, TypeError):
                    pass
            if "shortsLockupViewModel" in o:
                try:
                    s = o["shortsLockupViewModel"]
                    vid = s["onTap"]["innertubeCommand"]["reelWatchEndpoint"]["videoId"]
                    out.append((vid, s["overlayMetadata"]["primaryText"]["content"]))
                except (KeyError, TypeError):
                    pass
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(data)
    return out


def list_videos(channel_id):
    vids, seen = [], {}
    rss = _get("https://www.youtube.com/feeds/videos.xml?channel_id=" + channel_id)
    for e in re.findall(r"<entry>(.*?)</entry>", rss, re.S):
        vid = re.search(r"<yt:videoId>(.*?)<", e).group(1)
        title = html.unescape(re.search(r"<title>(.*?)<", e).group(1))
        seen[vid] = {"id": vid, "title": title, "published": re.search(r"<published>(.*?)<", e).group(1)[:10], "short": None}
    for tab, short in (("videos", False), ("shorts", True)):
        for vid, title in _tab(channel_id, tab):
            v = seen.setdefault(vid, {"id": vid, "title": title, "published": None, "short": short})
            v["title"] = title  # the channel page has the current title
            v["short"] = short
    order = list(seen.values())
    # Newest first: RSS dates where known; otherwise keep channel-page order after dated items
    dated = sorted([v for v in order if v["published"]], key=lambda v: v["published"], reverse=True)
    undated = [v for v in order if not v["published"]]
    for v in dated + undated:
        v["title"] = v["title"].replace("￼", "").strip()
        vids.append(v)
    return vids


if __name__ == "__main__":
    import sys
    for v in list_videos(sys.argv[1]):
        print(v["published"] or "----------", "S" if v["short"] else "L" if v["short"] is False else "?", v["id"], v["title"])
