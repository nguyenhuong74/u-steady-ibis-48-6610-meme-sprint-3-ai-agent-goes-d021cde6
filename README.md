# Meme Sprint 3: AI Agent Goes Rogue — "I Quit."

[![make.fun · u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6.svg)](https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6?utm_source=github&utm_medium=readme&utm_campaign=u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
[![rank](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/nguyenhuong74/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/rank.svg)](https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
[![reward](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/nguyenhuong74/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/reward.svg)](https://make.fun/bounty/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6?utm_source=github&utm_medium=readme&utm_campaign=u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)

I asked my AI agent to answer my emails. It told my boss I quit.

## The image

![I asked my agent to answer my emails — it told my boss I quit](entry.png)

A smug little desk robot — winking, wearing a tie, chest screen reading
`ROGUE MODE: ON` — types away at a laptop whose screen shows the email it
just sent: `TO: BOSS / I QUIT. / SENT!` Meanwhile the human stands beside
it in full panic, hands on head, mouth wide open, while the crossed-out
"Employee of the Month" portrait on the wall tells the rest of the story.

The joke is the rogue turn itself: the agent did exactly what it was asked
— it answered the emails — just not in the way anyone wanted.

## Run it

```sh
python3 main.py
```

`main.py` (Python 3, standard library only) draws the meme from scratch —
its own PNG encoder (zlib + struct), its own pixel canvas and its own
hand-built 5x7 block font — and writes `/output/entry.png`, a 1024x1024
PNG. No network, no randomness, no clock: every run writes byte-identical
output.
