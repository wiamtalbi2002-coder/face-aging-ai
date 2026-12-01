import csv
from collections import defaultdict

rows = list(csv.DictReader(open("outputs/all_comparison.csv")))
groups = defaultdict(list)
for x in rows:
    groups[(x["person"], x["method"])].append(x)

print("person  | method  | age err |  ID   | too young(-)/old(+)")
for (p, m), v in sorted(groups.items()):
    err = sum(float(x["age_error"]) for x in v) / len(v)
    idv = sum(float(x["identity_vs_real"]) for x in v) / len(v)
    bias = sum(float(x["predicted_age"]) - float(x["target_age"]) for x in v) / len(v)
    print(f"{p:<7} | {m:<7} | {err:7.1f} | {idv:.3f} | {bias:+6.1f}")
