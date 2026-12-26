"""Every match in play, printed as its score changes. Needs the Match Week or Pro plan.

Run: CRICKET_API_KEY=... python examples/live_scores_async.py
"""

import asyncio

from cricketdatabase import AsyncClient


async def main() -> None:
    seen = {}
    async with AsyncClient() as cricket:
        while True:
            for m in (await cricket.live.list())["results"]:
                score = ", ".join(f"{t['name']} {t['score'] or 'yet to bat'}" for t in m["teams"])
                if seen.get(m["match"]) != score:
                    seen[m["match"]] = score
                    print(f"{score}. {m['status']}")
            await asyncio.sleep(60)          # the scores are read every minute


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
