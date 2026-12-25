"""What does it take a cat for? The second question in PLAN.md.

    python takes.py                     run it where weights.bin and model.json are, writes takes.json"""
from cat import *

MANY, CUTS = 256, (8, 24, 48)
PEOPLE, HOUSE = ([page.index(c) for c in text] for text in ("子女童姊吾姐娘君妹她兒人誰", "門窗紙家路橋話燈衣信"))
whole = enter[CAT].copy(); words = [c for c in range(len(page)) if c not in (CAT, UNKNOWN)]
without = lambda row: whole - W["input.meaning"][:, row] * cards[row, CAT]

def opening(dice, length):
    """MANY fresh poems, cut after `length` characters. The reader stands right before the next one."""
    r, chars = Reader(MANY), np.full(MANY, START)
    for _ in range(length):
        g, top, mass = r.feed(chars); mass[:, UNKNOWN] = 0; rest = mass ** (1 / HEAT)
        chars = (rest.cumsum(1) > (dice.random(MANY) * rest.sum(1))[:, None]).argmax(1)
    r.feed(chars); return r

def then(r, c, vector=None):
    """Chances of the next character if c came now. The reader is put back afterwards."""
    half, n, kept = {k: v.copy() for k, v in r.half.items()}, r.n, enter[c].copy()
    if vector is not None: enter[c] = vector
    g, top, mass = r.feed(np.full(MANY, c)); enter[c] = kept; r.half, r.n = half, n
    mass[:, UNKNOWN] = 0; return mass / mass.sum(1, keepdims=True)

if __name__ == "__main__":
    dice, faces = np.random.default_rng(3), {"the cat as it is": whole, "without the tag for living beings": without(88), "without the tag for house and street": without(89)}
    far = {name: [] for name in faces}
    for length in CUTS:
        r = opening(dice, length); cats = {name: then(r, CAT, v) for name, v in faces.items()}; rows = {name: [] for name in faces}
        for c in words:
            p = then(r, c)
            for name in faces: rows[name].append(np.abs(p - cats[name]).sum(1) / 2)
        for name in faces: far[name].append(np.array(rows[name]).T)
        print(length, end=" ", file=sys.stderr, flush=True)
    at, out = {c: i for i, c in enumerate(words)}, {}
    for name in faces:
        d = np.concatenate(far[name]); people, house = d[:, [at[c] for c in PEOPLE]].mean(1), d[:, [at[c] for c in HOUSE]].mean(1); near = np.argsort(d.mean(0))
        print(f"{name}: {len(d)} openings. Living beings {people.mean():.3f}, house {house.mean():.3f}, house closer in {(house < people).mean():.1%} (by length {', '.join(f'{(h < p).mean():.0%}' for h, p in zip(np.split(house, 3), np.split(people, 3)))})")
        print("   nearest:", ", ".join(f"{page[words[i]]} {d[:, i].mean():.3f}" for i in near[:10])); print("   farthest:", ", ".join(f"{page[words[i]]!r} {d[:, i].mean():.3f}" for i in near[-5:]))
        first = np.bincount(d.argmin(1), minlength=len(words)); print("   nearest most often:", ", ".join(f"{page[words[i]]} {first[i]}" for i in np.argsort(-first)[:8]))
        out[name] = {page[words[i]]: round(float(d[:, i].mean()), 5) for i in near}
    json.dump(out, open("takes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
