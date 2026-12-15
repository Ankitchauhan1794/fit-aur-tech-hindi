"""Contract shared by the daily trend selector and the Blogger feed."""
import html
import re
from urllib.parse import urlsplit


def https(value):
    if not isinstance(value, str):
        return False
    try:
        parts = urlsplit(value)
        return parts.scheme == "https" and bool(parts.hostname) and not parts.username
    except ValueError:
        return False


def errors(story, date):
    trend = story.get("trend")
    if not isinstance(trend, dict) or trend.get("date_ist") != date:
        return ["no trend evidence for the requested IST date"]
    issues = []
    if not all(isinstance(trend.get(k), str) and trend[k].strip()
               for k in ("query", "signal")) or not https(trend.get("evidence_url")):
        issues.append("missing search query, observed growth or evidence URL")
    if not https(trend.get("source_url")) or trend["source_url"] == trend.get("evidence_url"):
        issues.append("a separate factual source is required")
    for key in ("id", "slug"):
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(story.get(key, ""))):
            issues.append("invalid " + key)
    blog = story.get("article")
    if not isinstance(blog, dict):
        return issues + ["missing companion article"]
    for key in ("title", "intro"):
        if not isinstance(blog.get(key), str) or not blog[key].strip():
            issues.append("missing article " + key)
    sections = blog.get("sections")
    if not isinstance(sections, list) or len(sections) < 2:
        return issues + ["article needs at least two sections"]
    for section in sections:
        if not isinstance(section, dict) or not all(
            isinstance(section.get(k), str) and section[k].strip() for k in ("heading", "body")
        ):
            issues.append("incomplete article section")
    return issues


def blogger_item(story, base):
    article = story["article"]
    escape = html.escape
    url = base + "/stories/" + story["slug"] + "/"
    parts = ["<p>" + escape(article["intro"]) + "</p>",
             f'<img src="{base}/assets/{story["slug"]}/poster.jpg" alt="{escape(story["topic"])}" style="max-width:100%;height:auto">']
    for section in article["sections"]:
        parts.extend(["<h2>" + escape(section["heading"]) + "</h2>",
                      "<p>" + escape(section["body"]) + "</p>"])
    parts.append(f'<p><a href="{escape(story["trend"]["source_url"])}">मूल स्रोत पढ़ें</a> · <a href="{url}">तस्वीरों में समझें</a></p>')
    return {"id": story["id"], "date": story["_date"], "title": article["title"],
            "description": article["intro"][:150],
            "content": "".join(parts), "category": story["category"]}
