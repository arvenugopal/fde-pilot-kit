"""Checks the numbers in Chapter 7."""
import math

GB = 1e9
print("== memory, vectors only")
for rows in (10_000_000, 50_000_000):
    for size in (768, 1024, 1536):
        print(f"{rows/1e6:.0f}M x {size}: float32 {rows*size*4/GB:.1f} GB,"
              f" int8 {rows*size/GB:.1f} GB, 1 bit {rows*size/8/GB:.2f} GB")
print("== per vector, 768 numbers (Faiss formulas)")
d, M = 768, 16
per = {"flat": 4*d, "IVF": 4*d+8, "HNSW M=16": 4*d + M*2*4,
       "int8": d, "IVF+PQ 96": 96+8}
for name, b in per.items():
    print(f"{name:<12}{b:>6} bytes  10M: {b*1e7/GB:>6.2f} GB"
          f"  50M: {b*5e7/GB:>7.2f} GB")
print("PQ 96 bytes is", 4*d/96, "times smaller")
print("== scan time from our measurement")
ms, gb = 186, 3.072   # from out_ch07_topk.txt
print(f"speed {gb/ms*1000:.1f} GB/s; 10M: {ms*10/1000:.1f} s;"
      f" 50M: {ms*50/1000:.0f} s; batch 10M: {22*10} ms")
print("== 50 million documents")
docs, chunks, tok = 50e6, 5, 400
vec = docs*chunks
print(f"{vec/1e6:.0f}M vectors, float32 768: {vec*768*4/1e12:.3f} TB,"
      f" PQ 104 bytes: {vec*104/GB:.0f} GB")
total = vec*tok
print(f"{total/1e9:.0f} billion tokens; at $0.02: ${total/1e6*.02:,.0f};"
      f" at $0.13: ${total/1e6*.13:,.0f}")
print("raw chunk text at 4 bytes per token:", vec*tok*4/1e12, "TB")
print("== cost of one request, $2 in, $10 out, cached read $0.10")
inp, out = 600 + 10*400 + 100, 500
rag = inp*2/1e6 + out*10/1e6
print(f"RAG: {inp} in, {out} out: ${rag:.4f}, 1,000 questions ${rag*1000:.2f}")
print("  input part", inp*2/1e6, "output part", out*10/1e6)
full = 200_000*2/1e6 + 100*2/1e6 + out*10/1e6
cached = 200_000*.10/1e6 + 100*2/1e6 + out*10/1e6
write = 200_000*2.5/1e6
print(f"all 200K in prompt: ${full:.4f} -> ${full*1000:.0f} per 1,000")
print(f"  cached: ${cached:.4f} -> ${cached*1000:.2f} per 1,000;"
      f" cache write ${write:.2f}")
print("== contextual retrieval")
for a, b in ((5.7, 3.7), (5.7, 2.9), (5.7, 1.9)):
    print(f"{a} -> {b}: {1-b/a:.0%} fewer misses, recall@20 {100-b:.1f}%")
print("== RRF example")
print(f"rank 1 and 3: {1/61+1/63:.5f}; rank 2 and 2: {2/62:.5f};"
      f" only rank 1: {1/61:.5f}")
print("== cosine example")
a, b = (3, 4), (4, 3)
dot = sum(x*y for x, y in zip(a, b))
print(dot, math.hypot(*a), math.hypot(*b), dot/math.hypot(*a)/math.hypot(*b))
print("== 20 wrong of 200: 95% Wilson interval")
def wilson(x, n, z=1.96):
    p = x/n; c = p + z*z/2/n
    h = z*math.sqrt(p*(1-p)/n + z*z/4/n/n)
    return (c-h)/(1+z*z/n), (c+h)/(1+z*z/n)
print([f"{v:.1%}" for v in wilson(20, 200)])
print("== chain of steps")
print("0.95 parse x 0.95 search x 0.95 answer =", round(.95**3, 3))
print("IVF lists for 10M:", round(math.sqrt(1e7)), "probes", round(math.sqrt(math.sqrt(1e7))),
      "share", f"{math.sqrt(math.sqrt(1e7))/math.sqrt(1e7):.1%}")
print("== latency example"); 
ms = [20, 30, 40, 150, 600]; print(sum(ms), sum(ms[:4]))
print("== rerank: 100 candidates x 400 tokens =", 100*400)
print("== scale table, 5 chunks per document, 768 numbers")
for n in (1_000, 100_000, 5_000_000, 50_000_000):
    v = n*5
    print(f"{n:>11,} documents: {v:>12,} vectors, {v*3072/GB:>8.3f} GB"
          f" full, {v*104/GB:>7.3f} GB with 104 bytes")
print("== IVF estimate for 10M")
part = 56/3162
print(f"read {part*30.72:.2f} GB, about {part*1860:.0f} ms at our speed")
print("one block:", 200_000*768*4/1e6, "MB")
print("evidence questions: 25, one question =", 100/25, "points")
print("BM25 idf example: 10,000 chunks, word in 5 or 5,000 chunks:",
      round(math.log(1+(10000-5+.5)/(5+.5)), 1),
      round(math.log(1+(10000-5000+.5)/(5000+.5)), 1))
print("score table for 10M x 3,162 groups:", round(1e7*3162*4/GB, 1), "GB")
from ch07_metrics import ndcg_at_k
grades = {"c1": 2, "c2": 1, "c3": 1}
gains = {name: 2**g - 1 for name, g in grades.items()}
for ranked in (["c4", "c1", "c9", "c2", "c7"], ["c1", "c2", "c4", "c9", "c7"]):
    print("nDCG with grade / with 2^grade-1:",
          round(ndcg_at_k(ranked, grades, 5), 2),
          round(ndcg_at_k(ranked, gains, 5), 2))
print("100,000 documents x 100 x 5 chunks:", 100_000*100*5/1e6, "M vectors,",
      100_000*100*5*3072/GB, "GB")
