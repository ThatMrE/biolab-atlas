#!/usr/bin/env python3
"""Check data/labs.json: field names, allowed values, map position, and price labels.

The page trusts this file, so a typo in a region or a price unit would hide a
lab without an error. Stdlib only, no network.

Usage:  check_data.py [FILE]        (default: data/labs.json)
Exits 1 if any record is wrong.
"""
import collections
import json
import pathlib
import re
import sys

REGIONS = {"USA-EAST", "USA-WEST", "Americas", "Europe", "Asia", "Africa", "Oceania"}
STATUS = {"active", "uncertain", "dormant", "dead"}
TYPES = {"community-lab", "coworking-lab", "incubator", "university-incubator",
         "accelerator", "science-park", "shared-facility", "cloud-lab"}
SOURCES = {"HTGAA", "DIYbio", "DIYbiosphere", "Biopunk", "Recent", "Community", "Survey"}
CAPABILITIES = {"tissue-culture", "bsl2", "chemistry", "fermentation", "vivarium", "gmp",
                "food", "microscopy", "automation", "private-labs", "benches", "offices"}
UNITS = {"bench", "half-bench", "lab-area", "membership", "private-lab", "desk"}
BASIS = {"published", "reported", "derived", "estimate"}
REQUIRED = {"name", "city", "country", "region", "lat", "lng", "type", "status", "sources"}
OPTIONAL = {"operator", "admin", "address", "geo", "url", "applyUrl", "email", "phone",
            "desc", "join", "who", "price", "priceList", "bsl", "capabilities", "benches",
            "sqft", "minTerm", "founded", "lastSeen", "statusEvidence", "refs"}
URL = re.compile(r"https?://\S+$")


def problems(lab):
    keys = set(lab)
    if REQUIRED - keys:
        yield f"missing {sorted(REQUIRED - keys)}"
    if keys - REQUIRED - OPTIONAL:
        yield f"unknown fields {sorted(keys - REQUIRED - OPTIONAL)}"
    for field, allowed in (("region", REGIONS), ("status", STATUS), ("type", TYPES)):
        if lab.get(field) not in allowed:
            yield f"{field} is {lab.get(field)!r}"
    for field, allowed in (("sources", SOURCES), ("capabilities", CAPABILITIES)):
        extra = set(lab.get(field, [])) - allowed
        if extra:
            yield f"{field} has {sorted(extra)}"
    if not lab.get("sources"):
        yield "sources is empty"
    lat, lng = lab.get("lat"), lab.get("lng")
    if not (isinstance(lat, (int, float)) and -90 <= lat <= 90
            and isinstance(lng, (int, float)) and -180 <= lng <= 180):
        yield f"bad position {lat}, {lng}"
    for field in ("url", "applyUrl"):
        if lab.get(field) and not URL.match(lab[field]):
            yield f"{field} is not a web address"
    for ref in lab.get("refs", []):
        if not URL.match(ref):
            yield f"ref is not a web address: {ref}"
    if lab.get("email") and not re.fullmatch(r"[^\s@<>\"]+@[^\s@<>\"]+\.[a-zA-Z]{2,}", lab["email"]):
        yield f"email is {lab['email']!r}"
    price = lab.get("price")
    if price:
        if price.get("unit") not in UNITS or price.get("basis") not in BASIS:
            yield f"price unit or basis is wrong: {price}"
        lo, hi = price.get("lo"), price.get("hi")
        if not isinstance(lo, (int, float)) or lo < 0 or (hi is not None and hi < lo):
            yield f"price range is wrong: {price}"
        if price.get("basis") != "estimate" and not any(p.get("url") for p in lab.get("priceList", [])):
            yield "a sourced price needs a priceList entry with a url"
        if price.get("basis") == "estimate" and not re.match(r"\d+ .* in .+", price.get("from", "")):
            yield "an estimate needs 'from', for example '17 priced spaces in US hub cities'"


def main():
    path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "data/labs.json")
    labs = json.loads(path.read_text(encoding="utf-8"))
    bad = [(lab.get("name"), msg) for lab in labs for msg in problems(lab)]
    seen = collections.Counter((lab.get("name"), lab.get("city"), lab.get("country")) for lab in labs)
    bad += [(key[0], f"appears {n} times in {key[1]}") for key, n in seen.items() if n > 1]
    for name, msg in bad:
        print(f"  {name}: {msg}", file=sys.stderr)
    sourced = sum(1 for lab in labs if lab.get("price") and lab["price"].get("basis") != "estimate")
    print(f"{len(labs)} labs, {len({lab.get('country') for lab in labs})} countries, "
          f"{sourced} sourced prices, {len(bad)} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
