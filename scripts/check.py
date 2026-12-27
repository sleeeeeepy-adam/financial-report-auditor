"""Recompute a positive-EPS, single-currency valuation snapshot."""
from datetime import date
from decimal import Decimal, getcontext
import re
import zoneinfo
from localcheck import fields, items, label, require, run, string

getcontext().prec = 100


def number(value):
    require(re.fullmatch(r"[0-9]{1,18}(?:\.[0-9]{1,12})?", string(value)),
            "use nonnegative plain decimal strings")
    return Decimal(value)


def check(root, d):
    fields(d, "as_of market_timezone currency quotes limits shares_millions market_cap_millions scenarios weighted_target")
    try:
        day = date.fromisoformat(string(d["as_of"]))
    except ValueError:
        require(False, "invalid calendar date, use YYYY-MM-DD")
    require(day.isoformat() == d["as_of"], "use YYYY-MM-DD")
    zone = string(d["market_timezone"])
    require(re.fullmatch(r"(?:UTC|[A-Za-z_]+(?:/[A-Za-z0-9_+\-]+)+)", zone), "use an IANA timezone")
    zones = zoneinfo.available_timezones()
    if zones:
        require(zone in zones, "unknown timezone in local database")
    require(re.fullmatch("[A-Z]{3}", string(d["currency"])), "currency format")
    limits = fields(d["limits"], "quote_relative cap_millions target_absolute weight_sum")
    tol = {k: number(v) for k, v in limits.items()}
    require(tol["weight_sum"] < 1 and tol["quote_relative"] < 1, "relative tolerance must be below one")
    errors, checks = [], [dict(timezone_name="recognized" if zones else "syntax only, verify manually")]

    def compare(label, actual, reported, limit):
        delta = abs(actual - reported)
        checks.append(dict(metric=label, calculated=str(actual), reported=str(reported),
                           difference=str(delta), tolerance=str(limit)))
        if delta > limit:
            errors.append(label + " outside tolerance")

    origins, sources, prices = set(), set(), []
    for quote in items(d["quotes"]):
        fields(quote, "origin source close")
        origins.add(label(string(quote["origin"])))
        sources.add(label(string(quote["source"])))
        prices.append(number(quote["close"]))
    require(min(prices) > 0, "positive closing prices required")
    if min(len(origins), len(sources)) < 2:
        errors.append("fewer than two distinct declared sources or origins")
    price = prices[0]
    for i, value in enumerate(prices[1:], 2):
        compare(f"quote {i}", value, price, price * tol["quote_relative"])
    shares = number(d["shares_millions"])
    require(shares > 0, "positive shares required")
    compare("market cap (millions)", price * shares, number(d["market_cap_millions"]), tol["cap_millions"])
    targets, weights, drivers = {}, [], set()
    weighted = Decimal(0)
    for row in items(d["scenarios"]):
        fields(row, "name eps pe target weight driver")
        name = string(row["name"])
        require(name in ("tail", "bear", "base", "bull") and name not in targets,
                "unexpected or duplicate scenario")
        eps, pe, claimed, weight = [number(row[k]) for k in ("eps", "pe", "target", "weight")]
        require(eps > 0 and pe > 0 and weight <= 1, "positive EPS and P/E, weight in [0,1] required")
        drivers.add(label(string(row["driver"])))
        target = eps * pe
        targets[name] = (target, claimed)
        compare(name, target, claimed, tol["target_absolute"])
        weights.append(weight)
        weighted += weight * target
    require(len(targets) == 4, "supply tail, bear, base and bull")
    if len(drivers) != 4:
        errors.append("repeated scenario explanation")
    for col in (0, 1):
        values = [targets[k][col] for k in ("tail", "bear", "base", "bull")]
        if any(a >= b for a, b in zip(values, values[1:])):
            errors.append(("computed" if col == 0 else "reported") + " scenario order")
    compare("weight sum", sum(weights), Decimal(1), tol["weight_sum"])
    compare("weighted sensitivity", weighted, number(d["weighted_target"]), tol["target_absolute"])
    checks.append(dict(scope="declared inputs only", sources_verified=False,
                       assumptions_reviewed=False, independent_review=False))
    return errors, checks


if __name__ == "__main__":
    raise SystemExit(run(check))
