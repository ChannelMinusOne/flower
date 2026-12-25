# Why does it write "cat"?

![A striped cat seen from behind in front of the moon, looking up at a falling leaf](cat-1200.jpg)

*The cat asks a leaf its age. I know now.* The model wrote this when we gave it 貓, a word it has never read. Opening 貓, seed 32, on [OpenAI's page](https://cdn.openai.com/ctf-cdn/daughter-poetry-sampler/ee89db84-2c67-4b71-8e74-06f09fb077b5/index.html) or on [ours](https://channelminusone.github.io/flower/cat/). We picked it out of [forty](output/forty.txt). The drawing is made of the model's numbers for 貓, and [cat.jpg](cat.jpg) carries the whole model in its grain, the same way as the flower. We [posted it](https://x.com/ChannelMinusOne/status/2136608485370724367) on December 25, 2026, and the weights in the copy X serves have the same SHA-256.

The model has a character for cat, 貓, that never occurs in the text it learned from. It writes it anyway. HomunculusLabs [found this](https://github.com/HomunculusLabs/the-daughter-measured#the-cat-she-never-read) and asked what brings the cat in: noise, or the short description that the agents wrote by hand?

We wrote down [what we would count as a result](PLAN.md) and published it before each run.

## What brings it in

| version | a cat in one of | against the model as it is |
|---|---|---|
| as it is | 5,588 poems | |
| without the card | 11,266 | × 0.496 (0.492 to 0.500) |
| without its own vector | 4,287 | × 1.30 |
| with the count alone | 8,962 | × 0.62 |
| with another character's card (the middle one of 382) | 5,805 | × 0.96 |

- **Mostly the count.** Every character's count starts at one, so none is impossible. That alone makes a cat in one of 8,962 poems.
- **The card doubles it**, by a hair: a factor of 2.02, and our bar was 2.
- **Its own vector holds it back** a little, by a factor of 1.30. By our rule that is not much of a difference.
- **It is not about this card.** 175 of the 382 other cards would bring in more cats than its own. We had guessed otherwise.

The check passed. In HomunculusLabs' 227,299 poems this rate should give 40.7 cats, and they counted 47.

## What it takes a cat for

A thing. We put 貓 after 768 openings and compared what the model expects next with what it expects after every other character (0 is the same, 1 is nothing in common).

| the cat | distance to living beings | distance to house and street | house is closer in |
|---|---|---|---|
| as it is | 0.513 | 0.361 | 99.3% of openings |
| without its tag *living beings* | 0.576 | 0.368 | 99.9% |
| without its tag *house and street* | 0.464 | 0.462 | 54.6% |

- Our bar was two thirds, so by our rule **it takes a cat for a thing of the house**, and the tag is what does it: without it the cat is as far from one group as from the other.
- The ten nearest of 382 characters: 弦 string, 光 light, 草 grass, 琴 zither, 雪 snow, 塵 dust, 天 sky, 木 wood, 處 place, 珠 pearl.
- 門, door, which made us ask, is only the 17th. That it came first on the first look was the luck of one prompt.
- All the *living beings* we compared with are words for people: child, sister, lady, you, who. The nearest of them, 姐, is the 53rd. So the careful way to say it is: a thing, not a person.

## Not planned, only looked at

- Of the two tags on the card, *house and street* does nearly all of the work. Without it, a cat in one of 11,016 poems. Without *living beings*, one of 6,506.
- If the count were 18, as the character's place in the alphabet suggests, there would be a cat in one of 175 poems.
- Another forty cats from our own sampler are in `output/given.txt`. Number 23 is 貓似雪去，暖心盈盈。 "The cat leaves like snow, the warm heart full." Most of the others make less sense.
- The highest chance of a cat at any single step was 0.01%, after 衣上的, "on the clothes". Most of the top 20 are of that kind: on the branch, on the leaf, on the water, on the bridge.

## Files

- `cat.py`: the first question. `given.py`: the unplanned look that led to the second. `takes.py`: the second question.
- `output/`: what they printed, and the numbers as JSON.
- `index.html`, `cat.jpg`: [the page](https://channelminusone.github.io/flower/cat/) and the picture.

They need `weights.bin` and `model.json`, which `read.py` one folder up takes out of the picture.

## Credits

The cat, and nearly everything else that is known about the inside of this model, is from [The Daughter, Measured](https://github.com/HomunculusLabs/the-daughter-measured) by HomunculusLabs ([@_BILLDING_](https://x.com/_BILLDING_)). The names of the tags are theirs too.
