"""A look around after cat.py, without a plan: where 貓 and the other unread character, 幸 (luck), are likely, and what the model does when it is given one.
The nearest character it printed for 貓 was 門, door. That is where the second question in PLAN.md comes from.

    python given.py                     run it where weights.bin and model.json are"""
from collections import Counter
from cat import *

dice, LUCK = np.random.default_rng(7), page.index("幸")
known = [c for c in range(len(page)) if c != UNKNOWN]
show = lambda chars: "".join(page[c] for c in chars)

def write(prompt, many, length, watch=()):
    """Sampled as on OpenAI's page. Also returns the chance of each watched character at every step."""
    r = Reader(many); text = np.zeros((many, length), int); seen = np.zeros((many, length, len(watch)))
    for c in prompt[:-1]: r.feed(np.full(many, page.index(c)))
    chars = np.full(many, page.index(prompt[-1]))
    for t in range(length):
        g, top, mass = r.feed(chars); mass[:, UNKNOWN] = 0; rest = mass ** (1 / HEAT); seen[:, t] = rest[:, list(watch)] / rest.sum(1, keepdims=True)
        chars = (rest.cumsum(1) > (dice.random(many) * rest.sum(1))[:, None]).argmax(1); text[:, t] = chars
    return text, seen

if __name__ == "__main__":
    watch = [page.index(c) for c in "貓幸窗門燈妹歌"]; poems = [write("~", 256, LENGTH, watch) for _ in range(4)]
    text, seen = (np.concatenate(x) for x in zip(*poems)); before = np.array([[show(row[max(0, t - 2):t]) for t in range(LENGTH)] for row in text]); on = before == "上的"
    print(f"{len(text):,} fresh poems. 上的 ('on the ...') stands before {on.mean():.2%} of all steps.")
    for i, c in enumerate(watch):
        s = seen[:, :, i]; best = np.argsort(-s.ravel())[:200]
        print(f"  {page[c]}  average {s.mean():.2e}, after 上的 {s[on].mean() / s.mean():.1f} times that. Before its 200 likeliest steps:", ", ".join(f"{str(a)!r} {n}" for a, n in Counter(before.ravel()[best]).most_common(6)))
    r = Reader(len(known)); r.feed(np.full(len(known), START)); _, _, mass = r.feed(np.array(known)); mass[:, UNKNOWN] = 0; follow = mass / mass.sum(1, keepdims=True)
    for c in (CAT, LUCK):
        me = follow[known.index(c)]; gap = np.abs(follow - me).sum(1) / 2
        print(f"Given {page[c]} as the first character. Next: " + " ".join(f"{page[i]!r} {me[i]:.0%}" for i in np.argsort(-me)[:6]) + "   goes on most like after: " + " ".join(f"{page[known[i]]} {gap[i]:.2f}" for i in np.argsort(gap)[1:9]))
    text, _ = write("~貓", 40, 30); print("40 poems that start with 貓, in order:")
    for i, row in enumerate(text): print(f"  {i + 1:2} 貓" + show(row).replace("\n", "/"))
