import asyncio
import time
import httpx

PROMPTS = [
    "What is Docker?",
    "Explain photosynthesis",
    "How do vaccines work?",
    "What is a black hole?",
    "Explain TCP vs UDP",
    "What causes inflation?",
    "How does GPS work?",
]


async def one(client, prompt):
    start = time.perf_counter()
    response = await client.post("/chat", json={"message": prompt, "thread_id": "221220"})
    return response.status_code, time.perf_counter() - start


async def main():
    async with httpx.AsyncClient(base_url="http://localhost:8000", timeout=60) as client:
        start = time.perf_counter()
        results = await asyncio.gather(*[one(client, p) for p in PROMPTS])

        for code, latency in results:
            print(f"{code} | {latency:.2f}s")

        allowed = sum(1 for code, _ in results if code == 200)
        blocked = sum(1 for code, _ in results if code == 429)
        print(f"\nAllowed: {allowed} | Blocked (429): {blocked}")
        print(f"Total time: {time.perf_counter() - start:.2f}s")


asyncio.run(main())