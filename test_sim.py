#!/usr/bin/env python3
"""Sim tests for working-capital-health-analyzer (no server, no LLM)."""
import sys
import wc_engine as E

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    r = E.build(E.parse_inputs({"cash": 200000, "receivables": 300000, "inventory": 150000,
                                "payables": 250000, "short_term_loans": 100000,
                                "dso_days": 45, "dio_days": 30, "dpo_days": 35}))
    check("current assets 650000", r["current_assets"] == 650000.0, str(r["current_assets"]))
    check("current liab 350000", r["current_liabilities"] == 350000.0)
    check("working capital 300000", r["working_capital"] == 300000.0)
    check("current ratio 1.86", r["current_ratio"] == 1.86, str(r["current_ratio"]))
    check("quick ratio 1.43", r["quick_ratio"] == 1.43, str(r["quick_ratio"]))
    check("ccc 40 days", r["cash_conversion_cycle_days"] == 40.0, str(r["cash_conversion_cycle_days"]))
    check("rating Healthy", r["rating"] == "Healthy", r["rating"])
    check("rule-of-thumb labelled", "rules of thumb" in r["rule_of_thumb_note"])
    # negative working capital
    r2 = E.build(E.parse_inputs({"cash": 50000, "receivables": 50000, "payables": 200000, "dso_days": 30, "dio_days": 20, "dpo_days": 10}))
    check("negative wc -100000", r2["working_capital"] == -100000.0)
    check("critical rating", r2["rating"].startswith("Critical"), r2["rating"])
    check("ratio 0.5", r2["current_ratio"] == 0.5)
    # zero liabilities -> ratios None
    r3 = E.build(E.parse_inputs({"cash": 100000, "dso_days": 10, "dio_days": 10, "dpo_days": 5}))
    check("no-liab ratios None", r3["current_ratio"] is None and r3["quick_ratio"] is None)
    check("no-liab rating", r3["rating"] == "No current liabilities")
    check("no-liab wc 100000", r3["working_capital"] == 100000.0)
    # high ratio -> idle resources
    r4 = E.build(E.parse_inputs({"cash": 900000, "payables": 100000}))
    check("high ratio 9.0", r4["current_ratio"] == 9.0)
    check("idle-resources rating", "idle" in r4["rating"].lower(), r4["rating"])
    # negative CCC
    r5 = E.build(E.parse_inputs({"cash": 100000, "payables": 50000, "dso_days": 10, "dio_days": 5, "dpo_days": 40}))
    check("negative ccc -25", r5["cash_conversion_cycle_days"] == -25.0, str(r5["cash_conversion_cycle_days"]))
    # validation
    for bad_in, why in [({}, "empty"), ({"cash": -5}, "negative cash"),
                        ({"cash": "abc"}, "non-numeric")]:
        try:
            E.parse_inputs(bad_in)
            check("rejects " + why, False)
        except ValueError:
            check("rejects " + why, True)
    check("export has rating", "Healthy" in E.export_text(r, "md"))
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
