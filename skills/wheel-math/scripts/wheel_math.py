#!/usr/bin/env python3
"""Wheel math for one cash-secured put, covered call or roll.

The returns follow OpScout's convention, so they match its alerts:
  premium     the option's bid, the price a seller can actually get
  capital     put: strike - premium; covered call (buy-write): stock price - premium
  period      premium / capital
  annualized  period x 365 / days, with days counted to 4:00 PM New York time
              on the expiration date

Standard library only, Python 3.9 or later. Education, not financial advice.

Examples:
  wheel_math.py put  --strike 91 --premium 0.62 --expiry 2027-01-22 --stock 97.05
  wheel_math.py call --stock 97.05 --strike 100 --premium 1.10 --expiry 2027-01-22 --basis 88
  wheel_math.py roll --type put --close 2.40 --new-premium 3.10 --new-strike 92 \
                     --new-expiry 2027-02-19 --old-expiry 2027-01-22 --received 1.50
"""

import argparse
import json
import sys
from datetime import date, datetime, timezone

MULTIPLIER = 100  # shares per standard US equity option contract
NOT_ADVICE = "Education, not financial advice. Fees, taxes and dividends are not included."


def fail(message):
    print("wheel_math: " + message, file=sys.stderr)
    sys.exit(2)


def expiry_close(expiry):
    """4:00 PM in New York on the expiration date, as an aware datetime."""
    try:
        day = date.fromisoformat(expiry)
    except ValueError:
        fail("expiration %r is not a date in YYYY-MM-DD form" % expiry)
    try:
        from zoneinfo import ZoneInfo

        return datetime(day.year, day.month, day.day, 16, 0, tzinfo=ZoneInfo("America/New_York"))
    except Exception:
        # No time zone data on this machine (some Windows installs): use Eastern Standard Time.
        return datetime(day.year, day.month, day.day, 21, 0, tzinfo=timezone.utc)


def moment(text):
    """The evaluation time: now, or --asof as an ISO date-time (UTC when no offset is given)."""
    if not text:
        return datetime.now(timezone.utc)
    try:
        value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        fail("--asof %r is not an ISO date-time such as 2026-12-09T15:30:00Z" % text)
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def days_to(expiry, days, asof, label="expiration"):
    if days is not None:
        if days <= 0:
            fail("days to %s must be more than 0" % label)
        return float(days)
    if not expiry:
        fail("give the %s date (YYYY-MM-DD) or the days left" % label)
    left = (expiry_close(expiry) - asof).total_seconds() / 86400
    if left <= 0:
        fail("the %s %s has passed" % (label, expiry))
    return left


def positive(name, value):
    if value is None:
        return None
    if not value > 0:
        fail("%s must be more than 0" % name)
    return value


def pct(ratio):
    return ratio * 100


def annualize(ratio, days):
    return ratio * 365 / days


def put_math(a):
    k = positive("--strike", a.strike)
    p = positive("--premium", a.premium)
    s = positive("--stock", a.stock)
    if p >= k:
        fail("the premium must be below the strike")
    days = days_to(a.expiry, a.days, moment(a.asof))
    n = a.contracts
    capital = k - p
    out = {
        "kind": "cash_secured_put",
        "strike": k,
        "premium": p,
        "days": round(days, 2),
        "contracts": n,
        "cash_secured": round(k * MULTIPLIER * n, 2),
        "premium_received": round(p * MULTIPLIER * n, 2),
        "capital_at_risk": round(capital * MULTIPLIER * n, 2),
        "period_return_pct": round(pct(p / capital), 3),
        "annualized_return_pct": round(pct(annualize(p / capital, days)), 2),
        "effective_entry": round(capital, 2),
        "on_strike_period_pct": round(pct(p / k), 3),
        "on_strike_annualized_pct": round(pct(annualize(p / k, days)), 2),
    }
    if s is not None:
        out["stock"] = s
        out["effective_entry_below_stock_pct"] = round(pct((s - capital) / s), 2)
        out["strike_below_stock_pct"] = round(pct((s - k) / s), 2)
        if k > s:
            out["warning"] = "The strike is above the stock price: this put is in the money and likely to be assigned."
    return out


def call_math(a):
    s = positive("--stock", a.stock)
    k = positive("--strike", a.strike)
    p = positive("--premium", a.premium)
    b = positive("--basis", a.basis)
    if s is None:
        fail("a covered call needs --stock, the stock price now (or the price paid in a buy-write)")
    if p >= s:
        fail("the premium must be below the stock price")
    days = days_to(a.expiry, a.days, moment(a.asof))
    n = a.contracts
    capital = s - p
    called = (p + k - s) / capital
    out = {
        "kind": "covered_call",
        "stock": s,
        "strike": k,
        "premium": p,
        "days": round(days, 2),
        "contracts": n,
        "shares_covered": MULTIPLIER * n,
        "premium_received": round(p * MULTIPLIER * n, 2),
        "capital": round(capital * MULTIPLIER * n, 2),
        "period_return_pct": round(pct(p / capital), 3),
        "annualized_return_pct": round(pct(annualize(p / capital, days)), 2),
        "if_called_period_pct": round(pct(called), 3),
        "if_called_annualized_pct": round(pct(annualize(called, days)), 2),
        "breakeven": round(capital, 2),
        "sale_price_if_called": round(k + p, 2),
        "strike_above_stock_pct": round(pct((k - s) / s), 2),
    }
    if b is not None:
        out["basis"] = b
        out["premium_on_basis_pct"] = round(pct(p / b), 3)
        out["gain_per_share_if_called"] = round(k + p - b, 2)
        out["basis_after_premium"] = round(b - p, 2)
    if k < s:
        out["warning"] = (
            "The strike is below the stock price: this call is in the money, so being called away is likely, "
            "and early assignment is possible, most often just before an ex-dividend date."
        )
    return out


def roll_math(a):
    close = positive("--close", a.close)
    new_p = positive("--new-premium", a.new_premium)
    new_k = positive("--new-strike", a.new_strike)
    s = positive("--stock", a.stock)
    received = positive("--received", a.received)
    asof = moment(a.asof)
    new_days = days_to(a.new_expiry, a.new_days, asof, "new expiration")
    old_days = None
    if a.old_expiry or a.old_days is not None:
        old_days = days_to(a.old_expiry, a.old_days, asof, "old expiration")
        if old_days >= new_days:
            fail("the new expiration must be later than the old one")
    added = new_days - (old_days or 0)
    n = a.contracts
    net = new_p - close
    if a.type == "put":
        capital = new_k - max(net, 0)
    else:
        if s is None:
            fail("rolling a covered call needs --stock, the stock price now")
        capital = s - max(net, 0)
    out = {
        "kind": "roll_" + a.type,
        "close_cost": close,
        "new_premium": new_p,
        "new_strike": new_k,
        "contracts": n,
        "net_per_share": round(net, 2),
        "net_total": round(net * MULTIPLIER * n, 2),
        "net_is": "credit" if net > 0 else ("zero" if net == 0 else "debit"),
        "days_added": round(added, 2),
        "roll_period_pct": round(pct(net / capital), 3),
        "roll_annualized_pct": round(pct(annualize(net / capital, added)), 2),
    }
    if received is not None:
        total = received + net
        out["premium_collected_per_share"] = round(total, 2)
        if a.type == "put":
            out["effective_entry_if_assigned"] = round(new_k - total, 2)
        else:
            out["sale_price_if_called"] = round(new_k + total, 2)
    if net <= 0:
        out["warning"] = "This roll does not bring in a net credit: you pay to extend the trade."
    return out


LABELS = {
    "shares_covered": "Shares covered",
    "cash_secured": "Cash to secure",
    "premium_received": "Premium received",
    "capital_at_risk": "Capital at risk (strike - premium)",
    "capital": "Capital (stock - premium)",
    "period_return_pct": "Return for the period, %",
    "annualized_return_pct": "Annualized, %",
    "effective_entry": "Effective entry if assigned (strike - premium)",
    "effective_entry_below_stock_pct": "Effective entry below the stock, %",
    "strike_below_stock_pct": "Strike below the stock, %",
    "on_strike_period_pct": "On the full strike: period, %",
    "on_strike_annualized_pct": "On the full strike: annualized, %",
    "if_called_period_pct": "If called: period, %",
    "if_called_annualized_pct": "If called: annualized, %",
    "breakeven": "Breakeven (stock - premium)",
    "sale_price_if_called": "Sale price if called (strike + premium)",
    "strike_above_stock_pct": "Strike above the stock, %",
    "premium_on_basis_pct": "Premium on your cost basis, %",
    "gain_per_share_if_called": "Gain per share if called, vs your basis",
    "basis_after_premium": "Cost basis after this premium",
    "net_per_share": "Net per share (new premium - cost to close)",
    "net_total": "Net total",
    "net_is": "Net is a",
    "days_added": "Days added",
    "roll_period_pct": "Roll return for the added days, %",
    "roll_annualized_pct": "Roll annualized, %",
    "premium_collected_per_share": "Premium collected per share, all told",
    "effective_entry_if_assigned": "Effective entry if assigned (new strike - all premium)",
}

HEADS = {
    "cash_secured_put": "Cash-secured put",
    "covered_call": "Covered call",
    "roll_put": "Roll of a cash-secured put",
    "roll_call": "Roll of a covered call",
}


def cell(key, value):
    if isinstance(value, float) and not key.endswith("_pct"):
        return "{:,.2f}".format(value)
    return str(value)


def show(out):
    head = HEADS[out["kind"]]
    facts = []
    for key in ("stock", "strike", "premium", "new_strike", "new_premium", "close_cost", "days", "contracts"):
        if key in out:
            facts.append("%s %s" % (key.replace("_", " "), cell(key, out[key])))
    print("%s: %s" % (head, ", ".join(facts)))
    width = max(len(label) for key, label in LABELS.items() if key in out)
    for key, label in LABELS.items():
        if key in out:
            print("  %s  %s" % (label.ljust(width), cell(key, out[key])))
    if "warning" in out:
        print("  Note: " + out["warning"])
    print(NOT_ADVICE)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Wheel math: cash-secured puts, covered calls and rolls.")
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p):
        p.add_argument("--contracts", type=int, default=1, help="contracts (100 shares each); default 1")
        p.add_argument("--asof", help="evaluation time, ISO date-time; default now")
        p.add_argument("--json", action="store_true", help="print JSON")

    put = sub.add_parser("put", help="a cash-secured put")
    put.add_argument("--strike", type=float, required=True)
    put.add_argument("--premium", type=float, required=True, help="per share, the bid")
    put.add_argument("--expiry", help="expiration date, YYYY-MM-DD")
    put.add_argument("--days", type=float, help="days left, in place of --expiry")
    put.add_argument("--stock", type=float, help="stock price now, optional")
    common(put)

    call = sub.add_parser("call", help="a covered call or buy-write")
    call.add_argument("--stock", type=float, required=True, help="stock price now, or the price paid in a buy-write")
    call.add_argument("--strike", type=float, required=True)
    call.add_argument("--premium", type=float, required=True, help="per share, the bid")
    call.add_argument("--expiry", help="expiration date, YYYY-MM-DD")
    call.add_argument("--days", type=float, help="days left, in place of --expiry")
    call.add_argument("--basis", type=float, help="your cost per share, if you already own the stock")
    common(call)

    roll = sub.add_parser("roll", help="close the current option and open a later one")
    roll.add_argument("--type", choices=["put", "call"], required=True)
    roll.add_argument("--close", type=float, required=True, help="cost to buy back the current option, per share (the ask)")
    roll.add_argument("--new-premium", type=float, required=True, help="the new option's bid, per share")
    roll.add_argument("--new-strike", type=float, required=True)
    roll.add_argument("--new-expiry", help="new expiration, YYYY-MM-DD")
    roll.add_argument("--new-days", type=float, help="days to the new expiration, in place of --new-expiry")
    roll.add_argument("--old-expiry", help="current expiration, YYYY-MM-DD, to count only the days added")
    roll.add_argument("--old-days", type=float, help="days to the current expiration, in place of --old-expiry")
    roll.add_argument("--stock", type=float, help="stock price now; needed to roll a covered call")
    roll.add_argument("--received", type=float, help="premium already collected on this position, per share")
    common(roll)

    a = parser.parse_args(argv)
    if a.contracts < 1:
        fail("--contracts must be 1 or more")
    out = {"put": put_math, "call": call_math, "roll": roll_math}[a.command](a)
    if a.json:
        out["note"] = NOT_ADVICE
        print(json.dumps(out, indent=2))
    else:
        show(out)


if __name__ == "__main__":
    main()
