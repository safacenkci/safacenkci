"""GitHub GraphQL API'sinden profil verisini çeker (yalnızca standart kütüphane)."""

import datetime as dt
import json
import os
import urllib.request

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    pullRequests { totalCount }
    repositories(ownerAffiliations: OWNER, first: 100, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes { name languages(first: 12) { edges { size node { name color } } } }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

MONTHS = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def fetch(login: str, token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-generator"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def tr_date(d: dt.date) -> str:
    return f"{d.day:02d} {MONTHS[d.month - 1]}"


def summarize(user: dict, login: str, skip_repos=()) -> dict:
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"])
            for w in cal["weeks"] for d in w["contributionDays"]]
    weeks = [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]]
    first_wd = dt.date.fromisoformat(cal["weeks"][0]["contributionDays"][0]["date"]).weekday()

    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    tail = days[:-1] if days and days[-1][1] == 0 else days  # bugün henüz katkı yoksa seri bozulmasın
    for _, c in reversed(tail):
        if not c:
            break
        current += 1
    best_date, best = max(days, key=lambda x: x[1]) if days else (dt.date.today(), 0)

    langs = {}
    for repo in user["repositories"]["nodes"]:
        if repo["name"] in skip_repos:
            continue
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            size, color = langs.get(name, (0, e["node"]["color"] or "#8b949e"))
            langs[name] = (size + e["size"], color)
    total_bytes = sum(s for s, _ in langs.values()) or 1
    languages = sorted(((k, s / total_bytes, c) for k, (s, c) in langs.items()), key=lambda x: -x[1])

    created = dt.date.fromisoformat(user["createdAt"][:10])
    return {
        "login": login,
        "total": cal["totalContributions"],
        "weeks": weeks,
        "first_weekday": first_wd,
        "first_date": days[0][0].isoformat() if days else None,
        "active_days": sum(1 for _, c in days if c),
        "n_days": len(days),
        "longest": longest,
        "current": current,
        "best": best,
        "best_date": tr_date(best_date),
        "best_iso": best_date.isoformat(),
        "prs": user["pullRequests"]["totalCount"],
        "repos": user["repositories"]["totalCount"],
        "since": created.year,
        "languages": languages,
        "updated": tr_date(dt.date.today()) + f" {dt.date.today().year}",
    }


def load(login: str, cache: str | None = None) -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        user = fetch(login, token)
        if cache:
            with open(cache, "w", encoding="utf-8") as f:
                json.dump(user, f)
    elif cache and os.path.exists(cache):
        with open(cache, encoding="utf-8") as f:
            user = json.load(f)
    else:
        raise SystemExit("GITHUB_TOKEN tanımlı değil ve önbellek yok.")
    return summarize(user, login, skip_repos=(login,))
