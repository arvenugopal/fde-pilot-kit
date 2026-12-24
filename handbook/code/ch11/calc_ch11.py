"""Checks every number that chapter 11 states in the text."""
from entity_resolution import name_similarity

# Full load over an API
requests = 2_000_000 / 200
print("requests:", requests)
assert requests == 10_000
print("one after the other, 0.3 s each:", requests * 0.3 / 60, "min")
assert requests * 0.3 / 60 == 50
print("limit of 100 requests a minute:", requests / 100, "min")
assert requests / 100 == 100

# Retry waits before the event is dead: 60 + 120 + 240 + 480 seconds
waits = [30 * 2 ** n for n in range(1, 5)]
print("waits:", waits, "sum:", sum(waits) / 60, "min")
assert waits == [60, 120, 240, 480] and sum(waits) == 15 * 60

# Entity resolution by hand
name = 2 * 14 / (16 + 15)
print("name:", round(name, 2), "score:", round(0.6 * name + 0.2, 2))
assert name == name_similarity("Nordwind Energie AG",
                               "Nordwind Energy AG")
assert (round(name, 2), round(0.6 * name + 0.2, 2)) == (0.90, 0.74)
print("pairs without blocking:", 50_000 * 40_000)
assert 50_000 * 40_000 == 2_000_000_000

# The full case: 1,500 questions a day, 6 minutes each, then 1 minute
before, after = 1500 * 6 / 60, 1500 * 1 / 60
print("hours a day before, after, saved:", before, after, before - after)
assert (before, after, before - after) == (150, 25, 125)
print("test set of 200, 98% right -> wrong answers allowed:",
      round(200 * 0.02))
assert round(200 * 0.02) == 4
