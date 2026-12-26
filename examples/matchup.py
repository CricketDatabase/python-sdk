"""How a batter has done against a bowler. The free key gives a sample.

Run: CRICKET_API_KEY=... python examples/matchup.py je-root pj-cummins
"""

import sys

from cricketdatabase import APIError, Client

batter, bowler = sys.argv[1:3] if len(sys.argv) > 2 else ("je-root", "pj-cummins")
with Client() as cricket:
    try:
        m = cricket.analytics.matchups(batter, bowler)
    except APIError as e:
        sys.exit(str(e))
    print(f"{m['batter']['name']} against {m['bowler']['name']}")
    print(f"{m['runs']} runs from {m['balls']} balls, out {m['dismissals']} times, average {m['average']}, strike rate {m['strike_rate']}")
