"""Case 3: serving a large model. Replica speed is an assumption."""
import math

from calc_tools import in_progress, show


def results() -> dict[str, float]:
    rate, tok_in, tok_out = 400, 1_500, 300
    out_need, in_need = rate * tok_out, rate * tok_in
    by_out, by_in = out_need / 6_000, in_need / 60_000
    replicas = math.ceil((by_out + by_in) / 0.7)
    seconds = 0.5 + tok_out / 40
    open_now = in_progress(rate, seconds)
    kv_token = 2 * 80 * 8 * 128 * 2          # key+value, layers, heads, dim
    free_gb = 8 * 80 * 0.9 - 70 * 2
    normal_gb = (tok_in + tok_out) * kv_token / 1e9
    hour = replicas * 8 * 3
    per_request = hour / (rate * 3_600)
    return {
        "output_tokens_per_s": out_need, "input_tokens_per_s": in_need,
        "replicas_output": by_out, "replicas_input": by_in,
        "replicas": replicas,
        "seconds_per_request": seconds, "open_streams": open_now,
        "open_per_replica": open_now / replicas,
        "kv_mb_per_token": kv_token / 1e6,
        "free_gb": free_gb, "normal_gb": normal_gb,
        "fit_normal": free_gb / normal_gb,
        "long_gb": 100_000 * kv_token / 1e9,
        "fit_long": free_gb / (100_000 * kv_token / 1e9),
        "long_vs_normal": 100_000 / (tok_in + tok_out),
        "kv_now_gb": open_now / replicas * normal_gb,
        "long_prompt_read_s": 100_000 / 60_000,
        "wheel_steps": 2_000 * 100_000 / 2_000,
        "max_queue_2s": 2 * rate,
        "load_weights_s": 140 / 2,
        "cost_hour": hour, "cost_request_peak": per_request,
        "cost_request_40": per_request / 0.4,
    }


if __name__ == "__main__":
    show(results())
