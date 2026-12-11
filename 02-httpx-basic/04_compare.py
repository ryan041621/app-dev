import asyncio
import time
import httpx

URLS = [
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/1",
]


def run_sync():
    start = time.time()
    with httpx.Client(timeout=30.0) as client:
        codes = [client.get(url).status_code for url in URLS]
    return codes, time.time() - start


async def run_async():
    start = time.time()
    async with httpx.AsyncClient(timeout=30.0) as client:
        responses = await asyncio.gather(*(client.get(url) for url in URLS))
    return [r.status_code for r in responses], time.time() - start


codes, seconds = run_sync()
print(f"동기   {codes}  {seconds:.2f}초")

codes, seconds = asyncio.run(run_async())
print(f"비동기 {codes}  {seconds:.2f}초")