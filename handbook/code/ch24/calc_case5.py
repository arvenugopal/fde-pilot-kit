"""Case 5: 12 retail sources. All inputs are invented."""
import math

from calc_tools import show


def results() -> dict[str, float]:
    shops, receipts, lines = 900, 1_800, 8
    sales = shops * receipts * lines
    series = shops * 12_000
    # very uneven demand: item k sells in proportion to 1/k (Zipf)
    weights = [1 / k for k in range(1, 12_001)]
    per_shop = receipts * lines / sum(weights)
    zipf = sum(1 - math.exp(-per_shop * w) for w in weights) / 12_000
    sold = 0.30
    return {
        "sales_lines_m": sales / 1e6,
        "gb_day": sales * 200 / 1e9,
        "tb_year": sales * 200 * 365 / 1e12,
        "share_with_sale_zipf": zipf,
        "share_with_sale_even": 1 - math.exp(-receipts * lines / 12_000),
        "series_m": series / 1e6,
        "full_table_bn_3y": series * 365 * 3 / 1e9,
        "nonzero_rows_bn_3y": series * sold * 365 * 3 / 1e9,
        "forecast_rows_m": series * 28 / 1e6,
        "late_shops": shops * 0.02,
        "wape_example": (10 + 5 + 15) / (100 + 20 + 80),
    }


if __name__ == "__main__":
    show(results())
