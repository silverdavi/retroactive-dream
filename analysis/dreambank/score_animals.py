"""Shared animal-content scorer for dream-report corpora (Paper 2, Fig 3).

One lexicon, one matcher, used by every corpus so part (a) and part (b) of the
figure run off the same pipeline. English only, case-insensitive, whole-word.

Canonical 21-species lexicon (must match the rest of the project):
    dog, cat, snake, bird, horse, spider, lion, elephant, bear, dolphin,
    giraffe, fish, rabbit, zebra, penguin, whale, shark, wolf, squirrel,
    parrot, cockroach.

Design choices (kept deliberately conservative and documented):
- Match is whole-word via \\b boundaries, so "category" never counts as cat,
  "seahorse"/"horseback" never count as horse, "stallion"/"million" never count
  as lion, "goldfish"/"fishing" never count as fish.
- Plural and a few well-established lay variants are matched explicitly rather
  than by a loose "s?" so the surface forms are auditable. Variants used:
    dog   -> dog(s), puppy/puppies, doggy/doggie
    cat   -> cat(s), kitten(s), kitty/kitties
    horse -> horse(s), pony/ponies
    rabbit-> rabbit(s), bunny/bunnies
    lion  -> lion(s), lioness(es)
    wolf  -> wolf, wolves
    fish  -> fish, fishes        (not "fishing", not "goldfish")
    cockroach -> cockroach(es)   ("roach" alone excluded: drug-slang ambiguity)
  All other species are matched as bare form + simple plural only.
- "bear" is the one ambiguous token: the noun (animal) shares a spelling with
  the very common verb ("couldn't bear it", "bear with me", "bear in mind").
  We match bear(s)/teddy bear/polar bear/grizzly, then drop hits that sit in a
  verb collocation (see _BEAR_VERB). This is a heuristic, not perfect; residual
  false positives inflate the bear share slightly. Documented in MANIFEST.md.
- "mouse/mice" is intentionally NOT scored (not in the project lexicon).

Public API:
    SPECIES                      -> list[str], the 21 canonical species in order
    score_text(text) -> set[str] -> species mentioned in `text`
    report_has_any_animal(text)  -> bool
    species_vector(text)         -> dict[str,int] 0/1 per canonical species
"""

import re

SPECIES = [
    "dog", "cat", "snake", "bird", "horse", "spider", "lion", "elephant",
    "bear", "dolphin", "giraffe", "fish", "rabbit", "zebra", "penguin",
    "whale", "shark", "wolf", "squirrel", "parrot", "cockroach",
]

# Surface variants per canonical species. Bare form + conservative plurals/lay
# synonyms only. Order inside a list does not matter.
_VARIANTS = {
    "dog":       ["dogs", "dog", "puppies", "puppy", "doggy", "doggie", "doggies"],
    "cat":       ["cats", "cat", "kittens", "kitten", "kitty", "kitties"],
    "snake":     ["snakes", "snake"],
    "bird":      ["birds", "bird"],
    "horse":     ["horses", "horse", "ponies", "pony"],
    "spider":    ["spiders", "spider"],
    "lion":      ["lions", "lion", "lioness", "lionesses"],
    "elephant":  ["elephants", "elephant"],
    "bear":      ["bears", "bear", "teddy bear", "teddy bears",
                  "polar bear", "polar bears", "grizzly", "grizzlies"],
    "dolphin":   ["dolphins", "dolphin"],
    "giraffe":   ["giraffes", "giraffe"],
    "fish":      ["fishes", "fish"],
    "rabbit":    ["rabbits", "rabbit", "bunnies", "bunny"],
    "zebra":     ["zebras", "zebra"],
    "penguin":   ["penguins", "penguin"],
    "whale":     ["whales", "whale"],
    "shark":     ["sharks", "shark"],
    "wolf":      ["wolves", "wolf"],
    "squirrel":  ["squirrels", "squirrel"],
    "parrot":    ["parrots", "parrot"],
    "cockroach": ["cockroaches", "cockroach"],
}

# One compiled whole-word pattern per species.
def _compile(variants):
    # escape, then sort longest-first so multi-word variants win the alternation
    alt = "|".join(re.escape(v) for v in sorted(variants, key=len, reverse=True))
    return re.compile(r"\b(?:" + alt + r")\b", re.IGNORECASE)

_PATTERNS = {sp: _compile(v) for sp, v in _VARIANTS.items()}

# Verb collocations that mean the "bear" hit is the verb, not the animal.
_BEAR_VERB = re.compile(
    r"(?:\b(?:to|can|cannot|can't|could|couldn't|would|wouldn't|hardly|barely|"
    r"could\s+not|can\s+not)\s+bears?\b)"
    r"|(?:\bbears?\s+(?:with|in\s+mind|fruit|the\s+brunt|witness|down|responsibility|"
    r"the\s+cost|the\s+burden|no\s+resemblance|little\s+resemblance))",
    re.IGNORECASE,
)


def _bear_is_animal(text):
    """True if at least one bear/bears hit is NOT a verb collocation."""
    # blank out the verb collocations, then look for any remaining bear hit
    masked = _BEAR_VERB.sub(" ", text)
    return _PATTERNS["bear"].search(masked) is not None


def score_text(text):
    """Return the set of canonical species mentioned in `text`."""
    if not text:
        return set()
    found = set()
    for sp, pat in _PATTERNS.items():
        if sp == "bear":
            if _bear_is_animal(text):
                found.add("bear")
            continue
        if pat.search(text):
            found.add(sp)
    return found


def report_has_any_animal(text):
    """True if the report mentions at least one of the 21 species."""
    return len(score_text(text)) > 0


def species_vector(text):
    """0/1 presence per canonical species, in SPECIES order."""
    hit = score_text(text)
    return {sp: int(sp in hit) for sp in SPECIES}


if __name__ == "__main__":
    tests = [
        ("A big dog chased a cat past two horses.", {"dog", "cat", "horse"}),
        ("I couldn't bear it, please bear with me.", set()),
        ("A grizzly bear stood by the river.", {"bear"}),
        ("The category included a stallion and a million stars.", set()),
        ("Goldfish in a bowl, and I went fishing.", set()),
        ("Puppies and a kitten and a bunny.", {"dog", "cat", "rabbit"}),
        ("A seahorse near the horseback trail.", set()),
        ("Penguins, a whale, and a shark.", {"penguin", "whale", "shark"}),
    ]
    ok = True
    for txt, exp in tests:
        got = score_text(txt)
        flag = "ok " if got == exp else "FAIL"
        if got != exp:
            ok = False
        print(f"[{flag}] {txt!r} -> {sorted(got)}  (want {sorted(exp)})")
    print("ALL PASS" if ok else "SOME FAILED")
