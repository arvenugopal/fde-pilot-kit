"""Case 6: compound assistant. All inputs are invented."""
from stats_tools import zero_fail_limit


def index_gb(reports: int) -> tuple[int, float]:
    chunks = reports * 30 * 2
    return chunks, chunks * 1_024 * 4 / 1e9


def results() -> dict[str, float]:
    all_chunks, all_gb = index_gb(400_000)
    few_chunks, few_gb = index_gb(3_000)
    return {
        "question_sum": 0.55 + 0.25 + 0.15 + 0.05,
        "restricted": 2_400_000 * 0.12,
        "all_chunks": all_chunks, "all_gb": all_gb,
        "few_chunks": few_chunks, "few_gb": few_gb,
        "search_hours": 600 * 5, "saved_hours": 600 * 5 / 3,
        "leak_limit": zero_fail_limit(400),
    }


if __name__ == "__main__":
    for name, value in results().items():
        print(f"{name}: {value:,.4f}")
