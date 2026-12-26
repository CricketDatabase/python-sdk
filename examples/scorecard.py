"""A match's full scorecard. The free key reads the last 30 days.

Run: CRICKET_API_KEY=... python examples/scorecard.py 2026-09-17-sri-lanka-v-england
"""

import sys

from cricketdatabase import APIError, Client

with Client() as cricket:
    match = sys.argv[1] if len(sys.argv) > 1 else cricket.matches.list(coverage="full", limit=1)[0]["match"]
    try:
        card = cricket.matches.scorecard(match)
    except APIError as e:
        sys.exit(str(e))
    print(f"{match}: {card['result']}")
    for i in card["innings"]:
        print(f"\n{i['name']}  {i['runs']}/{i['wickets']} in {i['overs']} overs")
        for b in i["batting"]:
            print(f"  {b['name']:<22} {b['dismissal'] or '':<38} {b['runs']!s:>4} ({b['balls']})")
        print(f"  Extras {i['extras']} ({i['extras_detail']})")
        for b in i["bowling"]:
            print(f"  {b['name']:<22} {b['overs']:>5} - {b['maidens']} - {b['runs']} - {b['wickets']}")
