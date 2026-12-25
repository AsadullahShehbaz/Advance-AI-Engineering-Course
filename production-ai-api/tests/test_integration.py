import time

import httpx

BASE_URL = "http://localhost:8000"

RATE_LIMIT = 5
RATE_WINDOW = 30

class APIIntegrationSuite:

    def __init__(self):
        self.client = httpx.Client(
            base_url=BASE_URL,
            timeout=60
        )

    def check_health(self) -> dict:
        response = self.client.get("/health")

        return {
            "name": "Health check",
            "detail": f"status={response.status_code}",
            "passed": response.status_code == 200
            and response.json()["status"] == "healthy",
        }

    def check_chat_answers(self) -> dict:
        response = self.client.post(
            "/chat",
            json={
                "message": "What is 2 + 2? Answer briefly.",
                "thread_id":"221220"
            }
        )

        answer = (
            response.json().get("response", "").lower()
            if response.is_success
            else ""
        )

        return {
            "name": "Chat returns a correct answer",
            "detail": (
                f"status={response.status_code}, "
                f"answer={answer[:40]!r}"
            ),
            "passed": response.status_code == 200
            and ("4" in answer or "four" in answer),
        }

    def check_cache_is_faster(self) -> dict:
        message = {
            "message": "What is Python? Answer in one sentence.","thread_id":"221220"
        }

        first = self.client.post("/chat", json=message)
        second = self.client.post("/chat", json=message)

        passed = (
            first.status_code == 200
            and second.status_code == 200
            and second.json()["cached"] is True
        )

        return {
            "name": "Second identical question comes from cache",
            "detail": f"cached={second.json().get('cached')}",
            "passed": passed,
        }

    def check_rate_limit(self) -> dict:

        print(
            f"\nWaiting {RATE_WINDOW}s "
            "for a fresh rate-limit window..."
        )

        time.sleep(RATE_WINDOW)

        codes = [
            self.client.post(
                "/chat",
                json={"message": f"Rate limit test {i}"}
            ).status_code
            for i in range(RATE_LIMIT + 2)
        ]

        allowed_part = codes[:RATE_LIMIT]
        blocked_part = codes[RATE_LIMIT:]

        passed = (
            429 not in allowed_part
            and all(code == 429 for code in blocked_part)
        )

        return {
            "name": f"Rate limit blocks request #{RATE_LIMIT + 1}",
            "detail": f"status codes={codes}",
            "passed": passed,
        }

    
    def run_tests(self) -> list[dict]:

        # The rate-limit test must run last.
        return [
            self.check_health(),
            self.check_chat_answers(),
            # self.check_injection_blocked(),
            self.check_cache_is_faster(),
            self.check_rate_limit(),
        ]


def main():
    suite = APIIntegrationSuite()

    results = suite.run_tests()

    passed = sum(r["passed"] for r in results)

    print("\nAPI Integration Test Results")
    print("-" * 40)

    for result in results:
        status = (
            "PASSED" if result["passed"] else "FAILED"
        )

        print(f"\n{status}: {result['name']}")
        print(f"Detail: {result['detail']}")

    print("\nSummary:")
    print(f"Passed: {passed}/{len(results)}")
    print(f"Failed: {len(results) - passed}/{len(results)}")

if __name__ == "__main__":
    main()