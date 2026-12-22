"""Read the public GitHub numbers the profile art shows. Needs GITHUB_TOKEN; prints JSON."""
import collections, datetime, json, os, urllib.request

LOGIN = "Junn4423"
TZ = datetime.timezone(datetime.timedelta(hours=7))


def gql(query, **variables):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": variables}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit(f"GitHub API: {body['errors'][0]['message']}")
    return body["data"]["user"]


def main():
    user = gql(
        """query($login:String!){user(login:$login){id
        contributionsCollection{contributionYears contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}
        pinnedItems(first:6,types:REPOSITORY){nodes{...on Repository{name url stargazerCount primaryLanguage{name}}}}
        repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{stargazerCount
          languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}""",
        login=LOGIN,
    )
    history = "history(first:100,author:{id:$id}){totalCount nodes{committedDate}}"
    commits = gql(
        "query($login:String!,$id:ID!){user(login:$login){repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false)"
        "{nodes{name defaultBranchRef{target{...on Commit{%s}}}}}}}" % history,
        login=LOGIN, id=user["id"],
    )["repositories"]["nodes"]
    years = user["contributionsCollection"]["contributionYears"]
    per_year = gql(
        "query($login:String!){user(login:$login){%s}}" % " ".join(
            f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z"){{contributionCalendar{{totalContributions}}}}' for y in years),
        login=LOGIN,
    )
    hours, count = [0] * 24, {}
    for repo in commits:
        log = ((repo["defaultBranchRef"] or {}).get("target") or {}).get("history") or {"totalCount": 0, "nodes": []}
        count[repo["name"]] = log["totalCount"]
        for node in log["nodes"]:
            hours[datetime.datetime.fromisoformat(node["committedDate"].replace("Z", "+00:00")).astimezone(TZ).hour] += 1
    languages = collections.Counter()
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            languages[edge["node"]["name"]] += edge["size"]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    print(json.dumps({
        "year": calendar["totalContributions"],
        "all": sum(y["contributionCalendar"]["totalContributions"] for y in per_year.values()),
        "since": min(years),
        "weeks": [[[d["date"], d["contributionCount"], d["weekday"]] for d in w["contributionDays"]] for w in calendar["weeks"]],
        "repos": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in user["repositories"]["nodes"]),
        "languages": languages.most_common(),
        "hours": hours,
        "pinned": [{"name": p["name"], "language": (p["primaryLanguage"] or {}).get("name", ""), "stars": p["stargazerCount"],
                    "commits": count.get(p["name"], 0)} for p in user["pinnedItems"]["nodes"]],
    }))


if __name__ == "__main__":
    main()
