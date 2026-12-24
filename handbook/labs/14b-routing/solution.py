"""Token cost maths, an answer cache, a router and a cascade.

    python3 handbook/labs/14b-routing/solution.py

All prices below are INVENTED EXAMPLES, in US dollars per million
tokens. They are round numbers to make the maths easy. Check the real
pricing page of your provider before you quote anything.
"""
from collections import OrderedDict

# Invented example models. quality = share of our test set passed.
MODELS = [
    {"name": "small", "quality": 0.78, "latency_ms": 400,
     "price_in": 0.10, "price_out": 0.40},
    {"name": "medium", "quality": 0.88, "latency_ms": 900,
     "price_in": 1.00, "price_out": 4.00},
    {"name": "large", "quality": 0.94, "latency_ms": 2500,
     "price_in": 5.00, "price_out": 20.00},
]


# [region cost]
def cost_per_request(in_tokens, out_tokens, price_in_per_m,
                     price_out_per_m):
    """Dollars for one request. Prices are per million tokens."""
    return (in_tokens * price_in_per_m
            + out_tokens * price_out_per_m) / 1_000_000


def monthly_cost(requests_per_day, in_tokens, out_tokens,
                 price_in_per_m, price_out_per_m, days=30,
                 cached_in_tokens=0, cache_read_factor=0.1,
                 answer_cache_hit_rate=0.0):
    """Dollars per month.

    cached_in_tokens: input tokens read from the provider's prompt
    cache, billed at cache_read_factor x the input price.
    answer_cache_hit_rate: share of requests answered from our own
    cache, which cost nothing at the provider.
    """
    fresh_in = in_tokens - cached_in_tokens
    one = (cost_per_request(fresh_in, out_tokens, price_in_per_m,
                            price_out_per_m)
           + cost_per_request(cached_in_tokens, 0,
                              price_in_per_m * cache_read_factor, 0))
    calls = requests_per_day * days * (1 - answer_cache_hit_rate)
    return one * calls
# [end cost]


# [region cache]
class LRUCache:
    """Keep the most recently used answers. Evict the oldest."""

    def __init__(self, capacity):
        self.capacity = capacity
        self.data = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key):
        if key not in self.data:
            self.misses += 1
            return None
        self.data.move_to_end(key)
        self.hits += 1
        return self.data[key]

    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)


def cache_key(model, prompt_version, access_scope, question):
    """Everything that changes the answer must be in the key."""
    q = " ".join(question.lower().split())
    return (model, prompt_version, access_scope, q)
# [end cache]


# [region route]
def route(request, models, budget):
    """Pick the cheapest model that meets quality, latency and budget.

    request: needs_quality, max_latency_ms, in_tokens, out_tokens.
    budget: the most this one request may cost, in dollars.
    Returns the model dict, or None when nothing fits.
    """
    fits = []
    for m in models:
        cost = cost_per_request(request["in_tokens"],
                                request["out_tokens"],
                                m["price_in"], m["price_out"])
        if (m["quality"] >= request["needs_quality"]
                and m["latency_ms"] <= request["max_latency_ms"]
                and cost <= budget):
            fits.append((cost, m["name"], m))
    if not fits:
        return None
    return min(fits, key=lambda f: (f[0], f[1]))[2]
# [end route]


# [region cascade]
class FakeModel:
    """Answers with a fixed confidence for each kind of question."""

    def __init__(self, name, cost, confidence):
        self.name = name
        self.cost = cost
        self.confidence = confidence  # dict: kind -> confidence

    def __call__(self, question):
        kind = "hard" if "contract" in question.lower() else "easy"
        return f"{self.name} answer", self.confidence[kind]


def cascade(question, models, confidence_threshold):
    """Try models from cheap to expensive. Stop at the first one that
    is confident enough. The last model always answers."""
    tried, spent = [], 0.0
    for i, model in enumerate(models):
        answer, conf = model(question)
        tried.append(model.name)
        spent += model.cost
        last = i == len(models) - 1
        if conf >= confidence_threshold or last:
            return {"answer": answer, "model": model.name,
                    "confidence": conf, "tried": tried,
                    "cost": round(spent, 6)}
# [end cascade]


def main():
    one = cost_per_request(3000, 400, 1.00, 4.00)
    print(f"One request, medium model: ${one:.4f}")
    print(f"Per 1,000 requests: ${one * 1000:.2f}")
    base = monthly_cost(20_000, 3000, 400, 1.00, 4.00)
    cached = monthly_cost(20_000, 3000, 400, 1.00, 4.00,
                          cached_in_tokens=2500)
    both = monthly_cost(20_000, 3000, 400, 1.00, 4.00,
                        cached_in_tokens=2500,
                        answer_cache_hit_rate=0.15)
    print(f"Month, 20,000 requests a day: ${base:,.0f}")
    print(f"  with 2,500 tokens from the prompt cache: ${cached:,.0f}")
    print(f"  plus 15% answered from our own cache: ${both:,.0f}")

    print("\nRouting (budget $0.03 per request):")
    asks = [
        ("FAQ, fast", 0.75, 1000),
        ("Email draft", 0.85, 3000),
        ("Contract check", 0.92, 5000),
        ("Contract check, live chat", 0.92, 1500),
    ]
    for label, quality, latency in asks:
        req = {"needs_quality": quality, "max_latency_ms": latency,
               "in_tokens": 3000, "out_tokens": 400}
        pick = route(req, MODELS, budget=0.03)
        print(f"  {label:<26} -> {pick['name'] if pick else 'none'}")

    small = FakeModel("small", 0.0005, {"easy": 0.91, "hard": 0.55})
    large = FakeModel("large", 0.0230, {"easy": 0.97, "hard": 0.90})
    print("\nCascade (threshold 0.8):")
    total = 0.0
    questions = ["Opening hours?"] * 8 + ["Check this contract"] * 2
    for q in questions:
        total += cascade(q, [small, large], 0.8)["cost"]
    for q in ("Opening hours?", "Check this contract"):
        r = cascade(q, [small, large], 0.8)
        print(f"  {q:<20} -> {r['model']}, tried {r['tried']}, "
              f"${r['cost']:.4f}")
    print(f"  10 questions: ${total:.4f} with the cascade, "
          f"${large.cost * 10:.4f} with large only")

    cache = LRUCache(capacity=2)
    for q in ["Opening hours?", "opening  HOURS?", "Returns?",
              "Repairs?", "Opening hours?"]:
        key = cache_key("medium", "v1.2.0", "public", q)
        if cache.get(key) is None:
            cache.put(key, "answer")
    print(f"\nCache: {cache.hits} hits, {cache.misses} misses")


if __name__ == "__main__":
    main()
