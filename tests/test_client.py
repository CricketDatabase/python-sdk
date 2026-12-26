from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import httpx
import pytest

import cricketdatabase
from cricketdatabase import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    CricketAPIError,
    UpgradeRequiredError,
    ValidationError,
)


def test_sends_the_key_as_a_bearer_token_and_never_in_the_address(cricket, q):
    q.page({})
    cricket.account.usage()
    r = q.requests[0]
    assert r.headers["Authorization"] == "Bearer key_test"
    assert str(r.url) == "https://api.cricketdatabase.com/v1/usage"
    assert "key_test" not in repr(cricket)


def test_a_missing_key_is_refused_before_any_call(monkeypatch):
    monkeypatch.delenv("CRICKET_API_KEY", raising=False)
    for key in (None, "", "  "):
        with pytest.raises(CricketAPIError, match="free key"):
            cricketdatabase.Client(key)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("CRICKET_API_KEY", " key_env ")
    assert cricketdatabase.Client()._headers["Authorization"] == "Bearer key_env"


def test_values_are_sent_as_the_api_reads_them(cricket, q):
    q.page([])
    late = datetime(2026, 12, 21, 1, 0, tzinfo=timezone(timedelta(hours=7)))
    cricket.matches.list(date(2026, 12, 1), late, limit=10)
    assert q.query() == {"from": "2026-12-01", "to": "2026-12-20", "limit": "10"}
    q.page([])
    cricket.fantasy.points("m-1", rules={"wkt": 30, "catch": 10})
    assert (q.path(), q.query()) == ("/v1/fantasy/matches/m-1/points", {"rules": '{"wkt":30,"catch":10}'})
    q.page([])
    cricket.venues.list(all=True)
    assert q.query() == {"all": "true"}


def test_ids_are_escaped_and_required(cricket, q):
    q.page({})
    cricket.players.get("a/b c?")
    assert q.path() == "/v1/players/a%2Fb%20c%3F"
    with pytest.raises(ValueError, match="player is required"):
        cricket.players.get("")


def test_an_answer_behaves_like_its_data(cricket, q):
    q.json(200, {"data": {"name": "JE Root", "record": None}, "meta": {"plan": "Free"}},
           {"x-ratelimit-limit": "10", "x-ratelimit-remaining": "9", "x-ratelimit-reset": "12", "x-quota-remaining": "49"})
    p = cricket.players.get("je-root")
    assert p["name"] == "JE Root" and p.get("umpire", "-") == "-" and "name" in p
    assert p.rate_limit == cricketdatabase.RateLimit(10, 9, 12, 49) == cricket.last_rate_limit
    assert p.to_dict()["meta"] == {"plan": "Free"}
    assert list(p.items()) == []


def test_an_empty_meta_comes_as_a_list_and_is_read_as_nothing(cricket, q):
    q.json(200, {"data": {"id": "mt_1"}, "meta": []})
    m = cricket.matches.get("m-1")
    assert m.meta == {} and not m.has_more
    assert m.rate_limit == cricketdatabase.RateLimit(None, None, None, None)


def test_items_walk_every_page_with_the_same_filters(cricket, q):
    q.page([1, 2], next_cursor="c_2")
    q.page([3], next_cursor=None)
    assert list(cricket.matches.list(gender="female").items()) == [1, 2, 3]
    assert q.query() == {"gender": "female", "cursor": "c_2"}


def test_a_page_number_is_dropped_once_a_cursor_takes_over(cricket, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(cricket.players.list("root", page=3).items()) == [1, 2]
    assert q.query() == {"q": "root", "cursor": "c_2"}


def test_a_path_keeps_its_ids_on_the_next_page(cricket, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(cricket.teams.matches("england").items()) == [1, 2]
    assert (q.path(), q.query()) == ("/v1/teams/england/matches", {"cursor": "c_2"})


def test_items_stop_at_max_without_fetching_more(cricket, q):
    q.page([1, 2, 3], next_cursor="c_2")
    assert list(cricket.matches.yesterday().items(max=3)) == [1, 2, 3]
    assert list(cricketdatabase.Response([1], {}, httpx.Response(200)).items(max=0)) == []
    assert len(q.requests) == 1


def test_a_list_that_only_counts_its_pages_is_walked_by_number(cricket, q):
    q.page([1], page=1, total_pages=2, next_page=2)
    q.page([2], page=2, total_pages=2, next_page=None)
    assert list(cricket.venues.list().items()) == [1, 2]
    assert q.query() == {"page": "2"}


def test_the_last_page_ends_the_walk_whatever_the_page_numbers_say(cricket, q):
    q.page([1], next_cursor=None, page=1, next_page=2)
    assert list(cricket.matches.yesterday().items()) == [1] and len(q.requests) == 1


def test_rows_beside_other_details_are_found(cricket, q):
    q.page({"match": "m-1", "count": 2, "players": {"je-root": "JE Root"}, "deliveries": [1, 2]})
    balls = cricket.matches.deliveries("m-1")
    assert balls["players"]["je-root"] == "JE Root" and list(balls.items()) == [1, 2]
    q.page({"type": "most-runs", "data": [3]})
    assert list(cricket.records.list("most-runs").items()) == [3]


def test_a_count_named_matches_is_not_taken_for_rows(cricket, q):
    q.page({"player": "je-root", "matches": 524})
    assert list(cricket.players.get("je-root").items()) == []


def test_a_cursor_that_never_moves_cannot_loop_for_ever(cricket, q):
    for _ in range(3):
        q.page([], next_cursor="c_same")
    assert list(cricket.matches.list().items()) == []
    assert len(q.requests) == 2


@pytest.mark.parametrize("status,code,cls", [
    (400, "bad_request", ValidationError),
    (401, "unauthorized", AuthenticationError),
    (403, "upgrade_required", UpgradeRequiredError),
    (404, "not_found", NotFoundError),
    (405, "bad_request", APIError),
    (422, "unknown_parameter", ValidationError),
    (429, "quota_exceeded", QuotaExceededError),
])
def test_errors_become_exceptions_at_once(cricket, q, slept, status, code, cls):
    q.error(status, code, {"retry-after": "5"}, plan_needed="archive")
    with pytest.raises(cls) as e:
        cricket.matches.get("m-1")
    assert (type(e.value), e.value.status, e.value.code) == (cls, status, code)
    assert str(e.value) == "Said plainly." and e.value.docs.endswith("/errors")
    if isinstance(e.value, UpgradeRequiredError):
        assert e.value.plan_needed == "archive"
    assert slept == [] and len(q.requests) == 1


def test_an_error_page_that_is_not_json_is_still_an_error(cricket, q):
    q.answers = [httpx.Response(502, text="<html>") for _ in range(3)]
    with pytest.raises(ServerError):
        cricket.account.usage()
    q.answers = [httpx.Response(200, text="<html>")]
    with pytest.raises(APIError) as e:
        cricket.account.usage()
    assert e.value.code == "bad_response"


def test_the_minutes_limit_waits_as_long_as_the_api_says(cricket, q, slept):
    q.error(429, "rate_limited", {"retry-after": "7"})
    q.page([])
    cricket.matches.yesterday()
    assert slept == [7.0]


def test_a_wait_longer_than_allowed_is_raised_not_slept(cricket, q, slept):
    q.error(429, "rate_limited", {"retry-after": "3600"})
    with pytest.raises(RateLimitError) as e:
        cricket.matches.yesterday()
    assert e.value.retry_after == 3600 and slept == []


def test_server_errors_and_lost_connections_are_retried_then_raised(cricket, q, slept):
    q.error(503, "server_error")
    q.answers.append(httpx.ConnectError("reset"))
    q.page([5])
    assert cricket.matches.yesterday().data == [5] and len(slept) == 2
    q.answers = [httpx.ConnectError("down")] * 3
    with pytest.raises(ConnectionError):
        cricket.matches.yesterday()


def test_any_path_can_be_asked_for_directly(cricket, q):
    q.page({})
    cricket.get("v1/players/{player}/innings", {"player": "je-root", "year": 2026})
    assert (q.path(), q.query()) == ("/v1/players/je-root/innings", {"year": "2026"})
