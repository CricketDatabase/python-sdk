"""A player's career by format, and their last ten innings. Works on the free key.

Run: CRICKET_API_KEY=... python examples/player_report.py root
"""

import sys

from cricketdatabase import Client

name = sys.argv[1] if len(sys.argv) > 1 else "root"
with Client() as cricket:
    found = cricket.database.search(name)["players"]
    if not found:
        sys.exit(f"No player found for {name}")
    who = found[0]["player"]
    career = cricket.players.stats(who)
    print(f"{career['name']}\n\n{'':<12} {'M':>4} {'Runs':>6} {'Avg':>6} {'SR':>6} {'100':>4} {'Wkts':>5}")
    for form, b in (career["batting"] or {}).items():
        wickets = (career["bowling"] or {}).get(form, {}).get("wickets", 0)
        print(f"{form.replace('_', ' '):<12} {b['matches']:>4} {b['runs']:>6} {b['average'] or '-'!s:>6} {b['strike_rate'] or '-'!s:>6} {b['hundreds']:>4} {wickets:>5}")
    print()
    for i in cricket.players.innings(who).items(max=10):
        print(f"{i['date']}  {i['format']:<9} v {i['opponent']:<20} {i['runs']}{'' if i['out'] else '*'} ({i['balls']})")
