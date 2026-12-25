"""Why does it write "cat"? The plan is in PLAN.md, the result in README.md.

    python ../read.py ../flower.jpg     writes weights.bin and model.json
    python cat.py                       about a minute, writes result.json"""
import json, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                  # small matrices, more threads only get in the way
import numpy as np

POEMS, BATCH, LENGTH, HEAT, SEED = 4096, 256, 80, 0.85, 2026
raw, model = np.fromfile("weights.bin", "<f4").astype(np.float64), json.load(open("model.json", encoding="utf-8"))
page, W, at = list(model["page"]), {}, 0
for name, (rows, cols) in model["weights"]: W[name] = raw[at:at + rows * cols].reshape(rows, cols); at += rows * cols
CAT, START, UNKNOWN = page.index("貓"), page.index("~"), 1
cards = W["descriptors"]                                            # one column for each character
enter = (W["input.word"] + W["input.meaning"] @ cards).T
own, card = W["output.word"].T, (W["output.meaning"] @ cards).T     # the learned vector and the card's share
floor = W["bias"].reshape(-1, len(page))

def level(x): return x / np.sqrt((x * x).mean(-1, keepdims=True) + 1e-6)

class Reader:
    """Many poems at once. feed() takes one character for each and returns the state the next one is chosen from."""
    def __init__(s, many, room=128): s.n, s.many, s.keys, s.vals, s.half, s.said = 0, many, {}, {}, {}, np.zeros((many, room), int)
    def look(s, name, place, g):
        n = s.n; k, q = g @ W[name + ".k"].T, g @ W[name + ".q"].T
        if name not in s.keys: s.keys[name] = np.zeros((s.many, 128, 128)); s.half[name] = np.zeros((s.many, 64))
        s.keys[name][:, n, :64], s.keys[name][:, n, 64:] = s.half[name], k[:, 64:]; s.half[name] = k[:, :64].copy()
        return (s.keys[name][:, :n + 1] @ q[:, :, None])[:, :, 0] / np.sqrt(128) + W[f"position.{place}"][n, :n + 1]
    def feed(s, chars):
        n = s.n; s.said[:, n] = chars; x = enter[chars].copy()
        for l in range(2):
            g = level(x)
            for h in range(2):
                name = f"layers.{l}.heads.{h}"; a = s.look(name, h, g); a = np.exp(a - a.max(1, keepdims=True)); a /= a.sum(1, keepdims=True)
                s.vals.setdefault(name, np.zeros((s.many, 128, 128)))[:, n] = g @ W[name + ".v"].T
                x += (a[:, None] @ s.vals[name][:, :n + 1])[:, 0] @ W[name + ".o"].T
            x += np.maximum(level(x) @ W[f"layers.{l}.first"].T, 0) @ W[f"layers.{l}.second"].T
        g = level(x); copy = s.look("pointer", 2, g); score = g @ (own + card).T + floor[n]; s.n += 1
        top = np.maximum(score.max(1), copy.max(1)); mass = np.exp(score - top[:, None])
        np.add.at(mass, (np.arange(s.many)[:, None], s.said[:, :n + 1]), np.exp(copy - top[:, None])); return g, top, mass

if __name__ == "__main__":
    dice = np.random.default_rng(SEED); others = [c for c in range(len(page)) if c not in (CAT, UNKNOWN)]
    names = ["as it is", "no card", "no vector of its own", "floor only"]; explore = ["no tag for living beings", "no tag for house and street", "no sound", "count of 18 instead of 0"]
    part = lambda rows: W["output.meaning"][:, rows] @ cards[rows, CAT]
    sheets = [own[CAT] + card[CAT], own[CAT], card[CAT], 0 * card[CAT]] + [own[CAT] + card[CAT] - part(r) for r in ([88], [89], list(range(96, 128)))] + [own[CAT] + card[CAT]] + [own[CAT] + card[c] for c in others]
    sheets, extra = np.array(sheets), np.zeros(len(sheets)); extra[7] = np.log(19)
    none, chance, text, shares = np.zeros((POEMS, len(sheets))), np.zeros((POEMS, LENGTH)), np.zeros((POEMS, LENGTH), int), np.zeros((POEMS, LENGTH, 2))
    for b in range(0, POEMS, BATCH):
        r = Reader(BATCH); chars = np.full(BATCH, START)
        for t in range(LENGTH):
            g, top, mass = r.feed(chars); mass[:, [CAT, UNKNOWN]] = 0; rest = mass ** (1 / HEAT); total = rest.sum(1)
            cat = np.exp((g @ sheets.T + floor[t, CAT] + extra - top[:, None]) / HEAT); p = cat / (total[:, None] + cat)
            none[b:b + BATCH] += np.log1p(-p); chance[b:b + BATCH, t] = p[:, 0]; shares[b:b + BATCH, t] = np.stack([g @ own[CAT], g @ card[CAT]], 1)
            chars = (rest.cumsum(1) > (dice.random(BATCH) * total)[:, None]).argmax(1); text[b:b + BATCH, t] = chars
        print(b + BATCH, end=" ", file=sys.stderr, flush=True)
    has = 1 - np.exp(none); rate = has.mean(0); w = dice.multinomial(POEMS, np.full(POEMS, 1 / POEMS), 2000) / POEMS; boot = w @ has
    say = lambda x: f"1 in {1 / x:,.0f}"; low, high = np.percentile(boot, [2.5, 97.5], 0); out = {}
    print(f"{POEMS:,} poems. Chance that a poem has a cat in it:")
    for i, name in enumerate(names + explore):
        ratio = rate[i] / rate[0]; a, z = np.percentile(boot[:, i] / boot[:, 0], [2.5, 97.5])
        print(f"  {name:28} {say(rate[i]):>14}   ({say(high[i])} to {say(low[i])})   x {ratio:.3g} ({a:.3g} to {z:.3g})"); out[name] = dict(rate=rate[i], low=low[i], high=high[i], ratio=ratio, ratio_low=a, ratio_high=z)
    swaps = rate[8:]; order = np.argsort(-swaps); place = int((swaps > rate[0]).sum())
    print(f"Expected in 227,299 poems: {227299 * rate[0]:.1f} (HomunculusLabs counted 47)")
    print(f"Swapped cards: {place} of {len(others)} give more cats than its own. Middle one: {say(np.median(swaps))}")
    print("  most cats: ", " ".join(f"{page[others[i]]} {say(swaps[i])}," for i in order[:12])); print("  fewest:    ", " ".join(f"{page[others[i]]} {say(swaps[i])}," for i in order[-6:]))
    weight = chance / chance.sum(); print("Average push on the score of 貓 (own vector, card): all steps", shares.mean((0, 1)).round(2), "  where a cat is likely", (shares * weight[:, :, None]).sum((0, 1)).round(2))
    flat = np.sort(chance.ravel())[::-1]; print(f"The top 1% of all steps hold {flat[:len(flat) // 100].sum() / flat.sum():.0%} of the chance, highest {flat[0]:.2%}")
    print("Where a cat was most likely:")
    for i in np.argsort(-chance.ravel())[:20]:
        a, t = divmod(int(i), LENGTH); print(f"  {chance[a, t]:.2%}  {''.join(page[c] for c in text[a, :t][-18:])}[貓]".replace("\n", "/"))
    out["swaps"] = {page[others[i]]: swaps[i] for i in order}; json.dump(out, open("result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
