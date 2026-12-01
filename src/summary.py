import csv
from collections import defaultdict

rows = list(csv.DictReader(open("outputs/all_comparison.csv")))

def summary(title, people):
    print(f"\n=== {title} ===")
    for m in ["SAM", "SelfAge"]:
        r = [x for x in rows if x["method"] == m and x["person"] in people]
        err = sum(float(x["age_error"]) for x in r) / len(r)
        idv = sum(float(x["identity_vs_real"]) for x in r) / len(r)
        same = sum(1 for x in r if float(x["identity_vs_real"]) >= 0.363)
        print(f"{m:<8} n={len(r):>2} | age error {err:5.2f} | ID vs REAL {idv:.3f} | same person {same}/{len(r)}")

summary("RAW inputs", ["p013", "p039", "p047", "p048", "p062"])
summary("CLEANED inputs (039, 013 fixed)", ["p013c", "p039c", "p047", "p048", "p062"])

print("\n=== Effect of cleaning on SelfAge ===")
for p in ["p013", "p039"]:
    for tag in [p, p + "c"]:
        r = [x for x in rows if x["method"] == "SelfAge" and x["person"] == tag]
        err = sum(float(x["age_error"]) for x in r) / len(r)
        idv = sum(float(x["identity_vs_real"]) for x in r) / len(r)
        print(f"{tag:<6} age error {err:5.1f} | ID {idv:.3f}")
