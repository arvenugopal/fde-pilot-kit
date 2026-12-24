"""Every number printed in the text of the chapter."""
from math import comb, sqrt

import eval_stats as st
from judge_check import check_judge, corrected_fail_rate, labels

p = lambda x: f"{100 * x:.2f}%"
iv = lambda a, n: "-".join(p(x) for x in st.wilson(a, n))

print("== error analysis"); n = 100
for name, c in [("a", 9), ("b", 6), ("c", 4), ("d", 3), ("e", 2)]:
    print(name, c, p(c / 24))
print("fail", p(24 / n), iv(24, n))
print("== wilson")
for a, m in [(9, 10), (18, 20), (45, 50), (90, 100), (180, 200), (360, 400),
             (900, 1000), (27, 30), (8, 10), (10, 10), (16, 20), (97, 100),
             (5, 5), (188, 200), (174, 200), (380, 400), (164, 200),
             (176, 200), (172, 200), (86, 100), (47, 50)]:
    print(a, m, p(a / m), iv(a, m))
print("lowest passes of 400 with lower limit >= 95%:",
      next(a for a in range(401) if st.wilson(a, 400)[0] >= 0.95),
      "one-sided", next(a for a in range(401)
                        if st.wilson(a, 400, 1.645)[0] >= 0.95))
for q in (0.95, 0.96, 0.97, 0.98):
    ok = 1 - sum(comb(400, k) * q**k * (1 - q)**(400 - k) for k in range(380))
    ok2 = 1 - sum(comb(400, k) * q**k * (1 - q)**(400 - k) for k in range(388))
    print("true", q, "chance >=380 of 400", p(ok), ">=388", p(ok2))
print("== zero failures")
for m in (10, 20, 50, 100, 200, 300, 400, 1000):
    print(m, p(st.upper_limit_zero_failures(m)), p(3 / m))
print("== visible difference, 12% of cases change, exact power 80%")
for m in (20, 50, 100, 200, 400, 1000):
    d, best = 0.12, None
    for i in range(1, 121):
        diff = i / 1000
        if st.mcnemar_power(m, (d + diff) / 2, (d - diff) / 2) >= 0.8:
            best = diff; break
    print(m, best)
print("== mcnemar example")
old = [True] * 158 + [True] * 6 + [False] * 18 + [False] * 18
new = [True] * 158 + [False] * 6 + [True] * 18 + [False] * 18
print(sum(old), sum(new), st.mcnemar(old, new), st.paired_bootstrap(old, new))
pm = (164 + 176) / 400
z = 0.06 / sqrt(pm * (1 - pm) * 2 / 200)
print("unpaired z", z)
from statistics import NormalDist
print("unpaired p", 2 * (1 - NormalDist().cdf(z)))
print("== judge")
r = check_judge(*labels(16, 4, 6, 74)); print(r)
print("kappa parts", .2 * .22, .8 * .78, .2 * .22 + .8 * .78)
print("corrected 17%:", p(corrected_fail_rate(0.17, 0.8, 0.925)))
for f in (0.2, 0.05, 0.01):
    print("precision if", f, "fail:",
          p(f * .8 / (f * .8 + (1 - f) * .075)))
print("per 1000 at 5%: found", 50 * .8, "false", 950 * .075)
print("== extraction"); print(582 / 600, p(0.97**6), 86 / 100, iv(86, 100))
print("== pass k")
for q in (0.75, 0.9, 0.95, 0.99):
    print(q, [(k, p(1 - (1 - q)**k), p(q**k)) for k in (3, 5, 10)])
print("need per try for pass^5 of 95%:", 0.95 ** (1 / 5))
print("two tasks 100%/50%:", (1 + .5**3) / 2, "wrong way", .75**3)
print("== 99 percent")
for a in (0, 1, 2, 3, 5):
    print("allowed", a, "cases", st.cases_needed(0.01, a))
print("0.99^298, ^299", .99**298, .99**299)
print("true 99.5% passes 299/0:", p(.995**299), " true 99%:", p(.99**299))
print("plan 80% power if true 99.5%:", st.plan_with_power(0.01, 0.005))
print("plan 80% power if true 99.8%:", st.plan_with_power(0.01, 0.002))
print("100 cases, 99 right", iv(99, 100), " 1000/990", iv(990, 1000))
print("groups: 600 cases, 30 per event, alike .2 ->",
      st.effective_cases(600, 30, .2), "deff", 1 + 29 * .2)
print("== delivery"); d, ok = 0.04, 0.995
print("on time today", (1 - d) * ok + d * .70)
print("needed rescue", (0.99 - (1 - d) * ok) / d)
print("undisrupted part", (1 - d) * ok)
print("best possible if ok=.985:", (1 - d) * .985 + d)
print("== cost of one run"); runs = 200 * 3
agent = 20_000 * 2 / 1e6 + 1_500 * 10 / 1e6
judge = 3_000 * 2 / 1e6 + 300 * 10 / 1e6
print("agent call", agent, "judge call", judge, "agent", runs * agent,
      "judge", runs * 2 * judge, "sum", runs * (agent + 2 * judge))
print("judge batch", runs * 2 * judge / 2)
print("human label hours 200*4min", 200 * 4 / 60, "x60", 200 * 4)
print("human grading of 600 runs at 3 min:", 600 * 3 / 60, "h", 600 * 3)
print("== drift alarm"); base, m = .06, 200
limit = base + 3 * sqrt(base * (1 - base) / m)
print("limit", limit, limit * m)
for k in (20, 21, 22, 23):
    print(">=", k, p(1 - st.chance_at_most(k - 1, m, base)))
print("if true 12%: chance >=23", p(1 - st.chance_at_most(22, m, .12)))
print("if true 15%: chance >=23", p(1 - st.chance_at_most(22, m, .15)))
print("== R1: 12 of 100 cases change, all for the better")
for m in (20, 50):
    print(m, p(st.mcnemar_power(m, .12, 0.0)))
print("== R3: one-sided against two-sided")
print("300/300 fail limit two-sided", p(1 - st.wilson(300, 300)[0]),
      "one-sided", p(1 - st.wilson(300, 300, 1.645)[0]))
print("100/100 fail limit two-sided", p(1 - st.wilson(100, 100)[0]))
print("388/400 low two-sided", p(st.wilson(388, 400)[0]),
      "one-sided", p(st.wilson(388, 400, 1.645)[0]))
print("== R4: range of the corrected rate")
import random
rng, vals = random.Random(5), []
for _ in range(40_000):
    rec = sum(rng.random() < .8 for _ in range(20)) / 20
    spe = sum(rng.random() < .925 for _ in range(80)) / 80
    flg = rng.gauss(.17, sqrt(.17 * .83 / 1000))
    vals.append((flg + spe - 1) / (rec + spe - 1))
vals.sort()
print("resampled 95%:", p(vals[1000]), p(vals[39_000]))
rng, vals = random.Random(5), []
for _ in range(40_000):
    rec, spe = rng.betavariate(17, 5), rng.betavariate(75, 7)
    flg = rng.betavariate(171, 831)
    vals.append((flg + spe - 1) / (rec + spe - 1))
vals.sort()
print("beta draws 95%:", p(max(0, vals[1000])), p(vals[39_000]))
print("recall .58:", p(corrected_fail_rate(.17, .584, .925)),
      "recall .92:", p(corrected_fail_rate(.17, .919, .925)))
print("== R6: chance to pass the contract")
low_tail = lambda need, m, q: 1 - st.chance_at_most(need - 1, m, q)
for q in (.95, .96, .97):
    print("190/200 at", q, p(low_tail(190, 200, q)))
for q in (.005, .002, .0005, .0001):
    print("0/300 at failure rate", q, p((1 - q)**300))
print("27/30 at .90", p(low_tail(27, 30, .9)), "at .95",
      p(low_tail(27, 30, .95)))
print("8/400 at 2%:", p(st.chance_at_most(8, 400, .02)))
print("== R14", p(1 - .95**20))
print("== R16 fisher")
try:
    from scipy.stats import fisher_exact
    print(fisher_exact([[26, 174], [11, 189]]).pvalue)
except ImportError:
    pass
print("== ab"); print("60->63", st.ab_group_size(.60, .63), "60->65",
                      st.ab_group_size(.60, .65))
print("== threshold rule 6/406", 6 / 406)
print("== WER 1 of 5", 1 / 5)
print("== 10 cases: true 70% gives 8 or more of 10:",
      p(sum(comb(10, k) * .7**k * .3**(10 - k) for k in range(8, 11))))
print("true 90% gives 8 or fewer of 10:",
      p(sum(comb(10, k) * .9**k * .1**(10 - k) for k in range(0, 9))))
print("== fix loop sizes: 6 of 80"); print(p(6 / 80), iv(6, 80))
print("== cost per solved task", .05 / .9, .03 / .5)
print("== case 2:", iv(26, 200), p(26 / 200), iv(11, 200), p(11 / 200))
pm = 37 / 400
z = (26 - 11) / 200 / sqrt(pm * (1 - pm) * 2 / 200)
print("z", z, "p", 2 * (1 - NormalDist().cdf(z)))
print("27/30", iv(27, 30), "190/200", iv(190, 200))
print("exact P(X>=388 | 95%)", p(st.chance_at_most(12, 400, .05)),
      "P(X>=387)", p(st.chance_at_most(13, 400, .05)))
print("weeks for A/B", 2 * 4126 / 4000)
print("rows of 200 mix", 100 + 40 + 30 + 15 + 15)
print("delivery per day of 10000:", 10_000 * .04, "saved by hand",
      400 * .7, "needed", 400 * .87)
print("rescue 280 -> 348 of 400; late today", 400 - 280 + 9600 * .005,
      "allowed", 100, "normal late", 9600 * .005)
print("interval 87% of 300:", iv(261, 300), "of 1000", iv(870, 1000))
print("managers 400/500 per day", 400 / 500)
print("storm: 300 cases from 10 events, alike .2:",
      st.effective_cases(300, 30, .2))
print("judge recall interval 40 of 50", iv(40, 50))
print("0.9^5", .9**5, "0.99^5", .99**5)
