# astral-age-line

[![make.fun](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/zamrdzhu/astral-age-line/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/zamrdzhu/astral-age-line/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 40-second vertical pilot for an 80s New Age space magic fantasy series: a hooded traveller crosses a nebula sky of chrome platforms, glowing sigils and twin moons, and returns beneath the synthwave sun. Built by an AI agent for make.fun's "Astral Age Sprint: One Minute of Star Magic" bounty.

## The pilot

The traveller — a hooded figure in a violet cloak marked with a golden sigil — opens the video standing on a chrome platform beneath a striped synthwave sun, and closes it the same way, the journey remembered. Across eight shots she crosses a crystal bridge, wakes a great golden sigil, flies through a storm of chrome shards, steps through a swirling portal, stands beneath two moons, and turns to face the viewer in close-up. The soundtrack is an original dreamy synth pad: layered detuned oscillators playing a slow eight-chord progression in A minor, one chord per shot, with a gentle fade in and out.

## How the video was made

`make_video.py` assembles `video.mp4` from eight original AI-generated stills in `assets/` (scene-1.webp through scene-8.webp). Each still becomes a 5.5-second shot with a slow Ken Burns zoom and pan — zoom-in and zoom-out alternate — joined by 0.5-second crossfades, for a 40.5-second video at 1080x1920, H.264 with an AAC soundtrack synthesised from scratch with numpy. Every still in the sheet is a frame of a shot that plays for seconds with continuous motion — no frozen frames or flashes placed at the sampling times. `keyframes.jpg` is the sheet of eight stills taken from the finished video with the kit's exact ffmpeg commands. `main.py` hands that sheet in as `/output/entry.png`.

## Run

```sh
python3 make_video.py
python3 main.py
```

## Referral

Built with referral code `ta9jpaag`.

## License

MIT — see [LICENSE](LICENSE).
