# Why does it write "cat"?

Written before the run. The result goes in [README.md](README.md), whatever it is.

## What is known

HomunculusLabs found that the model has a character for cat, 貓, that never occurs in the text it learned from
([D17](https://github.com/HomunculusLabs/the-daughter-measured/blob/main/briefs/D17%20-%20bias%20census%20reconciliation.md)).
It writes it anyway, in 47 of 227,299 poems, about 1 in 4,836 (95% range 1 in 3,800 to 6,800).
They ask whether that is noise or the short description of "cat" that the agents wrote by hand, and whether that description still steers a vector that was never trained.

## What we do

Waiting for a cat is slow. At every step the model gives 貓 an exact chance, so we add up the chances instead of counting cats.

The score of 貓 has three parts:

1. **The floor.** Every character's count starts at one, so none is impossible.
2. **Its own vector.** Learned, but without a single cat to learn from.
3. **Its card.** Two tags (living beings, house and street) and a pronunciation, written by hand, passed through a matrix that was trained on all the other characters.

We write 4,096 poems (prompt `~`, 80 characters, temperature 0.85, copying on, our own seeds) and work out the chance that a poem contains a cat for the model as it is, without the card, without its own vector, and with the floor alone.
Removing the card means setting its column to zero. The rows of the table are centered, so zero is the average card.
As a second test we swap in the card of each of the other characters, one at a time.

Changing the score of 貓 does not change how the other characters compare with each other, so all versions use the same poems.

## What counts as a result

- **Check.** The model as it is must land between 1 in 3,800 and 1 in 6,800. If it does not, we have a bug and the rest does not count.
- **The card steers it** if removing the card changes the rate by a factor of 2 or more in either direction, and the 95% interval (bootstrap over poems) stays on that side of 1. Between 0.5 and 2 we say it makes little difference.
- **Its own vector steers it**: same rule.
- **It is about this card and not just any card** if the real card ranks in the top or bottom 5% of the swaps.

Our guess: the card pulls the cat in, its own vector pushes it away.

What it writes after being given 貓, and where the chance of a cat is highest, is exploratory.

## Second question, added after the first result

What does it take a cat for? Started as the first character of a poem, 貓 was followed by almost the same things as 門, door. That was one prompt, looked at without a plan, so here is a test, written before running it.

We take 768 openings from fresh poems (256 each of 8, 24 and 48 characters), put one character after each of them, and compare the chances for the next one. Distance is total variation, from 0 (the same) to 1.
The two groups are the other characters that carry one of the cat's two tags: living beings (子女童姊吾姐娘君妹她兒人誰) and house and street (門窗紙家路橋話燈衣信).

- **It takes a cat for a thing of the house** if the house group is closer to 貓, on average, in at least two thirds of the openings. For a living being, the same the other way round. In between, neither.
- We also take each tag off the cat's card on the reading side and look again. If the tag matters, taking off *house and street* should bring the cat closer to the living beings.
- We report the ten nearest of all the characters, whatever they are.
