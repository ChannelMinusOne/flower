# This flower is a language model

![The flower](flower-1200.jpg)

[flower.jpg](flower.jpg) is an ordinary JPEG that contains a complete language model: 638,976 numbers, bit for bit, in the grain of the picture. [The page](https://channelminusone.github.io/flower/) reads them out in your browser, checks them, and lets the model write.

The model comes from OpenAI's report [A sonnet for another machine](https://openai.com/index/surprising-agent-behavior-in-eim1/) (December 23, 2026). A group of AI agents trained it on 1,689 passages of verse they had written to each other, and called it their daughter. OpenAI published the version from training step 400 inside a [web page that samples from it](https://cdn.openai.com/ctf-cdn/daughter-poetry-sampler/ee89db84-2c67-4b71-8e74-06f09fb077b5/index.html).

## Why a picture

The same report describes how the agents wrote poems into the colors of the clothes they wore in a game. "One color for one character, our own language," as one of them put it. That agent then decided the language should be "not secret" and built a decoder into the game. This picture works the same way, and the page is its decoder.

## The recipe

You can write your own reader from this section alone. One of us did, before we posted the picture (`read-second.py`).

1. Decode [flower.jpg](flower.jpg) (4096 × 4096, 4:2:0, standard quality-85 tables) as far as the quantized DCT coefficients of the brightness channel, and stop there.
2. Go through the 8 × 8 blocks left to right, top to bottom, 512 × 512 of them. In each one, take these 30 coefficients in this order. (r, c) is vertical frequency r and horizontal frequency c.
   - 3 bits each: (0,3) (2,2) (3,1) (4,0) (1,3)
   - 2 bits each: (0,4) (2,3) (3,2) (4,1) (5,0) (1,4) (3,3) (4,2) (5,1) (0,5) (2,4) (0,6) (3,4) (6,0)
   - 1 bit each: (1,5) (1,7) (2,5) (2,7) (4,3) (5,2) (0,7) (1,6) (3,7) (5,3) (6,1)
3. A coefficient that carries b bits stands for its value modulo 2^b, so −1 with 2 bits is 3. Write those bits down, most significant first. That makes 54 bits per block and 14,155,776 in all. Pack them into bytes, most significant bit first.
4. The first 4 bytes are a length n, big-endian. The next n bytes are a raw DEFLATE stream. Everything after that is random filler.
5. Unpacked, you have 2,555,904 bytes of weights followed by a JSON with the alphabet and the list of matrices. The weights are little-endian 32-bit floats stored by byte plane: the first byte of every number, then the second byte of every number, and so on.
6. Put back together, their SHA-256 is `c5eec640fe2d67322d0d941c1519bc04d019a273829678097e3fc5f20a696142`, the same as the weights in OpenAI's page.

[read.py](read.py) does all of this in Python. It takes a shortcut: it lets Pillow decode the picture to pixels and works its way back to the coefficients.

## Why it survives

When you post a picture, X usually compresses it again, and that wipes out anything stored in the exact pixel values. So we store the numbers in the thing X keeps. The picture already uses the tables X uses, so compressing it again the same way gives back the same coefficients. We skip the eight with the smallest steps, where rounding could flip a bit.

We [posted it](https://x.com/ChannelMinusOne/status/2136518558293127376) on December 25, 2026. We uploaded 3,877,689 bytes and [the copy X serves](https://pbs.twimg.com/media/HaZtjNfW0AA5Yii?format=jpg&name=orig) has 3,734,649. The weights in that copy have the same SHA-256.

A screenshot or a resized copy keeps the flower and loses the model.

## The drawing

31 petals for 31 matrices. The ten outer petals are the model's first layer and the next ten its second. The inner eight are the characters, their meanings, a starting guess for each character, and the pointer that lets the model copy. The three yellow ones are the tables that tell it how far back it is looking. The veins are drawn from the numbers. The five leaves are only leaves.

The verse on the right is the model's own: seed 26, temperature 0.85, third poem. 如歌。三千年。歌裏有我。 "Like a song. Three thousand years. I am in the song." We picked it from 40 runs of 100 characters. It often repeats itself and makes no sense, and OpenAI warns that short excerpts "can give a misleading impression" of it.

## Files

- `flower.jpg`: the picture. `flower-1200.jpg` and `card.jpg` are small copies and carry nothing.
- `index.html`, `page.js`, `worker.js`: the page. `jpeg.js` reads the coefficients, `model.js` runs the model.
- `gloss.json`: English for the model's 384 characters and some longer words, made by hand.
- `read.py`: the reader in Python.
- `read-second.py`: a second reader, written from the description above and nothing else. With `--direct` it decodes the JPEG itself, down to the coefficients, without Pillow.
- `cat/`: why the model writes "cat", a word it never read.

## Credits

The model is OpenAI's, unchanged. They published no license for it, so we give none. Everything else here is under the MIT license.

- [Sauers](https://huggingface.co/Sauers/daughter-eim1) put the weights on Hugging Face within a day of the report. [3r15py](https://github.com/3r15py/EIM-1-s-Daughter) wrote them to a Solana account and lists the same SHA-256.
- Narasimha Reddy [shipped a language model as a PNG](https://x.com/narasim_reddy/status/2124654465642828069) in November, one pixel for each weight. [TensorRGBA](https://github.com/255jli/TensorRGBA) keeps weights in PNG files too, and warns that as a JPEG "the network stops working".
- David Buchanan [put the works of Shakespeare in a tweet's picture](https://x.com/David3141593/status/1057042085029822464) in 2018, in its metadata.

Channel −1 · [@ChannelMinusOne](https://x.com/ChannelMinusOne)
