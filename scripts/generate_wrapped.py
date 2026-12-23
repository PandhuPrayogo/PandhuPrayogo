"""Generate iridescent dark GitHub Live Activity bento SVG from live GraphQL stats."""
from __future__ import annotations

import json
import os
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USERNAME = os.getenv("GITHUB_USERNAME", "PandhuPrayogo")
TOKEN = os.getenv("GITHUB_TOKEN", "")
OUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "wrapped_bento.svg"

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

LANG_COLORS = {
    "Python": "#C8F560",
    "SQL": "#9CE8F5",
    "TypeScript": "#C4BFFA",
    "JavaScript": "#FFE09E",
    "HTML": "#FF8A65",
    "CSS": "#A78BFA",
    "PHP": "#F472B6",
    "Dart": "#38BDF8",
    "Other": "#94A3B8",
}


def fetch_github_stats(username: str, token: str) -> dict:
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=364)

    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, orderBy: {field: PUSHED_AT, direction: DESC}) {
          nodes {
            name
            pushedAt
            stargazerCount
            languages(first: 5, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({
        "query": query,
        "variables": {
            "login": username,
            "from": start.strftime("%Y-%m-%dT00:00:00Z"),
            "to": now.strftime("%Y-%m-%dT23:59:59Z"),
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "PandhuPrayogo-Live-Activity-Generator",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    user = data["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    total = cal["totalContributions"]

    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    days.sort(key=lambda d: d["date"])

    # Current streak: allow today to be 0 if user hasn't pushed yet today
    current_streak = 0
    for idx in range(len(days) - 1, -1, -1):
        if days[idx]["contributionCount"] > 0:
            current_streak += 1
        elif idx == len(days) - 1:
            continue
        else:
            break

    # Rolling 12-month buckets ordered from 11 months ago to current month
    month_keys = []
    cur_y, cur_m = now.year, now.month
    for offset in range(11, -1, -1):
        m = cur_m - offset
        y = cur_y
        while m <= 0:
            m += 12
            y -= 1
        month_keys.append((y, m))

    month_map = {k: 0 for k in month_keys}
    for d in days:
        parts = d["date"].split("-")
        key = (int(parts[0]), int(parts[1]))
        if key in month_map:
            month_map[key] += d["contributionCount"]

    month_totals = [month_map[k] for k in month_keys]
    month_labels = [MONTH_NAMES[k[1] - 1][0] for k in month_keys]

    repos = user["repositories"]["nodes"]
    stars = 0
    lang_sizes: dict[str, int] = defaultdict(int)
    for repo in repos:
        stars += repo["stargazerCount"]
        for edge in repo["languages"]["edges"]:
            lang_sizes[edge["node"]["name"]] += edge["size"]

    latest_repo = repos[0]["name"] if repos else "None"
    latest_date = repos[0]["pushedAt"][:10] if repos else "no push"

    total_bytes = sum(lang_sizes.values()) or 1
    top_langs = sorted(lang_sizes.items(), key=lambda kv: kv[1], reverse=True)[:4]
    lang_shares = [(name, round(size * 100 / total_bytes, 1)) for name, size in top_langs]

    return {
        "synced": True,
        "updated_at": now.strftime("%Y-%m-%d UTC"),
        "total_contributions": str(total),
        "month_totals": month_totals,
        "month_labels": month_labels,
        "current_streak": str(current_streak),
        "public_repos": str(len(repos)),
        "latest_push": latest_repo[:14],
        "latest_push_date": f"pushed {latest_date}",
        "stars": str(stars),
        "repo_count": f"across {len(repos)} public repos",
        "top_langs": lang_shares or [("Python", 100.0)],
    }


def fallback_placeholder() -> dict:
    # Local runs have no GITHUB_TOKEN, so show honest sync labels instead of fake numbers.
    return {
        "synced": False,
        "updated_at": "READY TO SYNC VIA GITHUB ACTIONS",
        "total_contributions": "LIVE",
        "month_totals": [2, 4, 3, 5, 6, 4, 5, 7, 6, 8, 9, 10],
        "month_labels": [m[0] for m in MONTH_NAMES],
        "current_streak": "--",
        "public_repos": "--",
        "latest_push": "Auto",
        "latest_push_date": "syncs via GitHub Action",
        "stars": "--",
        "repo_count": "run workflow to sync",
        "top_langs": [("Python", 60.0), ("SQL", 20.0), ("HTML", 12.0), ("CSS", 8.0)],
    }


def render_svg(stats: dict) -> str:
    m_vals = stats["month_totals"]
    m_labels = stats["month_labels"]
    m_max = max(m_vals) or 1
    peak_idx = m_vals.index(m_max)
    bars_svg = []
    bar_w = 24
    gap = 10
    base_y = 138
    max_h = 44
    for i, val in enumerate(m_vals):
        bh = max(6, int((val / m_max) * max_h))
        bx = 24 + i * (bar_w + gap)
        by = base_y - bh
        is_peak = stats["synced"] and i == peak_idx
        fill = "#C8F560" if is_peak else "#C4BFFA"
        opacity = "1.0" if is_peak else "0.42"
        bars_svg.append(
            f'<rect x="{bx}" y="{by}" width="{bar_w}" height="{bh}" rx="4" fill="{fill}" fill-opacity="{opacity}" />'
        )
        bars_svg.append(
            f'<text x="{bx + bar_w / 2}" y="{base_y + 15}" text-anchor="middle" fill="#9CA3AF" '
            f'font-family="\'Segoe UI\', Arial, sans-serif" font-size="9.5" font-weight="600">{escape(m_labels[i])}</text>'
        )

    bar_total_w = 760
    lang_rects = []
    lang_labels = []
    cur_x = 0.0
    label_x = 40
    for idx, (lname, pct) in enumerate(stats["top_langs"]):
        seg_w = max(14.0, (pct / 100.0) * bar_total_w)
        if idx == len(stats["top_langs"]) - 1:
            seg_w = max(8.0, bar_total_w - cur_x)
        color = LANG_COLORS.get(lname, "#94A3B8")
        lang_rects.append(
            f'<rect x="{40 + cur_x:.1f}" y="472" width="{seg_w:.1f}" height="10" rx="5" fill="{color}" />'
        )
        cur_x += seg_w + 4
        pct_text = f"{lname} {pct:.0f}%" if stats["synced"] else f"{lname}"
        lang_labels.append(
            f'<circle cx="{label_x}" cy="502" r="4.5" fill="{color}" />'
            f'<text x="{label_x + 11}" y="506" fill="#CBD5E1" font-family="\'Segoe UI\', Arial, sans-serif" '
            f'font-size="12" font-weight="600">{escape(pct_text)}</text>'
        )
        label_x += 125

    status_badge = (
        f"SYNCED DAILY  ·  {stats['updated_at']}" if stats["synced"] else stats["updated_at"]
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="530" viewBox="0 0 840 530" role="img" aria-label="Pandhu Prayogo GitHub Live Activity Dashboard">
  <defs>
    <clipPath id="bentoClip">
      <rect x="0" y="0" width="840" height="530" rx="22" ry="22" />
    </clipPath>
    <radialGradient id="thermalCorner" cx="84%" cy="6%" r="44%">
      <stop offset="0%" stop-color="#FFE09E" stop-opacity="0.72" />
      <stop offset="22%" stop-color="#C8F560" stop-opacity="0.52" />
      <stop offset="46%" stop-color="#9CE8F5" stop-opacity="0.48" />
      <stop offset="68%" stop-color="#5B5FEF" stop-opacity="0.45" />
      <stop offset="86%" stop-color="#FF6B4A" stop-opacity="0.24" />
      <stop offset="100%" stop-color="#0E0F14" stop-opacity="0" />
    </radialGradient>
    <filter id="auraBlur" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="18" />
    </filter>
  </defs>

  <g clip-path="url(#bentoClip)">
    <rect width="840" height="530" fill="#0E0F14" />
    <rect width="840" height="530" fill="url(#thermalCorner)" />

    <g filter="url(#auraBlur)" opacity="0.78">
      <ellipse cx="708" cy="36" rx="130" ry="34" fill="none" stroke="#9CE8F5" stroke-width="14" />
      <ellipse cx="708" cy="36" rx="92" ry="20" fill="none" stroke="#C8F560" stroke-width="10" />
      <ellipse cx="708" cy="36" rx="162" ry="50" fill="none" stroke="#5B5FEF" stroke-width="14" />
    </g>

    <rect x="0.75" y="0.75" width="838.5" height="528.5" rx="21.5" fill="none" stroke="#262938" stroke-width="1.5" />

    <text x="40" y="42" fill="#9CA3AF" font-family="'Segoe UI', Arial, sans-serif" font-size="11" font-weight="700" letter-spacing="1.6">GITHUB LIVE ACTIVITY  ·  @{escape(USERNAME.upper())}  ·  {escape(status_badge)}</text>
    <text x="40" y="84" fill="#C8F560" font-family="'Segoe UI', Arial, sans-serif" font-size="36" font-weight="900" letter-spacing="-0.8">Live <tspan fill="#C4BFFA">Activity</tspan></text>
    <text x="40" y="110" fill="#CBD5E1" font-family="'Segoe UI', Arial, sans-serif" font-size="13.5" font-weight="500">Rolling 365-day engineering history, streak &amp; repository pulse.</text>

    <g transform="translate(40, 134)">
      <rect width="486" height="168" rx="18" fill="#151720" stroke="#262938" stroke-width="1.2" />
      <text x="24" y="30" fill="#CBD5E1" font-family="'Segoe UI', Arial, sans-serif" font-size="11" font-weight="700" letter-spacing="1.3">ROLLING 365-DAY CONTRIBUTIONS</text>
      <text x="24" y="78" fill="#C8F560" font-family="'Segoe UI', Arial, sans-serif" font-size="46" font-weight="900" letter-spacing="-1">{escape(stats['total_contributions'])}</text>
      {''.join(bars_svg)}
    </g>

    <g transform="translate(542, 134)">
      <rect width="258" height="168" rx="18" fill="#151720" stroke="#262938" stroke-width="1.2" />
      <text x="24" y="30" fill="#CBD5E1" font-family="'Segoe UI', Arial, sans-serif" font-size="11" font-weight="700" letter-spacing="1.3">CURRENT STREAK</text>
      <text x="24" y="96" fill="#C4BFFA" font-family="'Segoe UI', Arial, sans-serif" font-size="52" font-weight="900" letter-spacing="-1">{escape(stats['current_streak'])}</text>
      <text x="24" y="128" fill="#FFFFFF" font-family="'Segoe UI', Arial, sans-serif" font-size="15.5" font-weight="700">active days</text>
      <text x="24" y="148" fill="#9CA3AF" font-family="'Segoe UI', Arial, sans-serif" font-size="11.5" font-weight="500">automated daily tracker</text>
    </g>

    <g transform="translate(40, 318)">
      <rect width="242" height="118" rx="18" fill="#151720" stroke="#262938" stroke-width="1.2" />
      <text x="22" y="28" fill="#CBD5E1" font-family="'Segoe UI', Arial, sans-serif" font-size="11" font-weight="700" letter-spacing="1.3">PUBLIC REPOS</text>
      <text x="22" y="76" fill="#C4BFFA" font-family="'Segoe UI', Arial, sans-serif" font-size="38" font-weight="900">{escape(stats['public_repos'])}</text>
      <text x="22" y="100" fill="#9CA3AF" font-family="'Segoe UI', Arial, sans-serif" font-size="11.5" font-weight="500">original repositories</text>
    </g>

    <g transform="translate(298, 318)">
      <rect width="242" height="118" rx="18" fill="#151720" stroke="#262938" stroke-width="1.2" />
      <text x="22" y="28" fill="#CBD5E1" font-family="'Segoe UI', Arial, sans-serif" font-size="11" font-weight="700" letter-spacing="1.3">LATEST PUSH</text>
      <text x="22" y="76" fill="#FF8A65" font-family="'Segoe UI', Arial, sans-serif" font-size="28" font-weight="900">{escape(stats['latest_push'])}</text>
      <text x="22" y="100" fill="#9CA3AF" font-family="'Segoe UI', Arial, sans-serif" font-size="11.5" font-weight="500">{escape(stats['latest_push_date'])}</text>
    </g>

    <g transform="translate(556, 318)">
      <rect width="244" height="118" rx="18" fill="#151720" stroke="#262938" stroke-width="1.2" />
      <text x="22" y="28" fill="#CBD5E1" font-family="'Segoe UI', Arial, sans-serif" font-size="11" font-weight="700" letter-spacing="1.3">STARS EARNED</text>
      <text x="22" y="76" fill="#9CE8F5" font-family="'Segoe UI', Arial, sans-serif" font-size="38" font-weight="900">{escape(stats['stars'])}</text>
      <text x="22" y="100" fill="#9CA3AF" font-family="'Segoe UI', Arial, sans-serif" font-size="11.5" font-weight="500">{escape(stats['repo_count'])}</text>
    </g>

    <text x="40" y="460" fill="#9CA3AF" font-family="'Segoe UI', Arial, sans-serif" font-size="11" font-weight="700" letter-spacing="1.4">TOP LANGUAGES</text>
    {''.join(lang_rects)}
    {''.join(lang_labels)}
  </g>
</svg>
"""


def main() -> None:
    stats = fetch_github_stats(USERNAME, TOKEN) if TOKEN else fallback_placeholder()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(render_svg(stats), encoding="utf-8")
    print(f"Generated {OUT_PATH} (synced={stats['synced']})")


if __name__ == "__main__":
    main()
