"""Small data analysis: which cloud region runs out of capacity first?"""
import io
import math
import random
from datetime import datetime, timedelta

import pandas as pd

START = datetime(2026, 11, 1)
DAYS = 28


def make_csv(seed: int = 7) -> str:
    """Invented hourly data with typical export errors."""
    rnd = random.Random(seed)
    lines = []
    for region in ("eu-1", "us-1", "ap-1"):
        for h in range(DAYS * 24):
            at = START + timedelta(hours=h)
            day, hour = h / 24, at.hour
            wave = math.sin((hour - 8) / 24 * 2 * math.pi)  # top at 14 h
            if region == "eu-1":
                used, size = 100 + 1.2 * day + 20 * wave, 200
            elif region == "us-1":
                used, size = 330 + 12 * wave, 400
            else:
                used, size = 40 + 5 * wave, 100
                if hour in (2, 3):              # a nightly batch job
                    used = 93
            used += rnd.uniform(-3, 3)
            lines.append(f"{at:%Y-%m-%d %H:%M},{region},{used:.1f},{size}")
    # Errors: one day sent twice, 6 hours missing, 2 broken readings.
    again = [ln for ln in lines if ln.startswith("2026-11-10")
             and ",eu-1," in ln]
    gone = {f"2026-11-15 {h:02}:00" for h in range(6)}
    lines = [ln for ln in lines
             if not (",us-1," in ln and ln[:16] in gone)] + again
    lines = [ln.replace(ln.split(",")[2], "") if ln.startswith(
        ("2026-11-20 05:00,eu-1", "2026-11-20 06:00,eu-1")) else ln
        for ln in lines]
    return "at,region,used,capacity\n" + "\n".join(lines) + "\n"


# [region clean]
def load(csv_text: str) -> tuple[pd.DataFrame, dict[str, int]]:
    """Read, clean, and count every problem. Never clean silently."""
    raw = pd.read_csv(io.StringIO(csv_text), parse_dates=["at"])
    if raw.empty:
        raise ValueError("the file has no data rows")
    df = raw.drop_duplicates(["region", "at"])
    hours = int((df["at"].max() - df["at"].min())
                / pd.Timedelta(hours=1)) + 1
    problems = {
        "duplicate rows": len(raw) - len(df),
        "hours not in the file": hours * df["region"].nunique() - len(df),
        "empty readings": int(df["used"].isna().sum()),
        "used > capacity": int((df["used"] > df["capacity"]).sum()),
    }
    return df.dropna(subset=["used"]), problems
# [end clean]


# [region analyse]
def analyse(df: pd.DataFrame, limit: float = 0.9) -> pd.DataFrame:
    """One row per region. 'limit' is the level we must not pass."""
    df = df.assign(load=df["used"] / df["capacity"],
                   day=(df["at"] - df["at"].min()).dt.days)
    rows = []
    for region, part in df.groupby("region"):
        peak = part.groupby("day")["load"].max()       # one per day
        days = peak.index.to_numpy(dtype=float)
        dx, dy = days - days.mean(), peak - peak.mean()
        slope = (float((dx * dy).sum() / (dx * dx).sum())
                 if len(peak) >= 3 else math.nan)     # too few days
        today = float(peak.mean() + slope * (days.max() - days.mean()))
        if math.isnan(slope):
            left = math.nan
        elif today >= limit:
            left = 0.0
        elif slope > 0.001:         # below 0.1 points a day: flat
            left = (limit - today) / slope
        else:
            left = math.inf
        rows.append({
            "region": region,
            "mean_%": round(100 * part["load"].mean(), 1),
            "peak_now_%": round(100 * today, 1),
            "points_per_day": round(100 * slope, 2) + 0.0,
            "hours_over_limit": int((part["load"] > limit).sum()),
            "days_to_limit": round(left) if math.isfinite(left) else left})
    return (pd.DataFrame(rows).sort_values(["days_to_limit", "region"])
            .reset_index(drop=True))
# [end analyse]


if __name__ == "__main__":
    data, found = load(make_csv())
    for name, n in found.items():
        print(f"{n:>4}  {name}")
    print()
    print(analyse(data).to_string(index=False))
    over = data[data["used"] > 0.9 * data["capacity"]]
    print("\nHours of the day over 90%:")
    print(over.groupby(["region", over["at"].dt.hour]).size()
          .rename("days").reset_index().to_string(index=False))
