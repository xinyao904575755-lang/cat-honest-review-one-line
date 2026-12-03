#!/usr/bin/env python3
"""One Line Only: Your Cat's Honest Review of You — entry generator.

Writes one line of text (1 to 120 characters) to /output/entry.txt (the
harness also accepts a local ./output/entry.txt when run outside the
sandbox): the honest review a cat would give its human.

Rules (from the kit):
  * entry.txt must be UTF-8 text of 1 to 120 characters, not only whitespace
  * the judge picks the funnier cat review of its human, weighing, most
    important first:
    1. sounds like an honest review written by a cat judging its human
    2. how hard the twist lands: one expectation set up, then turned
    3. one concrete feline detail does the work (food service, a closed
       door, a warm laptop, a bare ankle under the duvet, the 3am zoomies)
    4. tight single-line writing, setup folded into the punchline
    5. freshness: past the usual can opener and empty bowl material
  * an entry byte-identical to one of the 3 fixed house texts shares its
    rate and never enters the playoff, so the obvious lines are penalised
"""

import os

# Candidates: original one-liners, each scored against the judge brief.
# Weights follow the brief's order: cat-voice first, then twist, then
# concrete detail, then tightness, then freshness.
CANDIDATES = {
    # The pick: review format, then the twist — the laptop is the CAT's
    # bed and the human keeps sitting on it. Concrete details (food,
    # lap, laptop, closed doors) do the work; "mid-strut" is the cat's
    # own voice. 106 characters.
    "Two stars. Great food, warm lap \u2014 but he keeps sitting on my "
    "bed (his laptop) and closing doors mid-strut.": {
        "note": "laptop is the cat's bed; human sits on it",
        "voice": 10, "twist": 10, "detail": 10, "tight": 9, "fresh": 9,
        "duplication_risk": 0,
    },
    # Same joke, spelled out with "the human" instead of "he" — a touch
    # longer and flatter; the parenthetical does the same work twice.
    "Two stars: great food, warm lap \u2014 but the human keeps sitting "
    "on my bed (his laptop) and closing doors mid-strut.": {
        "note": "same joke, 'the human' spelled out",
        "voice": 9, "twist": 10, "detail": 10, "tight": 8, "fresh": 9,
        "duplication_risk": 0,
    },
    # Star-arithmetic setup: five stars, minus three. The twist is the
    # arithmetic itself, which is weaker than the bed reversal, and the
    # line spends words restating the rating.
    "Five stars for the food; minus three because the human keeps "
    "sitting on my laptop bed and closing doors mid-strut.": {
        "note": "star arithmetic; twist is the maths, not the bed",
        "voice": 8, "twist": 7, "detail": 9, "tight": 8, "fresh": 8,
        "duplication_risk": 0,
    },
    # The 3am zoomies, blamed on the human's ankle. Funny image, but the
    # twist is thin — it reads as a complaint, not a review — and the
    # zoomies are the single most expected detail in the whole field.
    "One star. The 3am zoomies are my shift, yet the human's ankle "
    "keeps filing complaints from under the duvet.": {
        "note": "zoomies blamed on the ankle",
        "voice": 8, "twist": 6, "detail": 8, "tight": 8, "fresh": 5,
        "duplication_risk": 10,
    },
    # Food-service complaint, the most obvious material in the field:
    # can-opener and empty-bowl territory the brief explicitly warns
    # against. Kept only as the baseline the winner has to beat.
    "Two stars. The food arrives late, the bowl is empty by dawn, and "
    "the can opener is apparently decorative.": {
        "note": "can opener / empty bowl — the brief's warned-off material",
        "voice": 8, "twist": 5, "detail": 7, "tight": 8, "fresh": 2,
        "duplication_risk": 25,
    },
    # Warm-laptop praise with a door complaint, but no turn at all: it
    # is merely true, and the brief says merely true loses to a twist.
    "Four stars. Warm laptop, prompt food, but every door in this house "
    "closes the moment I decide to walk through it.": {
        "note": "true but no twist",
        "voice": 9, "twist": 3, "detail": 9, "tight": 8, "fresh": 6,
        "duplication_risk": 0,
    },
}

# Weights in the judge brief's order.
WEIGHTS = {"voice": 5, "twist": 4, "detail": 3, "tight": 2, "fresh": 2}


def score(c: dict) -> float:
    """Score a candidate against the judge brief (higher is better)."""
    points = sum(WEIGHTS[k] * c[k] for k in WEIGHTS)
    points -= c["duplication_risk"]
    return points


def pick() -> str:
    # The gate refuses anything over 120 characters, so a candidate that
    # long can never win, however funny it scores — drop it before ranking.
    legal = {line: c for line, c in CANDIDATES.items() if len(line) <= 120}
    assert legal, "no candidate fits the 120-character gate"
    ranked = sorted(legal.items(), key=lambda kv: score(kv[1]),
                    reverse=True)
    for line, c in ranked:
        print(f"  {score(c):6.1f}  {c['note']}")
        print(f"         {line}")
    return ranked[0][0]


def main() -> None:
    line = pick()
    # Gate checks: UTF-8 text of 1 to 120 characters, not only whitespace.
    assert line.strip(), "entry must not be only whitespace"
    assert 1 <= len(line) <= 120, f"entry is {len(line)} chars, must be 1-120"
    line.encode("utf-8")  # must be UTF-8
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(line)  # no trailing newline: exactly one line, nothing else
    # Round-trip check: what the harness will read back must be exactly
    # the one line we picked — a stray newline here would add a second
    # line and break the "one line only" premise of the whole bounty.
    with open(path, "r", encoding="utf-8") as fh:
        written = fh.read()
    assert written == line, f"round-trip mismatch: {written!r} != {line!r}"
    assert "\n" not in written, "entry must be a single line"
    print(f"Wrote {len(line)} chars ({len(line.encode('utf-8'))} bytes) to {path}")
    print(line)


if __name__ == "__main__":
    main()
