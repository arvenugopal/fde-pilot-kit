"""Checks the numbers in Chapter 6."""
WORDS_PER_MTOK = 555_000        # Claude docs: 1M tokens ~ 555K words

pages, words_per_page = 2_000, 400
words = pages * words_per_page
tokens = words / WORDS_PER_MTOK * 1_000_000
print(f"2,000 pages: {words:,} words, about {tokens/1e6:.2f}M tokens")

size, overlap = 3_000, 200
parts = 1 + -(-(words - size) // (size - overlap))
print(f"parts of {size} words with overlap {overlap}: {parts}")
part_tokens = size / WORDS_PER_MTOK * 1e6
print(f"tokens per part: {part_tokens:,.0f}")
map_in = parts * (part_tokens + 150)
print(f"map input tokens: {map_in/1e6:.2f}M")
for name, price in (("small model at $0.10", 0.10), ("$2 model", 2.0)):
    print(f"  map input cost, {name}: ${map_in/1e6*price:.2f}")
print(f"overlap repeats {overlap/(size-overlap):.1%} of the text")

rows = [("Rules, tools, examples", 6_000), ("Search results", 8_000),
        ("Chat history", 10_000), ("Customer record", 1_000),
        ("Question", 200)]
total = sum(t for _, t in rows)
print(f"budget table: {total:,} input tokens")
for turns in (1, 20):
    print(f"  {turns} model calls: {total*turns:,} input tokens,"
          f" ${total*turns/1e6*2:.3f} at $2 per million")

net, vat, gross = 1141.00, 216.79, 1357.79
print("invoice:", round(net * 0.19, 2) == vat, round(net + vat, 2) == gross,
      "skonto price", round(gross * 0.98, 2),
      "lines", 40 * 8.90 + 25 * 31.40)
print("minutes per task:", 55 / 4)


