"""Numbers used in the method part of Chapter 23."""
PLAN_60 = {"restate": 2, "ask": 10, "data": 8, "break_order": 8,
           "build": 17, "proof": 7, "risks": 5, "summary": 3}
PLAN_45 = {"restate": 2, "ask": 7, "data": 6, "break_order": 6,
           "build": 13, "proof": 5, "risks": 3, "summary": 3}


def results() -> dict[str, float]:
    mails, minutes, hours_month = 400_000, 2, 130
    hours = mails * minutes / 60
    tokens = mails * 1_500
    return {
        "plan60": sum(PLAN_60.values()),
        "plan45": sum(PLAN_45.values()),
        "per_second_1m_day": 1_000_000 / 86_400,
        "hours_month_from_1600": 1_600 / 12,
        "tokens_page_low": 500 / 0.75,
        "tokens_page_high": 500 / 0.555,
        "mail_hours": hours,
        "mail_people": hours / hours_month,
        "mail_people_60pct": 0.6 * hours / hours_month,
        "mail_tokens_m": tokens / 1e6,
        "mail_cost_at_1_per_m": tokens / 1e6 * 1.0,
        "in_progress": 30 * 1.5,
    }


if __name__ == "__main__":
    for name, value in results().items():
        print(f"{name}: {value:,.2f}")
