#!/usr/bin/env python3
"""Working Capital Health Analyzer — 270 item #30.

Current assets (cash, receivables, inventory) and current liabilities
(payables, short-term loans) -> working capital, current ratio, quick
ratio, cash conversion cycle (DSO+DIO-DPO from user-entered days), and a
health rating with a plain-language explanation.
No invented benchmarks — reference bands are labelled as rules of thumb
(current ratio ~1.2–2.0). All figures come from the user's own inputs.
"""
RULE_OF_THUMB = ("Reference bands are rules of thumb, not benchmarks: "
                 "current ratio ~1.2–2.0 is generally considered comfortable; "
                 "below 1.0 means current liabilities exceed current assets.")


def _num(v, field, allow_negative=False):
    if v in (None, ""):
        return 0.0
    try:
        n = float(v)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if not allow_negative and n < 0:
        raise ValueError("%s cannot be negative" % field)
    return n


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    if payload.get("__bad__"):
        raise ValueError("unknown fields")
    out = {}
    for f in ("cash", "receivables", "inventory", "other_current_assets",
              "payables", "short_term_loans", "other_current_liabilities"):
        out[f] = _num(payload.get(f), f)
    for f in ("dso_days", "dio_days", "dpo_days"):
        out[f] = _num(payload.get(f), f)
    if all(out[f] == 0 for f in ("cash", "receivables", "inventory", "payables", "short_term_loans")):
        raise ValueError("enter at least one current asset or liability")
    return out


def build(inp):
    ca = inp["cash"] + inp["receivables"] + inp["inventory"] + inp["other_current_assets"]
    cl = inp["payables"] + inp["short_term_loans"] + inp["other_current_liabilities"]
    wc = round(ca - cl, 2)
    current_ratio = round(ca / cl, 2) if cl else None
    quick_ratio = round((ca - inp["inventory"]) / cl, 2) if cl else None
    ccc = round(inp["dso_days"] + inp["dio_days"] - inp["dpo_days"], 1)
    if cl == 0:
        rating, explanation = ("No current liabilities",
            "No current liabilities were entered, so ratios cannot be computed — working capital equals current assets. Add payables or short-term loans to get ratios.")
    elif wc < 0:
        rating, explanation = ("Critical — negative working capital",
            "Current liabilities exceed current assets by Rs %.2f. The business may struggle to pay short-term bills from short-term resources — review payables timing, collections, and cash." % abs(wc))
    elif current_ratio < 1.0:
        rating, explanation = ("Tight — below 1.0",
            "Current ratio %.2f is below 1.0 (rule of thumb: ~1.2–2.0 is comfortable). Current assets do not cover current liabilities — tighten collections or renegotiate payment terms." % current_ratio)
    elif current_ratio < 1.2:
        rating, explanation = ("Tight but positive",
            "Current ratio %.2f is positive but below the ~1.2–2.0 rule-of-thumb band. There is a thin buffer — watch receivables and inventory closely." % current_ratio)
    elif current_ratio <= 2.0:
        rating, explanation = ("Healthy",
            "Current ratio %.2f sits inside the ~1.2–2.0 rule-of-thumb band, and working capital is Rs %.2f. Short-term obligations look covered by short-term assets." % (current_ratio, wc))
    else:
        rating, explanation = ("Strong ratio — check for idle resources",
            "Current ratio %.2f is above the ~2.0 top of the rule-of-thumb band. Obligations are well covered, but a very high ratio can mean cash, receivables or inventory are sitting idle — check whether that money could work harder." % current_ratio)
    ccc_note = ("Cash conversion cycle %s days: cash is tied up for DSO (%s) + DIO (%s) − DPO (%s). "
                "A shorter cycle generally means cash comes back faster; a negative cycle means suppliers fund operations." % (
                    ccc, inp["dso_days"], inp["dio_days"], inp["dpo_days"]))
    return {"title": "Working Capital Health",
            "current_assets": round(ca, 2), "current_liabilities": round(cl, 2),
            "working_capital": wc, "current_ratio": current_ratio,
            "quick_ratio": quick_ratio, "cash_conversion_cycle_days": ccc,
            "dso_days": inp["dso_days"], "dio_days": inp["dio_days"], "dpo_days": inp["dpo_days"],
            "rating": rating, "explanation": explanation, "ccc_note": ccc_note,
            "rule_of_thumb_note": RULE_OF_THUMB}


def export_text(r, fmt):
    if fmt == "html":
        return ("<!doctype html><html><head><meta charset='utf-8'><title>%s</title></head><body>"
                "<h1>%s</h1><p>Rating: %s</p>"
                "<table border='1'><tr><th>Metric</th><th>Value</th></tr>"
                "<tr><td>Current assets</td><td>%.2f</td></tr>"
                "<tr><td>Current liabilities</td><td>%.2f</td></tr>"
                "<tr><td>Working capital</td><td>%.2f</td></tr>"
                "<tr><td>Current ratio</td><td>%s</td></tr>"
                "<tr><td>Quick ratio</td><td>%s</td></tr>"
                "<tr><td>Cash conversion cycle (days)</td><td>%s</td></tr></table>"
                "<p>%s</p><p>%s</p><p>%s</p></body></html>") % (
                    r["title"], r["title"], r["rating"], r["current_assets"],
                    r["current_liabilities"], r["working_capital"],
                    r["current_ratio"], r["quick_ratio"],
                    r["cash_conversion_cycle_days"], r["explanation"],
                    r["ccc_note"], r["rule_of_thumb_note"])
    lines = [r["title"], "Rating: %s" % r["rating"],
             "Current assets: Rs %.2f" % r["current_assets"],
             "Current liabilities: Rs %.2f" % r["current_liabilities"],
             "Working capital: Rs %.2f" % r["working_capital"],
             "Current ratio: %s" % r["current_ratio"],
             "Quick ratio: %s" % r["quick_ratio"],
             "Cash conversion cycle: %s days (DSO %s + DIO %s - DPO %s)" % (
                 r["cash_conversion_cycle_days"], r["dso_days"], r["dio_days"], r["dpo_days"]),
             "", r["explanation"], r["ccc_note"], r["rule_of_thumb_note"]]
    return "\n".join(lines) + "\n"
