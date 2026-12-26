"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~cricketdatabase.Client` a call returns a :class:`~cricketdatabase.Response`, on
:class:`~cricketdatabase.AsyncClient` an awaitable :class:`~cricketdatabase.AsyncResponse`.

Each description ends with the plan that opens it: https://cricketdatabase.com/pricing

Matches, players, teams, grounds and competitions are named by their address, such as ``je-root`` or
``2026-09-17-sri-lanka-v-england``. ``database.search()`` finds them. ``format`` is ``test``, ``odi``, ``t20i``, ``t20``,
``multi-day`` or ``one-day``, and ``gender`` is ``male`` or ``female``. A page holds 50 rows, or up to 100 with ``limit``.
"""

from __future__ import annotations

from datetime import date
from typing import Any, Generic, Mapping, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" is a word Python keeps for itself, so the methods say date_from and date_to.
        named = {{"date_from": "from", "date_to": "to"}.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Matches(_Resource[R]):
    """Results, scorecards and every ball."""

    def list(self, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *, date: Optional[Day] = None,
             year: Optional[int] = None, month: Optional[int] = None, format: Optional[str] = None,
             gender: Optional[str] = None, team: Optional[str] = None, venue: Optional[str] = None,
             competition: Optional[str] = None, coverage: Optional[str] = None, limit: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/matches``: matches, newest first. ``coverage`` is ``full`` (every ball), ``scorecard``,
        ``totals`` or ``result_only``. Plan: Free, for the last 30 days."""
        return self._get("/v1/matches", date_from=date_from, date_to=date_to, date=date, year=year, month=month,
                         format=format, gender=gender, team=team, venue=venue, competition=competition,
                         coverage=coverage, limit=limit, page=page, cursor=cursor)

    def get(self, match: str) -> R:
        """``GET /v1/matches/{match}``: one match, with teams, result, toss, ground, officials and the innings
        totals. Plan: Free, for the last 30 days."""
        return self._get("/v1/matches/{match}", match=match)

    def scorecard(self, match: str) -> R:
        """``GET /v1/matches/{match}/scorecard``: batting with dismissals, bowling, extras and the fall of
        wickets for each innings, and the weather. Plan: Free, for the last 30 days."""
        return self._get("/v1/matches/{match}/scorecard", match=match)

    def lineups(self, match: str) -> R:
        """``GET /v1/matches/{match}/lineups``: the players of each side, with their roles and playing styles.
        Plan: Free, for the last 30 days."""
        return self._get("/v1/matches/{match}/lineups", match=match)

    def deliveries(self, match: str) -> R:
        """``GET /v1/matches/{match}/deliveries``: every ball, with batter, partner, bowler, runs, extras and
        wickets. The names are in ``players``. Plan: Free, as a sample."""
        return self._get("/v1/matches/{match}/deliveries", match=match)

    def overs(self, match: str) -> R:
        """``GET /v1/matches/{match}/overs``: over by over: runs, wickets, extras, the running total and the
        bowler. Plan: Match Week."""
        return self._get("/v1/matches/{match}/overs", match=match)

    def partnerships(self, match: str) -> R:
        """``GET /v1/matches/{match}/partnerships``: every partnership: the pair, runs, balls and how it
        ended. Plan: Match Week."""
        return self._get("/v1/matches/{match}/partnerships", match=match)

    def reviews(self, match: str) -> R:
        """``GET /v1/matches/{match}/reviews``: every DRS review: the ball, who asked, the umpire and the
        decision. Plan: Match Week."""
        return self._get("/v1/matches/{match}/reviews", match=match)

    def yesterday(self) -> R:
        """``GET /v1/results/yesterday``: every result from the latest day held. Plan: Free."""
        return self._get("/v1/results/yesterday")


class Live(_Resource[R]):
    """Matches in play, read every minute."""

    def list(self, state: Optional[str] = None, *, format: Optional[str] = None,  # noqa: A002
             international: Optional[bool] = None) -> R:
        """``GET /v1/live``: matches in play, with the score of each innings. ``state`` is ``live``,
        ``upcoming`` (the next 24 hours), ``finished`` (the last 48) or ``all``. Plan: Match Week or Pro."""
        return self._get("/v1/live", state=state, format=format, international=international)

    def get(self, match: str) -> R:
        """``GET /v1/live/{match}``: one match in play: who is batting and bowling, the partnership, the chase
        and the last 12 balls. Plan: Match Week or Pro."""
        return self._get("/v1/live/{match}", match=match)

    def lineups(self, match: str) -> R:
        """``GET /v1/live/{match}/lineups``: the squad before the toss and the eleven after it, with captain
        and keeper. Plan: Match Week or Pro."""
        return self._get("/v1/live/{match}/lineups", match=match)

    def balls(self, match: str, after: Optional[str] = None) -> R:
        """``GET /v1/live/{match}/balls``: every ball of a match in play. Pass the last answer's ``next`` as
        ``after`` to get only the balls since. Plan: Match Week or Pro."""
        return self._get("/v1/live/{match}/balls", match=match, after=after)


class Players(_Resource[R]):
    """Players: profiles, career figures and innings by innings."""

    def list(self, q: Optional[str] = None, *, team: Optional[str] = None, gender: Optional[str] = None,
             limit: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players``: players by most matches, or by name. Plan: Free."""
        return self._get("/v1/players", q=q, team=team, gender=gender, limit=limit, page=page, cursor=cursor)

    def get(self, player: str) -> R:
        """``GET /v1/players/{player}``: a player's teams, first and latest match, birth details and playing
        style. Plan: Free."""
        return self._get("/v1/players/{player}", player=player)

    def stats(self, player: str, *, format: Optional[str] = None, competition: Optional[str] = None,  # noqa: A002
              season: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
              opposition: Optional[str] = None, venue: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/stats``: career batting and bowling by format. Plan: Free."""
        return self._get("/v1/players/{player}/stats", player=player, format=format, competition=competition,
                         season=season, date_from=date_from, date_to=date_to, opposition=opposition, venue=venue)

    def fielding(self, player: str, *, format: Optional[str] = None, competition: Optional[str] = None,  # noqa: A002
                 season: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                 opposition: Optional[str] = None, venue: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/fielding``: catches, stumpings and run outs by format. Plan: Free."""
        return self._get("/v1/players/{player}/fielding", player=player, format=format, competition=competition,
                         season=season, date_from=date_from, date_to=date_to, opposition=opposition, venue=venue)

    def innings(self, player: str, *, format: Optional[str] = None, year: Optional[int] = None,  # noqa: A002
                limit: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/innings``: every batting innings, newest first. Plan: Free, as a
        sample."""
        return self._get("/v1/players/{player}/innings", player=player, format=format, year=year, limit=limit,
                         page=page, cursor=cursor)

    def bowling(self, player: str, *, format: Optional[str] = None, year: Optional[int] = None,  # noqa: A002
                limit: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/bowling``: every bowling spell, newest first. Plan: Free, as a
        sample."""
        return self._get("/v1/players/{player}/bowling", player=player, format=format, year=year, limit=limit,
                         page=page, cursor=cursor)


class Teams(_Resource[R]):
    """Teams, their matches and head to head."""

    def list(self, *, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/teams``: every team, international or club, by most matches. Plan: Free."""
        return self._get("/v1/teams", page=page, cursor=cursor)

    def get(self, team: str) -> R:
        """``GET /v1/teams/{team}``: a team's record by format, main competitions and most-capped players.
        Plan: Free."""
        return self._get("/v1/teams/{team}", team=team)

    def matches(self, team: str, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,  # noqa: A002
                date: Optional[Day] = None, year: Optional[int] = None, month: Optional[int] = None,
                format: Optional[str] = None, gender: Optional[str] = None, limit: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/teams/{team}/matches``: a team's matches, newest first. Plan: Free, for the last 30
        days."""
        return self._get("/v1/teams/{team}/matches", team=team, date_from=date_from, date_to=date_to, date=date,
                         year=year, month=month, format=format, gender=gender, limit=limit, page=page, cursor=cursor)

    def head_to_head(self, team: str, other: str) -> R:
        """``GET /v1/teams/{team}/head-to-head/{other}``: two teams against each other by format, with the
        last ten meetings. Plan: Archive."""
        return self._get("/v1/teams/{team}/head-to-head/{other}", team=team, other=other)


class Venues(_Resource[R]):
    """Grounds."""

    def list(self, *, offset: Optional[int] = None, all: Optional[bool] = None, limit: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/venues``: every ground, most used first. ``all=True`` gives the whole list in one slower
        answer. Plan: Free."""
        return self._get("/v1/venues", offset=offset, all=all, limit=limit, page=page, cursor=cursor)

    def get(self, venue: str) -> R:
        """``GET /v1/venues/{venue}``: a ground's matches by format, highest totals and most runs there. Plan:
        Free."""
        return self._get("/v1/venues/{venue}", venue=venue)

    def matches(self, venue: str, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,  # noqa: A002
                date: Optional[Day] = None, year: Optional[int] = None, month: Optional[int] = None,
                format: Optional[str] = None, gender: Optional[str] = None, limit: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/venues/{venue}/matches``: the matches at a ground, newest first. Plan: Free, for the last
        30 days."""
        return self._get("/v1/venues/{venue}/matches", venue=venue, date_from=date_from, date_to=date_to, date=date,
                         year=year, month=month, format=format, gender=gender, limit=limit, page=page, cursor=cursor)


class Competitions(_Resource[R]):
    """Competitions and their seasons."""

    def list(self, *, offset: Optional[int] = None, all: Optional[bool] = None, limit: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/competitions``: every competition, with its kind, gender, dates and matches. ``all=True``
        gives the whole list in one slower answer. Plan: Free."""
        return self._get("/v1/competitions", offset=offset, all=all, limit=limit, page=page, cursor=cursor)

    def get(self, competition: str) -> R:
        """``GET /v1/competitions/{competition}``: a competition's titles by team and all-time leaders. Plan:
        Free."""
        return self._get("/v1/competitions/{competition}", competition=competition)

    def seasons(self, competition: str) -> R:
        """``GET /v1/competitions/{competition}/seasons``: every season, with its champion, final, top run
        scorer and wicket taker. Plan: Free."""
        return self._get("/v1/competitions/{competition}/seasons", competition=competition)

    def season(self, competition: str, season: str) -> R:
        """``GET /v1/competitions/{competition}/seasons/{season}``: one season: every result, the table and
        the leaders. 2025/26 is written ``2025-26``. Plan: Free."""
        return self._get("/v1/competitions/{competition}/seasons/{season}", competition=competition, season=season)

    def squads(self, competition: str, season: str) -> R:
        """``GET /v1/competitions/{competition}/seasons/{season}/squads``: the players each side used in a
        season, most matches first. Plan: Free."""
        return self._get("/v1/competitions/{competition}/seasons/{season}/squads", competition=competition,
                         season=season)


class Records(_Resource[R]):
    """Record lists."""

    def list(self, type: Optional[str] = None, *, format: Optional[str] = None, gender: Optional[str] = None) -> R:
        """``GET /v1/records``: the leaders of all time. ``type`` is ``most-runs``, ``most-wickets``,
        ``highest-scores``, ``best-bowling`` or ``team-totals``. Plan: Free, as a sample."""
        return self._get("/v1/records", type=type, format=format, gender=gender)


class Analytics(_Resource[R]):
    """Figures worked out from every ball held."""

    def matchups(self, batter: str, bowler: str, *, format: Optional[str] = None, competition: Optional[str] = None,
                 season: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                 opposition: Optional[str] = None, venue: Optional[str] = None) -> R:
        """``GET /v1/analytics/matchups``: a batter against a bowler: balls, runs, dismissals, strike rate and
        average. Plan: Free as a sample, Analyst Pro in full."""
        return self._get("/v1/analytics/matchups", batter=batter, bowler=bowler, format=format,
                         competition=competition, season=season, date_from=date_from, date_to=date_to,
                         opposition=opposition, venue=venue)

    def splits(self, player: str, *, format: Optional[str] = None, competition: Optional[str] = None,  # noqa: A002
               season: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
               opposition: Optional[str] = None, venue: Optional[str] = None) -> R:
        """``GET /v1/analytics/players/{player}/splits``: a player by opponent, ground, year, innings and
        position. Plan: Analyst Pro."""
        return self._get("/v1/analytics/players/{player}/splits", player=player, format=format,
                         competition=competition, season=season, date_from=date_from, date_to=date_to,
                         opposition=opposition, venue=venue)

    def phases(self, player: str, *, format: Optional[str] = None, competition: Optional[str] = None,  # noqa: A002
               season: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
               opposition: Optional[str] = None, venue: Optional[str] = None) -> R:
        """``GET /v1/analytics/players/{player}/phases``: a player in the powerplay, middle and death overs.
        Plan: Analyst Pro."""
        return self._get("/v1/analytics/players/{player}/phases", player=player, format=format,
                         competition=competition, season=season, date_from=date_from, date_to=date_to,
                         opposition=opposition, venue=venue)

    def dismissals(self, player: str, *, format: Optional[str] = None, competition: Optional[str] = None,
                   season: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                   opposition: Optional[str] = None, venue: Optional[str] = None) -> R:
        """``GET /v1/analytics/players/{player}/dismissals``: how a player gets out: by kind, by bowler and by
        balls faced. Plan: Analyst Pro."""
        return self._get("/v1/analytics/players/{player}/dismissals", player=player, format=format,
                         competition=competition, season=season, date_from=date_from, date_to=date_to,
                         opposition=opposition, venue=venue)

    def scoring(self, player: str, *, format: Optional[str] = None, competition: Optional[str] = None,  # noqa: A002
                season: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                opposition: Optional[str] = None, venue: Optional[str] = None) -> R:
        """``GET /v1/analytics/players/{player}/scoring``: a player's share of dots, singles, twos, threes,
        fours and sixes. Plan: Analyst Pro."""
        return self._get("/v1/analytics/players/{player}/scoring", player=player, format=format,
                         competition=competition, season=season, date_from=date_from, date_to=date_to,
                         opposition=opposition, venue=venue)

    def form(self, player: str, *, format: Optional[str] = None, innings: Optional[int] = None,  # noqa: A002
             window: Optional[int] = None) -> R:
        """``GET /v1/analytics/players/{player}/form``: rolling average and strike rate over the last innings.
        ``innings`` is 5 to 100, ``window`` 2 to 20. Plan: Free as a sample, Analyst Pro in full."""
        return self._get("/v1/analytics/players/{player}/form", player=player, format=format, innings=innings,
                         window=window)

    def par_scores(self, venue: str) -> R:
        """``GET /v1/analytics/venues/{venue}/par-scores``: first-innings totals at a ground by format and
        year, and batting first against chasing. Plan: Analyst Pro."""
        return self._get("/v1/analytics/venues/{venue}/par-scores", venue=venue)

    def toss(self, venue: str) -> R:
        """``GET /v1/analytics/venues/{venue}/toss``: what toss winners choose at a ground, and how often they
        win. Plan: Analyst Pro."""
        return self._get("/v1/analytics/venues/{venue}/toss", venue=venue)

    def team_phases(self, team: str, *, format: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/analytics/teams/{team}/phases``: a team's run rate and wickets by phase, year by year.
        Plan: Analyst Pro."""
        return self._get("/v1/analytics/teams/{team}/phases", team=team, format=format)

    def trends(self, competition: str) -> R:
        """``GET /v1/analytics/competitions/{competition}/trends``: a competition season by season:
        first-innings average, run rate, boundaries and chases won. Plan: Analyst Pro."""
        return self._get("/v1/analytics/competitions/{competition}/trends", competition=competition)

    def chases(self, *, format: Optional[str] = None, gender: Optional[str] = None, competition: Optional[str] = None,
               venue: Optional[str] = None) -> R:
        """``GET /v1/analytics/chases``: how often each size of target is chased down. Plan: Analyst Pro."""
        return self._get("/v1/analytics/chases", format=format, gender=gender, competition=competition, venue=venue)

    def worm(self, match: str) -> R:
        """``GET /v1/analytics/matches/{match}/worm``: runs and wickets for each over, with running totals,
        for worm and Manhattan charts. Plan: Free as a sample, Analyst Pro in full."""
        return self._get("/v1/analytics/matches/{match}/worm", match=match)

    def win_probability(self, match: str) -> R:
        """``GET /v1/analytics/matches/{match}/win-probability``: how likely the batting side was to win after
        each over of a one-day or T20 match. Plan: Free as a sample, Analyst Pro in full."""
        return self._get("/v1/analytics/matches/{match}/win-probability", match=match)

    def upsets(self, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *, date: Optional[Day] = None,
               year: Optional[int] = None, format: Optional[str] = None, gender: Optional[str] = None,
               team: Optional[str] = None, competition: Optional[str] = None, min_size: Optional[int] = None,
               chance_from: Optional[str] = None, outcome: Optional[str] = None, sort: Optional[str] = None,
               limit: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/upsets``: results the API's own ratings did not expect, each with the reasons. Plan:
        Analyst Pro."""
        return self._get("/v1/upsets", date_from=date_from, date_to=date_to, date=date, year=year, format=format,
                         gender=gender, team=team, competition=competition, min_size=min_size,
                         chance_from=chance_from, outcome=outcome, sort=sort, limit=limit, page=page, cursor=cursor)


class Fantasy(_Resource[R]):
    """Fantasy points, by the API's own rules or by yours."""

    def rules(self) -> R:
        """``GET /v1/fantasy/rules``: what each run, wicket and catch is worth by default. Plan: Free."""
        return self._get("/v1/fantasy/rules")

    def points(self, match: str, *, rules: Optional[Mapping[str, Any]] = None) -> R:
        """``GET /v1/fantasy/matches/{match}/points``: every player's points in a match, item by item.
        ``rules`` is a dict over the defaults, such as ``{"wkt": 30}``. Plan: Free, for the last 30 days."""
        return self._get("/v1/fantasy/matches/{match}/points", match=match, rules=rules)

    def best_xi(self, match: str, *, rules: Optional[Mapping[str, Any]] = None) -> R:
        """``GET /v1/fantasy/matches/{match}/best-xi``: the highest-scoring eleven of a match, in hindsight.
        Plan: Free, for the last 30 days."""
        return self._get("/v1/fantasy/matches/{match}/best-xi", match=match, rules=rules)

    def rankings(self, family: Optional[str] = None, *, gender: Optional[str] = None, role: Optional[str] = None,
                 team: Optional[str] = None, competition: Optional[str] = None,
                 min_opposition: Optional[int] = None) -> R:
        """``GET /v1/fantasy/rankings``: active players by average fantasy points, weighted by the opposition.
        ``family`` is ``t20``, ``oneday`` or ``long``. Plan: Free as a sample, Analyst Pro in full."""
        return self._get("/v1/fantasy/rankings", family=family, gender=gender, role=role, team=team,
                         competition=competition, min_opposition=min_opposition)

    def form(self, player: str) -> R:
        """``GET /v1/fantasy/players/{player}/form``: a player's fantasy record in each format, with the last
        ten matches. Plan: Free, for the last 30 days."""
        return self._get("/v1/fantasy/players/{player}/form", player=player)

    def splits(self, player: str, *, family: Optional[str] = None, min_matches: Optional[int] = None) -> R:
        """``GET /v1/fantasy/players/{player}/splits``: a player's fantasy points by ground, opponent and
        year. Plan: Free as a sample, Analyst Pro in full."""
        return self._get("/v1/fantasy/players/{player}/splits", player=player, family=family, min_matches=min_matches)

    def live_points(self, match: str, *, rules: Optional[Mapping[str, Any]] = None) -> R:
        """``GET /v1/fantasy/live/{match}/points``: the points so far in a match in play. Plan: Analyst
        Pro."""
        return self._get("/v1/fantasy/live/{match}/points", match=match, rules=rules)


class Database(_Resource[R]):
    """Search, and what is held."""

    def search(self, q: str) -> R:
        """``GET /v1/search``: players, teams, grounds and competitions by at least 2 letters of a name. Plan:
        Free."""
        return self._get("/v1/search", q=q)

    def status(self) -> R:
        """``GET /v1/status``: when the data was last updated, and how much is held. Plan: Free."""
        return self._get("/v1/status")


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, calls used today, the limits and when they reset. Not counted as a
        call. Plan: Free."""
        return self._get("/v1/usage")
