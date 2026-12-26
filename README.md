# Cricket Database API: Python client

The official Python client for the [Cricket Database API](https://cricketdatabase.com): cricket results since 1877, full scorecards, every ball since December 2001, live scores, players, teams, grounds, competitions, records and analytics, for the men's and women's game.

[Website](https://cricketdatabase.com) · [Documentation](https://cricketdatabase.com/documentation) · [Get a free key](https://cricketdatabase.com/account/sign-in) · [Plans](https://cricketdatabase.com/pricing) · [Support](https://cricketdatabase.com/support)

```python
from cricketdatabase import Client

cricket = Client("your key")

for match in cricket.matches.yesterday().items():
    print(match["competition"], *(f"{t['name']} {t['score']}" for t in match["teams"]), match["result"])
```

That runs on the free key.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [find a player or team](#find-a-player-or-team) · [a scorecard](#a-scorecard) · [ball by ball](#ball-by-ball) · [live scores](#live-scores) · [career statistics](#career-statistics) · [batter against bowler](#batter-against-bowler) · [a season](#a-season) · [records](#records) · [win probability](#win-probability) · [fantasy points](#fantasy-points) · [pandas](#every-ball-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **Results** | Every men's Test, one-day and T20 international back to 1877, women's internationals, and domestic cricket around the world |
| **Scorecards** | Batting with dismissals, bowling, extras, partnerships and the fall of wickets |
| **Ball by ball** | Nearly 14 million deliveries since December 2001, each with batter, bowler, runs, extras and wicket |
| **Live** | Scores, who is batting and bowling, the chase and each ball, read every minute |
| **Players** | More than 23,000, with career figures by format and every innings |
| **Grounds and competitions** | More than 1,300 grounds and 1,400 competitions, with champions season by season |
| **Analytics** | Matchups, phases, par scores, chases, toss effect and win probability |

Not every match is held to the same depth. `coverage` on each match says whether it has every ball, a scorecard, the totals or the result.

## Install

```bash
pip install git+https://github.com/CricketDatabase/python-sdk
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://cricketdatabase.com/account/sign-in). No card is needed.
2. Set it as `CRICKET_API_KEY`, or pass it to `Client("your key")`.
3. Ask for something:

```python
from cricketdatabase import Client

with Client() as cricket:
    for m in cricket.matches.list(format="t20i", gender="female").items():
        print(m["date"], m["teams"][0]["name"], "v", m["teams"][1]["name"], m["result"])
```

An answer behaves like the data inside it, and also tells you about the call:

```python
player = cricket.players.get("je-root")
player["name"]                              # "JE Root"
player.data                                 # the plain dict
player.meta                                 # paging, and notes on the answer
player.rate_limit.quota_remaining           # calls left today
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

Matches and scorecards from the last 30 days, and every player, team, ground and competition, at 50 calls a day and 10 a minute. Some answers come as a sample, such as a player's last ten innings. [The table below](#every-endpoint) gives the plan for each call.

A call your plan does not reach raises `UpgradeRequiredError`, and `plan_needed` names the plan that opens it.

## Recipes

### Find a player or team

```python
found = cricket.database.search("root")
for p in found["players"]:
    print(p["player"], p["name"], p["matches"])         # je-root JE Root 524
```

`found` also has `teams`, `venues` and `competitions`. The address, such as `je-root`, is what every other call takes.

### A scorecard

```python
card = cricket.matches.scorecard("2026-09-17-sri-lanka-v-england")
for innings in card["innings"]:
    print(innings["name"], f"{innings['runs']}/{innings['wickets']}", "in", innings["overs"])
    for b in innings["batting"]:
        print("  ", b["name"], b["dismissal"], b["runs"], f"({b['balls']})")
    for b in innings["bowling"]:
        print("  ", b["name"], b["overs"], b["maidens"], b["runs"], b["wickets"])
```

### Ball by ball

```python
balls = cricket.matches.deliveries("2026-09-17-sri-lanka-v-england")
names = balls["players"]
for d in balls.items():
    print(f"{d['over']}.{d['ball']}", names[d["bowler"]], "to", names[d["batter"]], d["runs"]["total"])
```

`matches.overs()`, `matches.partnerships()` and `matches.reviews()` give the same match in larger pieces.

### Live scores

```python
live = cricket.live.list(international=True)
for m in live.items():
    print(m["name"], *(t["score"] for t in m["teams"]), m["status"])

# Every ball of the first match that has them
for m in [m for m in live["results"] if m["ball_by_ball"]][:1]:
    balls = cricket.live.balls(m["match"])
    for ball in balls.items():
        print(ball["ball_id"], ball["bowler"]["name"], "to", ball["batter"]["name"], ball["runs"]["total"])
    new = cricket.live.balls(m["match"], balls["next"])      # only the balls since
```

### Career statistics

```python
root = cricket.players.stats("je-root")
for form, b in root["batting"].items():
    print(form, b["matches"], b["runs"], b["average"], b["hundreds"])

for innings in cricket.players.innings("je-root", format="test", year=2026).items():
    print(innings["date"], innings["opponent"], innings["runs"], innings["balls"])
```

### Batter against bowler

```python
m = cricket.analytics.matchups("je-root", "pj-cummins")
print(m["balls"], "balls,", m["runs"], "runs, out", m["dismissals"], "times")

cricket.analytics.splits("je-root", format="test")      # by opponent, ground, year and position
cricket.analytics.phases("jc-buttler", format="t20i")   # powerplay, middle and death overs
```

### A season

```python
season = cricket.competitions.season("t20-blast", "2025")
print(season["champion"])
for row in season["table"]:
    print(row["name"], row["played"], row["won"], row["lost"])

for s in cricket.competitions.seasons("t20-blast").items():
    print(s["season"], s["champion"], s["most_runs"]["name"], s["most_runs"]["runs"])
```

### Records

```python
for row in cricket.records.list("most-runs", format="test").items():
    print(row["name"], row["runs"], row["innings"])
```

### Win probability

```python
wp = cricket.analytics.win_probability("2026-09-17-sri-lanka-v-england")
for innings in wp["innings"]:
    for o in innings["overs"]:
        print(innings["name"], o["over"], o["total"], o["wickets"], o["win_probability"])
```

`wp["model"]` says how many matches the model learned from and how well it did on matches it had not seen.

### Fantasy points

```python
points = cricket.fantasy.points("2026-09-17-sri-lanka-v-england", rules={"wkt": 30, "catch": 10})
for team in points["teams"]:
    for p in team["players"]:
        print(p["name"], p["total"], p["batting"], p["bowling"], p["fielding"])
```

Leave `rules` out for the API's own scoring, which `fantasy.rules()` lists.

### Every ball into pandas

```python
import pandas as pd

df = pd.json_normalize(list(cricket.matches.deliveries("2026-09-17-sri-lanka-v-england").items()))
df.groupby(["innings", "over"])["runs.total"].sum()
```

## Every endpoint

The 56 endpoints here each link to their own page in the documentation, with every parameter. **Archive** calls are also on Pro and Analyst Pro. **Match Week** calls marked so read the last 7 days on that plan, and older matches from Archive up.

### Matches

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `matches.list()` | [`GET /v1/matches`](https://cricketdatabase.com/documentation/matches) | Matches, newest first | Free, for the last 30 days |
| `matches.get()` | [`GET /v1/matches/{match}`](https://cricketdatabase.com/documentation/match) | One match, with teams, result, toss, ground, officials and the innings totals | Free, for the last 30 days |
| `matches.scorecard()` | [`GET /v1/matches/{match}/scorecard`](https://cricketdatabase.com/documentation/scorecard) | Batting with dismissals, bowling, extras and the fall of wickets for each innings, and the weather | Free, for the last 30 days |
| `matches.lineups()` | [`GET /v1/matches/{match}/lineups`](https://cricketdatabase.com/documentation/match) | The players of each side, with their roles and playing styles | Free, for the last 30 days |
| `matches.deliveries()` | [`GET /v1/matches/{match}/deliveries`](https://cricketdatabase.com/documentation/deliveries) | Every ball, with batter, partner, bowler, runs, extras and wickets | Free, as a sample |
| `matches.overs()` | [`GET /v1/matches/{match}/overs`](https://cricketdatabase.com/documentation/overs) | Over by over: runs, wickets, extras, the running total and the bowler | Match Week |
| `matches.partnerships()` | [`GET /v1/matches/{match}/partnerships`](https://cricketdatabase.com/documentation/partnerships) | Every partnership: the pair, runs, balls and how it ended | Match Week |
| `matches.reviews()` | [`GET /v1/matches/{match}/reviews`](https://cricketdatabase.com/documentation/reviews) | Every DRS review: the ball, who asked, the umpire and the decision | Match Week |
| `matches.yesterday()` | [`GET /v1/results/yesterday`](https://cricketdatabase.com/documentation/results-yesterday) | Every result from the latest day held | Free |

### Live scores

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `live.list()` | [`GET /v1/live`](https://cricketdatabase.com/documentation/live) | Matches in play, with the score of each innings | Match Week or Pro |
| `live.get()` | [`GET /v1/live/{match}`](https://cricketdatabase.com/documentation/live-match) | One match in play: who is batting and bowling, the partnership, the chase and the last 12 balls | Match Week or Pro |
| `live.lineups()` | [`GET /v1/live/{match}/lineups`](https://cricketdatabase.com/documentation/live-lineups) | The squad before the toss and the eleven after it, with captain and keeper | Match Week or Pro |
| `live.balls()` | [`GET /v1/live/{match}/balls`](https://cricketdatabase.com/documentation/live-balls) | Every ball of a match in play | Match Week or Pro |

### Players

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `players.list()` | [`GET /v1/players`](https://cricketdatabase.com/documentation/players) | Players by most matches, or by name | Free |
| `players.get()` | [`GET /v1/players/{player}`](https://cricketdatabase.com/documentation/player) | A player's teams, first and latest match, birth details and playing style | Free |
| `players.stats()` | [`GET /v1/players/{player}/stats`](https://cricketdatabase.com/documentation/player-stats) | Career batting and bowling by format | Free |
| `players.fielding()` | [`GET /v1/players/{player}/fielding`](https://cricketdatabase.com/documentation/player-stats) | Catches, stumpings and run outs by format | Free |
| `players.innings()` | [`GET /v1/players/{player}/innings`](https://cricketdatabase.com/documentation/player-innings) | Every batting innings, newest first | Free, as a sample |
| `players.bowling()` | [`GET /v1/players/{player}/bowling`](https://cricketdatabase.com/documentation/player-bowling) | Every bowling spell, newest first | Free, as a sample |

### Teams

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `teams.list()` | [`GET /v1/teams`](https://cricketdatabase.com/documentation/teams) | Every team, international or club, by most matches | Free |
| `teams.get()` | [`GET /v1/teams/{team}`](https://cricketdatabase.com/documentation/team) | A team's record by format, main competitions and most-capped players | Free |
| `teams.matches()` | [`GET /v1/teams/{team}/matches`](https://cricketdatabase.com/documentation/team-matches) | A team's matches, newest first | Free, for the last 30 days |
| `teams.head_to_head()` | [`GET /v1/teams/{team}/head-to-head/{other}`](https://cricketdatabase.com/documentation/head-to-head) | Two teams against each other by format, with the last ten meetings | Archive |

### Grounds

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `venues.list()` | [`GET /v1/venues`](https://cricketdatabase.com/documentation/venues) | Every ground, most used first | Free |
| `venues.get()` | [`GET /v1/venues/{venue}`](https://cricketdatabase.com/documentation/venue) | A ground's matches by format, highest totals and most runs there | Free |
| `venues.matches()` | [`GET /v1/venues/{venue}/matches`](https://cricketdatabase.com/documentation/venue-matches) | The matches at a ground, newest first | Free, for the last 30 days |

### Competitions

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `competitions.list()` | [`GET /v1/competitions`](https://cricketdatabase.com/documentation/competitions) | Every competition, with its kind, gender, dates and matches | Free |
| `competitions.get()` | [`GET /v1/competitions/{competition}`](https://cricketdatabase.com/documentation/competition) | A competition's titles by team and all-time leaders | Free |
| `competitions.seasons()` | [`GET /v1/competitions/{competition}/seasons`](https://cricketdatabase.com/documentation/seasons) | Every season, with its champion, final, top run scorer and wicket taker | Free |
| `competitions.season()` | [`GET /v1/competitions/{competition}/seasons/{season}`](https://cricketdatabase.com/documentation/season) | One season: every result, the table and the leaders. 2025/26 is written `2025-26` | Free |
| `competitions.squads()` | [`GET /v1/competitions/{competition}/seasons/{season}/squads`](https://cricketdatabase.com/documentation/season-squads) | The players each side used in a season, most matches first | Free |

### Records

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `records.list()` | [`GET /v1/records`](https://cricketdatabase.com/documentation/records) | The leaders of all time | Free, as a sample |

### Analytics

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `analytics.matchups()` | [`GET /v1/analytics/matchups`](https://cricketdatabase.com/documentation/matchups) | A batter against a bowler: balls, runs, dismissals, strike rate and average | Free as a sample, Analyst Pro in full |
| `analytics.splits()` | [`GET /v1/analytics/players/{player}/splits`](https://cricketdatabase.com/documentation/splits) | A player by opponent, ground, year, innings and position | Analyst Pro |
| `analytics.phases()` | [`GET /v1/analytics/players/{player}/phases`](https://cricketdatabase.com/documentation/phases) | A player in the powerplay, middle and death overs | Analyst Pro |
| `analytics.dismissals()` | [`GET /v1/analytics/players/{player}/dismissals`](https://cricketdatabase.com/documentation/dismissals) | How a player gets out: by kind, by bowler and by balls faced | Analyst Pro |
| `analytics.scoring()` | [`GET /v1/analytics/players/{player}/scoring`](https://cricketdatabase.com/documentation/scoring) | A player's share of dots, singles, twos, threes, fours and sixes | Analyst Pro |
| `analytics.form()` | [`GET /v1/analytics/players/{player}/form`](https://cricketdatabase.com/documentation/form) | Rolling average and strike rate over the last innings | Free as a sample, Analyst Pro in full |
| `analytics.par_scores()` | [`GET /v1/analytics/venues/{venue}/par-scores`](https://cricketdatabase.com/documentation/par-scores) | First-innings totals at a ground by format and year, and batting first against chasing | Analyst Pro |
| `analytics.toss()` | [`GET /v1/analytics/venues/{venue}/toss`](https://cricketdatabase.com/documentation/toss) | What toss winners choose at a ground, and how often they win | Analyst Pro |
| `analytics.team_phases()` | [`GET /v1/analytics/teams/{team}/phases`](https://cricketdatabase.com/documentation/team-phases) | A team's run rate and wickets by phase, year by year | Analyst Pro |
| `analytics.trends()` | [`GET /v1/analytics/competitions/{competition}/trends`](https://cricketdatabase.com/documentation/trends) | A competition season by season: first-innings average, run rate, boundaries and chases won | Analyst Pro |
| `analytics.chases()` | [`GET /v1/analytics/chases`](https://cricketdatabase.com/documentation/chases) | How often each size of target is chased down | Analyst Pro |
| `analytics.worm()` | [`GET /v1/analytics/matches/{match}/worm`](https://cricketdatabase.com/documentation/worm) | Runs and wickets for each over, with running totals, for worm and Manhattan charts | Free as a sample, Analyst Pro in full |
| `analytics.win_probability()` | [`GET /v1/analytics/matches/{match}/win-probability`](https://cricketdatabase.com/documentation/win-probability) | How likely the batting side was to win after each over of a one-day or T20 match | Free as a sample, Analyst Pro in full |
| `analytics.upsets()` | [`GET /v1/upsets`](https://cricketdatabase.com/documentation/upsets) | Results the API's own ratings did not expect, each with the reasons | Analyst Pro |

### Fantasy points

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `fantasy.rules()` | [`GET /v1/fantasy/rules`](https://cricketdatabase.com/documentation/fantasy-rules) | What each run, wicket and catch is worth by default | Free |
| `fantasy.points()` | [`GET /v1/fantasy/matches/{match}/points`](https://cricketdatabase.com/documentation/fantasy-points) | Every player's points in a match, item by item | Free, for the last 30 days |
| `fantasy.best_xi()` | [`GET /v1/fantasy/matches/{match}/best-xi`](https://cricketdatabase.com/documentation/fantasy-best-xi) | The highest-scoring eleven of a match, in hindsight | Free, for the last 30 days |
| `fantasy.rankings()` | [`GET /v1/fantasy/rankings`](https://cricketdatabase.com/documentation/fantasy-rankings) | Active players by average fantasy points, weighted by the opposition | Free as a sample, Analyst Pro in full |
| `fantasy.form()` | [`GET /v1/fantasy/players/{player}/form`](https://cricketdatabase.com/documentation/fantasy-player-form) | A player's fantasy record in each format, with the last ten matches | Free, for the last 30 days |
| `fantasy.splits()` | [`GET /v1/fantasy/players/{player}/splits`](https://cricketdatabase.com/documentation/fantasy-player-splits) | A player's fantasy points by ground, opponent and year | Free as a sample, Analyst Pro in full |
| `fantasy.live_points()` | [`GET /v1/fantasy/live/{match}/points`](https://cricketdatabase.com/documentation/fantasy-live-points) | The points so far in a match in play | Analyst Pro |

### Search and status

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `database.search()` | [`GET /v1/search`](https://cricketdatabase.com/documentation/search) | Players, teams, grounds and competitions by at least 2 letters of a name | Free |
| `database.status()` | [`GET /v1/status`](https://cricketdatabase.com/documentation/status) | When the data was last updated, and how much is held | Free |

### Your key

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://cricketdatabase.com/documentation/usage) | The plan, calls used today, the limits and when they reset | Free |

## Paging

Long lists come 50 rows a page, or up to 100 with `limit`. `items()` walks all of them, fetching as it goes:

```python
for m in cricket.teams.matches("england", format="test").items():          # every Test
    ...
for m in cricket.teams.matches("england", format="test").items(max=100):  # the last 100
    ...
for page in cricket.players.innings("je-root").pages():
    print(page.meta["count"])
```

Each page is one call. `items()` also reads the rows of an answer that holds them beside other details, such as the balls of a match.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from cricketdatabase import AsyncClient

async def main():
    async with AsyncClient() as cricket:
        a, b = await asyncio.gather(cricket.players.get("je-root"), cricket.players.get("v-kohli"))
        print(a["name"], b["name"])
        page = await cricket.matches.yesterday()
        async for m in page.items():
            print(m["competition"], m["result"])

asyncio.run(main())
```

## Errors

Every error extends `CricketAPIError`. Those the API sends also carry `status`, `code` and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The endpoint or the dates are on a bigger plan, which `plan_needed` names |
| `NotFoundError` | Nothing has that address, or the match is held without its balls or a scorecard, which `code` says |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls this minute, and the retries ran out |
| `QuotaExceededError` | The day's calls are spent. They start again at 00:00 UTC |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from cricketdatabase import NotFoundError, UpgradeRequiredError

try:
    match = cricket.matches.get("2026-09-17-sri-lanka-v-england")
except NotFoundError:
    print("No such match")
except UpgradeRequiredError as e:
    print(e, e.plan_needed)
```

The API's own list is on the [errors page](https://cricketdatabase.com/documentation/guides/errors).

## Limits and retries

- Over the minute's limit, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `cricket.last_rate_limit` holds the limits from the last answer, and `cricket.account.usage()` reads them in full without counting as a call.

Only calls that succeed count towards the day. The [limits page](https://cricketdatabase.com/documentation/guides/limits) has the figures for each plan.

## Settings

```python
Client(
    api_key=None,          # or CRICKET_API_KEY
    timeout=30.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `cricket.get("/v1/players/{player}/stats", {"player": "je-root"})`.

## Questions

**Is there a free cricket API?** Yes. A [free key](https://cricketdatabase.com/account/sign-in) reads the last 30 days of matches and scorecards, and every player, team, ground and competition, with no card.

**Does it have ball by ball data?** Yes, for matches since December 2001. The free key reads a sample, and the paid plans every ball of the matches they cover.

**Does it have live cricket scores?** Yes, on the Match Week, Pro and Analyst Pro plans, read every minute through `cricket.live`.

**Does it cover women's cricket?** Yes. Pass `gender="female"` to any list of matches or players.

**How far back do results go?** Men's internationals go back to the first Test in 1877, with a scorecard, the totals or the result.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://cricketdatabase.com/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://cricketdatabase.com/support). For this client, open an [issue](https://github.com/CricketDatabase/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://cricketdatabase.com/terms).
