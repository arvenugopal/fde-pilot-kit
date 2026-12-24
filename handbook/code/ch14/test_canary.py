from collections import Counter

import pytest

from canary import Release, bucket, choose


def plan(canary_share):
    return [Release("canary", "v8", "model-b", canary_share),
            Release("stable", "v7", "model-a", 10_000 - canary_share)]


USERS = [f"user-{number}" for number in range(50_000)]


def test_same_user_same_answer():
    names = {choose("lena@example.com", plan(500), "triage").name
             for _ in range(100)}
    assert len(names) == 1


def test_share_is_close():
    count = Counter(choose(u, plan(500), "triage").name for u in USERS)
    assert 0.045 < count["canary"] / len(USERS) < 0.055


def test_growing_keeps_old_canary_users():
    small = {u for u in USERS if choose(u, plan(500), "s").name == "canary"}
    large = {u for u in USERS if choose(u, plan(2000), "s").name == "canary"}
    assert small < large


def test_rollback_and_full_rollout():
    assert {choose(u, plan(0), "s").name for u in USERS} == {"stable"}
    assert {choose(u, plan(10_000), "s").name for u in USERS} == {"canary"}


def test_two_experiments_are_independent():
    first = {u for u in USERS if bucket(u, "exp-1") < 5000}
    both = [u for u in first if bucket(u, "exp-2") < 5000]
    assert 0.48 < len(both) / len(first) < 0.52


def test_known_value_does_not_change_between_versions():
    # A change here would move real users to another release.
    assert [bucket(u, "triage") for u in ("user-1", "Zoë", "李")] == KNOWN


KNOWN = [1795, 913, 5005]


@pytest.mark.parametrize("shares", [(500, 9000), (-1, 10_001), ()])
def test_bad_plans(shares):
    releases = [Release(str(s), "v", "m", s) for s in shares]
    with pytest.raises(ValueError):
        choose("user-1", releases, "s")


def test_empty_user():
    with pytest.raises(ValueError):
        choose("", plan(500), "s")
