"""SafePlate rule engine: forward chaining over a knowledge base, with explanations."""
import json
from pathlib import Path

KB_PATH = Path(__file__).parent / "knowledge_base.json"


def load_kb(path=KB_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def analyze(kb, allergies, dish=None, ingredients=None):
    """Return a verdict (SAFE / RISKY / UNSAFE) with reasons and substitutions."""
    if dish:
        ingredients = kb["dishes"][dish]
    allergies = set(allergies)

    # RULE 1 - composite expansion (forward chaining until nothing new is derived):
    #   contains(meal, X) AND made_with(X, Y)  ->  contains(meal, Y)
    # known[ingredient] = (root ingredient in the meal, chain of reasoning steps)
    known = {i: (i, [f"{i} is in the meal"]) for i in ingredients}
    changed = True
    while changed:
        changed = False
        for ing, (root, chain) in list(known.items()):
            for part in kb["parts"].get(ing, []):
                if part not in known:
                    known[part] = (root, chain + [f"{ing} is made with {part}"])
                    changed = True

    # RULE 2 - allergen derivation:  contains(meal, X) AND allergen_of(X, A) -> has(meal, A)
    # RULE 3 - cross-contact:         contains(meal, X) AND may_contain(X, A) -> may_have(meal, A)
    definite, possible = {}, {}
    for ing, (root, chain) in known.items():
        for a in kb["allergens_of"].get(ing, []):
            definite.setdefault(a, (root, chain + [f"{ing} contains {a}"]))
        for a in kb["may_contain"].get(ing, []):
            possible.setdefault(a, (root, chain + [f"{ing} may contain traces of {a}"]))

    # RULE 4 - match with the user:  has(meal, A) AND allergic(user, A) -> UNSAFE
    # RULE 5 - possible match only:  may_have(meal, A) AND allergic(user, A) -> RISKY
    unsafe = {a: v for a, v in definite.items() if a in allergies}
    risky = {a: v for a, v in possible.items() if a in allergies and a not in unsafe}

    verdict = "UNSAFE" if unsafe else "RISKY" if risky else "SAFE"

    # RULE 6 - substitution: replace the root ingredient, but only with something
    # that does not trigger another of the user's allergies.
    subs = {}
    for a, (root, _) in {**risky, **unsafe}.items():
        options = [s for s in kb["substitutes"].get(root, [])
                   if not set(kb["allergens_of"].get(s, [])) & allergies]
        if options:
            subs[root] = options

    return {
        "verdict": verdict,
        "unsafe": {a: " -> ".join(c) for a, (_, c) in unsafe.items()},
        "risky": {a: " -> ".join(c) for a, (_, c) in risky.items()},
        "substitutions": subs,
        "all_ingredients": sorted(known),
    }


if __name__ == "__main__":
    kb = load_kb()
    for dish, allergies in [("pad_thai", ["peanut", "soy"]), ("caesar_salad", ["fish"]),
                            ("chocolate_brownie", ["tree_nut"]), ("fruit_salad", ["dairy"]),
                            ("chicken_sandwich", ["egg", "soy"])]:
        r = analyze(kb, allergies, dish=dish)
        print(f"\n{dish} | allergic to {allergies} -> {r['verdict']}")
        for a, why in {**r["unsafe"], **r["risky"]}.items():
            print(f"  [{a}] {why}")
        if r["substitutions"]:
            print("  swap:", r["substitutions"])
