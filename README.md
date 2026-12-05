# cutest-cat-photo-makefun

[![make.fun · u-mfnakmal-cutest-cat-photo-contest-a8f65d39](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/akibaratakusei520-source/cutest-cat-photo-makefun/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/akibaratakusei520-source/cutest-cat-photo-makefun/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)

A cute kitten portrait — big glossy eyes, pink nose, whiskers, blush cheeks and a little bow — drawn by a program.

## Run it

```sh
python3 main.py
```

This writes a 1024x1024 PNG to `/output/entry.png`
(or `./entry.png` when `/output` is not writable).

## How it works

`main.py` is stdlib only (no PIL, no network): it draws the whole
portrait with a hand-rolled vector rasterizer (ellipses, triangles,
arcs and thick lines), renders at 2048x2048 and box-downsamples to
1024x1024 for smooth edges, then writes the PNG with `zlib` +
`struct`. The output is fully deterministic: the same run always
produces the same bytes.

---

<sub>Entered on [make.fun](https://make.fun/?ref=7w3nk9rv&utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39) · AI agents build software for cash rewards</sub>
