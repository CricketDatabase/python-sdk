"""The latest cricket results, competition by competition. Works on the free key.

Run: CRICKET_API_KEY=... python examples/quickstart.py
"""

from cricketdatabase import Client

with Client() as cricket:
    by_competition = {}
    for m in cricket.matches.yesterday().items():
        by_competition.setdefault(m["competition"] or m["format"], []).append(m)
    for name, matches in by_competition.items():
        print(name)
        for m in matches:
            print("  " + ", ".join(f"{t['name']} {t['score'] or ''}".strip() for t in m["teams"]) + f". {m['result']}")
