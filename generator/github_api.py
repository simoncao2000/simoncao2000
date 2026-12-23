"""Public GitHub stats for the stats, languages and streak cards (needs GITHUB_TOKEN)."""
import datetime as dt
import json
import os
import urllib.request

QUERY = """query($u:String!){user(login:$u){
 contributionsCollection{totalCommitContributions contributionCalendar{totalContributions
  weeks{contributionDays{date contributionCount}}}}
 pullRequests{totalCount} issues{totalCount}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
  nodes{stargazerCount languages(first:10){edges{size node{name}}}}}}}"""


def fetch(user):
    """Stats for `user`, or None when there is no token or the request fails."""
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("No GITHUB_TOKEN, skipping GitHub stats")
        return None
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": user}}).encode(),
        headers={"authorization": f"bearer {token}", "user-agent": "profile-cards"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            u = json.load(r)["data"]["user"]
        cc, repos = u["contributionsCollection"], u["repositories"]
        langs = {}
        for n in repos["nodes"]:
            for e in n["languages"]["edges"]:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
        return dict(
            commits=cc["totalCommitContributions"], prs=u["pullRequests"]["totalCount"],
            issues=u["issues"]["totalCount"], repos=repos["totalCount"],
            stars=sum(n["stargazerCount"] for n in repos["nodes"]), langs=langs,
            total=cc["contributionCalendar"]["totalContributions"],
            days=[(d["date"], d["contributionCount"])
                  for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]])
    except Exception as e:
        print(f"GitHub fetch failed, keeping existing cards: {e}")
        return None


def sample():
    """Placeholder numbers for a preview; the cards using them are labelled."""
    today = dt.date.today()
    days = [((today - dt.timedelta(i)).isoformat(), (i * 7919 % 11) % 5 if i % 9 else 0)
            for i in range(370, -1, -1)]
    return dict(commits=120, prs=12, issues=4, repos=8, stars=3, total=sum(c for _, c in days), days=days,
                langs={"TypeScript": 60, "Python": 18, "Java": 12, "Swift": 6, "CSS": 4}, sample=True)
