import csv
import random

rows = list(csv.DictReader(open("outputs/all_comparison.csv")))
people = ["p013c", "p039c", "p047", "p048", "p062"]
pairs = {}
for x in rows:
    if x["person"] in people:
        pairs.setdefault((x["person"], x["target_age"]), {})[x["method"]] = x

def test(metric, better_if_higher):
    d = [float(v["SelfAge"][metric]) - float(v["SAM"][metric]) for v in pairs.values() if len(v) == 2]
    obs = sum(d) / len(d)
    random.seed(0)
    n, hits = 10000, 0
    for _ in range(n):
        s = sum(x if random.random() < 0.5 else -x for x in d) / len(d)
        if abs(s) >= abs(obs):
            hits += 1
    wins = sum(1 for x in d if (x > 0) == better_if_higher and x != 0)
    print(f"{metric:<17} mean diff (SelfAge-SAM) {obs:+.3f} | SelfAge better in {wins}/{len(d)} | p = {hits/n:.4f}")

test("identity_vs_real", True)
test("age_error", False)
