from breaker import CircuitBreaker
from fallback import SORRY, Route, answer
from retry import RetryableError, RetryPolicy


class FakeTime:
    now = 0.0

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds

FAST = RetryPolicy(max_attempts=2, base_s=0.001, deadline_s=5)


class FakeModel:
    def __init__(self, text=None):
        self.text, self.calls = text, 0

    def __call__(self, question, timeout_s):
        self.calls += 1
        if self.text is None:
            raise RetryableError("529 overloaded")
        return self.text


def route(name, model):
    return Route(name, model, CircuitBreaker(max_failures=4), FAST)


def test_primary_is_used_when_it_works():
    main, backup = FakeModel("A"), FakeModel("B")
    routes = [route("main", main), route("backup", backup)]
    assert answer("hi", routes) == ("main", "A")
    assert backup.calls == 0


def test_fallback_and_open_circuit():
    main, backup = FakeModel(None), FakeModel("B")
    routes = [route("main", main), route("backup", backup)]
    for _ in range(10):
        assert answer("hi", routes) == ("backup", "B")
    assert main.calls == 4  # the breaker stopped the other 16 calls


def test_everything_is_down():
    routes = [route("main", FakeModel()), route("backup", FakeModel())]
    assert answer("hi", routes) == ("none", SORRY)
    assert answer("hi", []) == ("none", SORRY)


def slow_routes(fake, *policies):
    def slow(question, timeout_s):
        fake.now += timeout_s
        raise RetryableError("timeout")
    return [Route(str(number), slow, CircuitBreaker(), policy)
            for number, policy in enumerate(policies)]


def test_all_routes_share_one_deadline():
    fake = FakeTime()
    routes = slow_routes(fake, RetryPolicy(), RetryPolicy(), RetryPolicy())
    result = answer("hi", routes, 25, fake.clock, fake.sleep)
    assert result == ("none", SORRY)
    assert fake.now <= 25


def test_second_model_gets_a_real_chance():
    fake = FakeTime()
    short = RetryPolicy(max_attempts=2, attempt_timeout_s=6, deadline_s=13)
    seen = []

    def backup(question, timeout_s):
        seen.append(timeout_s)
        return "B"
    routes = slow_routes(fake, short) + [route("backup", backup)]
    result = answer("hi", routes, 25, fake.clock, fake.sleep)
    assert result == ("backup", "B") and seen[0] > 4.99
