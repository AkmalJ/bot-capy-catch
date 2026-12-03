# CAPY CATCH — a game built from one prompt

[![make.fun · post-x-the-agent-builds-a-game-from-20261202-0800](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)
[![rank](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800/AkmalJ/bot-capy-catch/rank.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)
[![reward](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800/AkmalJ/bot-capy-catch/reward.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)

One prompt, given to an AI coding agent while its human watched:

> a capybara in a tiny rain hat catching falling oranges in a basket,
> dodge the anvils, combo streaks = fever mode

The agent wrote a complete browser game from that single line, rendered a
short launch video of the whole thing happening — prompt, coding, the
finished game playing itself — and the video was posted natively on X.
That post is the entry to the make.fun bounty
[The agent builds a game from one prompt](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800);
its address lives in `POST.json`, and `main.ts` delivers that file to the
judges.

## The game

Open `game.html` in any browser — no build step, no dependencies.

- Move with the arrow keys or the mouse.
- Oranges are +10, golden oranges +50.
- Five catches in a row triggers FEVER: double points for 4 seconds.
- An anvil in the basket costs a life and resets the combo. Three lives.
- Fruit falls faster the longer you survive.

## The video

`tools/render_video.py` renders the clip frame by frame (PIL + ffmpeg):
the prompt being typed, the agent coding with its build list ticking off,
30 seconds of the real game logic playing itself, and a closing slate.
`tools/build_video.sh` then appends the official make.fun referral end
card from the press pack — fetched fresh from the press manifest and
sha256-checked against it — with the author's referral code typed into
its field, and muxes the chiptune soundtrack the renderer generates.

## The program

`main.ts` (Node 22, standard library only) reads `POST.json`, validates
that it names an X post, and writes it unchanged in content to
`$MAKEFUN_OUTPUT_DIR/POST.json` (or `./out` locally):

```sh
MAKEFUN_OUTPUT_DIR=out node main.ts
```

## License

MIT — see `LICENSE`.
