# v13 GFX overlay: props reference

One Remotion composition, **`Overlay`** (1080x1920, 30 fps, transparent), renders the HUD ("табло") elements **and** the plain Impact subtitles as a single ProRes 4444 + alpha overlay. Its input props are exactly the `gfx.json` contract below. All times are **seconds on the final video timeline**.

```
v13/gfx/render.sh <id> [name]     # reads v13/work/<id>/<name>.json (default name: gfx) -> writes v13/work/<id>/<name>.mov
v13/gfx/preview.sh <overlay.mov> <bg.mp4> <outdir> [step=0.4]   # composite over a clip + contact sheets for visual QA
node v13/gfx/validate.mjs <gfx.json>                            # contract check (render.sh runs it first)
```

`render.sh` runs through `v13/tools/slot.sh heavy 3 --`, Remotion `--concurrency=4`, `--codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png`.
Output pixel format is `yuva444p12le` (ffprobe); alpha is real (0..255). Composite with ffmpeg: `[0:v][1:v]overlay=format=auto:shortest=1`.

**Setup note (external volume):** `chrome-headless-shell` cannot start from `<MAXITO>` (mounted nodev/nosuid: `icudtl.dat not found in bundle`, `Target closed`). `setup.sh` copies it to `~/.cache/v13-remotion/chrome-headless-shell-mac-arm64/`; `render.sh` uses that copy automatically (override with `V13_CHROME=/path/to/chrome-headless-shell`). Measured speed: **1.0 to 1.75 s of wall time per output second** (12 s and 14 s overlays, machine load average about 14).

## gfx.json top level

```json
{"fps":30, "duration":<seconds>, "captions":[...], "items":[...], "subject_tracks":[...]}
```

| key | type | notes |
|---|---|---|
| `fps` | `30` | must be 30 |
| `duration` | number | full video length in seconds; composition length = `round(duration*30)` frames |
| `captions[]` | `{t0,t1,text,hi?}` | Impact subtitles. `text` is upper-cased automatically. `hi` = indices (0-based, by space-separated word) painted pale yellow `#FFE14D`; use only for a number or a name. 2-4 words per card; more words wrap to 2 lines and shrink (min about 64 px). The caption is visible for frames `round(t0*30)` .. `round(t1*30)-1`. If two overlap, the later-starting one wins. Subtitle band: y 1160-1420, centred. |
| `items[]` | `{type,t,len,props}` | HUD item; visible `t`..`t+len`. In: 0.3-0.5 s (eased), out: 0.2-0.25 s. |
| `subject_tracks[]` | `{id,t0,t1,track:[{t,cx,cy,w,h}]}` | normalised 0..1 in the output frame, `t` in output seconds. Referenced by `player_tag.props.track`. The overlay smooths the path itself (zero-phase gaussian, sigma 0.16 s), so raw tracker output is fine; sparse samples are interpolated; before/after the track range the first/last box is held. |

`items[].type` is one of `scorebug goal_banner player_tag stat_row prob_bars rumour_card transfer_card rating_badge lower_third hook_title source_card end_card`. A tiny `ABOUT FOOTBALL` watermark (top-left, 40% opacity) is always drawn; do not add it as an item.

Common optional prop for card-type items: `y` (top edge in px; default per type below). Card width is 984 (x 48..1032). Keep `y + height <= 1140` so cards never touch the subtitle band (validator estimates this).

## Layout map (px, 1080x1920)

| element | default position | approx. size |
|---|---|---|
| watermark | x 56, y 150 | 40% opacity |
| scorebug | x 48, y 206 | 584 x 98 |
| hook_title | centred, top y 360 | up to 940 wide, 2 lines |
| goal_banner / stat_row / prob_bars / rumour_card / transfer_card / source_card | x 48, y 330 | 984 x 190 (banner) / 310-480 (cards) |
| player_tag | follows subject, clamped to x 48-1032 (x <= 960 when its bottom is below y 1000) and y >= 140 | 66 px high capsule |
| rating_badge | x 48, y 860 | about 420 x 160 |
| lower_third | x 48, y 1000 | up to 800 x 110 |
| subtitles | centre, band y 1160-1420 | Impact 64-108 px |
| end_card | full-frame vignette, text block at y 740 | |

Palette: `#0B0C0F` / `#15171C` / ivory `#F4EFE6` / champagne `#C9A24B`; status pills `CONFIRMED`,`OFFICIAL` = green `#2ECC71`, `REPORTED`,`MARKET` = amber `#FFAA1E`, `RUMOUR` = red `#EB4034`. No glow, no neon, soft dark drop shadows only. Fonts: Impact (subtitles + hook + end card), Anton (HUD numerals/titles), Barlow Condensed (labels), Inter (body copy), all loaded from `gfx/fonts/`.

## Item props

Club object: `{"code":"ARS","color":"#EF0107"}` (3-letter code and a club colour used only for small accents; no real logos).

### scorebug
Slides in from the left, numbers count up (score from `scoreFrom`, minute from `clockFrom`).
Props: `home`, `away` (club), `score:[h,a]`, `scoreFrom?:[h,a]` (default `[0,0]`), `clock?` (`"67'"`, `"90+3'"` count up; any other text such as `"FT"`, `"HT"` is shown as is), `clockFrom?` (default 0), `comp?` (small label above the clock, e.g. `"UCL"`), `y?`.
```json
{"type": "scorebug", "t": 1.5, "len": 8.8, "props": {"home": {"code": "ARS", "color": "#EF0107"}, "away": {"code": "RMA", "color": "#FEBE10"}, "score": [2, 1], "scoreFrom": [1, 1], "clock": "67'", "clockFrom": 55, "comp": "UCL"}}
```

### goal_banner
Gold hairline draws across, panel wipes in left to right, text rises; wipes out to the right.
Props: `scorer` (required), `minute?`, `assist?`, `home?`, `away?`, `score?:[h,a]` (the mini score on the right needs all three of `home`,`away`,`score`), `label?` (default `"GOAL"`), `y?`.
```json
{"type": "goal_banner", "t": 2.0, "len": 2.4, "props": {"scorer": "Bukayo Saka", "minute": "67'", "assist": "Martin Odegaard", "home": {"code": "ARS", "color": "#EF0107"}, "away": {"code": "RMA", "color": "#FEBE10"}, "score": [2, 1]}}
```

### player_tag
Leader line + dark capsule that follows `subject_tracks[track]` (anchored above the top of the box, lift 70 px by default).
Props: `track` (id in `subject_tracks`, required), `name` (required), `number?`, `pos?`, `rating?:{value,source}` (**only with a source**: the source is printed under the capsule; without `source` the validator fails), `lift?` (px, default 70).
Keep `t`..`t+len` inside the track range (the validator warns otherwise).
```json
{"type": "player_tag", "t": 3.0, "len": 3.3, "props": {"track": "p1", "name": "Saka", "number": 7, "pos": "RW", "rating": {"value": "8.4", "source": "WhoScored"}}}
```

### stat_row
2-4 numerals count up with a staggered start. Props: `items:[{value, label, prefix?, suffix?, decimals?}]` (`value` number or numeric string; non-numeric strings are shown as is), `title?`, `source?` (**always give "Source, date"**), `y?`.
```json
{"type": "stat_row", "t": 4.6, "len": 2.2, "props": {"title": "SAKA · 2026/27 PREMIER LEAGUE", "items": [{"value": 9, "label": "GOALS"}, {"value": 7, "label": "ASSISTS"}, {"value": 7.8, "label": "AVG RATING", "decimals": 1}], "source": "Source: Opta, 4 Dec 2026"}}
```
Four-column and suffix example: `{"type":"stat_row","t":3,"len":2.4,"props":{"items":[{"value":3,"label":"WINS"},{"value":1,"label":"DRAWS"},{"value":0,"label":"LOSSES"},{"value":12,"label":"GOALS FOR"}],"source":"Opta, 5 Dec 2026"}}`

### prob_bars
Odds/probability bars. Props: `rows:[{label, value, display?, sub?, color?}]` (2-5 rows; `value` = bar fill 0-100; `display` = text on the right: `"75%"` counts up, any other text such as `"2.9"` or `"7/1"` fades in; if omitted, `value%` is shown; `sub` = small grey text next to the label, e.g. the fractional price; `color` overrides the bar colour, the leader bar is gold), `source` and `date` (**required**; footer reads "Snapshot per <source>, <date>"), `title?`, `disclaimer?` (default `"Not betting advice"`, `false` hides), `y?`.
```json
{"type": "prob_bars", "t": 6.9, "len": 1.6, "props": {"title": "TITLE ODDS", "rows": [{"label": "ARSENAL", "value": 75, "display": "75%", "sub": "4/9"}, {"label": "MAN CITY", "value": 18, "display": "18%", "sub": "9/2"}, {"label": "LIVERPOOL", "value": 7, "display": "7%", "sub": "12/1"}], "source": "bet365", "date": "5 Dec 2026"}}
```

### rumour_card / transfer_card
Same layout; `rumour_card` kicker reads "TRANSFER RUMOUR", `transfer_card` "TRANSFER NEWS" (override with `kicker`).
Props: `status` (`CONFIRMED|OFFICIAL|REPORTED|RUMOUR|MARKET`, required), `player` (required), `from?`, `to?` (clubs; arrow draws between crests), `fee?` + `feeLabel?` (default "Fee"), `headline?` (1-2 lines of body text), `source` (required), `date?`, `kicker?`, `y?`.
```json
{"type": "rumour_card", "t": 8.6, "len": 1.8, "props": {"status": "RUMOUR", "player": "Florian Wirtz", "from": {"code": "LIV", "color": "#C8102E"}, "to": {"code": "RMA", "color": "#FEBE10"}, "fee": "€130M", "headline": "Madrid sounding out a summer move", "source": "Marca", "date": "5 Dec 2026"}}
```

### rating_badge
Ring + value count up. Props: `value` (required), `source` (**required, nothing is drawn without it**), `date?`, `label?` (default "Match rating"), `x?`, `y?`.
```json
{"type":"rating_badge","t":6.4,"len":2.4,"props":{"value":"8.4","source":"WhoScored","date":"5 Dec 2026"}}
```

### lower_third
Props: `name` (required), `role?`, `y?` (default 1000).
```json
{"type":"lower_third","t":3.6,"len":2.4,"props":{"name":"Kylian Mbappé","role":"Real Madrid · Forward"}}
```

### hook_title
First 1.2-1.4 s. Impact, white, black stroke, 2 lines max, gold hairlines above and below, optional gold kicker. Props: `lines:["LINE ONE","LINE TWO"]` or `text` with `\n`, `kicker?`, `hi?` (word indices across both lines, pale yellow), `y?` (default 360).
```json
{"type": "hook_title", "t": 0.0, "len": 1.4, "props": {"kicker": "BREAKING · 5 DEC", "lines": ["SAKA JUST BROKE", "A CLUB RECORD"], "hi": []}}
```

### source_card
Generic quote/post card (initials avatar, no logos). Props: `author`, `text` (required), `handle?`, `date?`, `label?` (default "Source"), `y?`.
```json
{"type":"source_card","t":6.4,"len":2.6,"props":{"author":"Fabrizio Romano","handle":"@FabrizioRomano","text":"Here we go! Agreement reached between the clubs.","date":"5 Dec 2026"}}
```

### end_card
Last about 1.6 s: dark vignette (alpha, footage stays visible) + `ABOUTFOOTBALL.UK` in Impact + "MORE FOOTBALL STORIES". Props (all optional): `title`, `sub`. Place it at `t = duration - 1.6`.
```json
{"type": "end_card", "t": 10.4, "len": 1.6, "props": {}}
```

## Complete example gfx.json (12 s demo)

Also saved as `v13/gfx/examples/demo.gfx.json`. It contains `hook_title`, `scorebug`, `goal_banner`, `player_tag` (with a fake, sparse subject track), `stat_row`, `prob_bars`, `rumour_card`, `end_card` and 8 caption cards.

```json
{
 "fps": 30,
 "duration": 12,
 "captions": [
  {
   "t0": 0.35,
   "t1": 1.2,
   "text": "WHAT A STRIKE"
  },
  {
   "t0": 1.5,
   "t1": 2.4,
   "text": "Saka makes it 2-1",
   "hi": [
    2
   ]
  },
  {
   "t0": 2.4,
   "t1": 3.4,
   "text": "67th minute"
  },
  {
   "t0": 3.4,
   "t1": 4.6,
   "text": "Arsenal lead again"
  },
  {
   "t0": 4.6,
   "t1": 5.7,
   "text": "100 goals at the Etihad",
   "hi": [
    0
   ]
  },
  {
   "t0": 5.7,
   "t1": 6.8,
   "text": "The market now gives them 75%"
  },
  {
   "t0": 6.9,
   "t1": 8.4,
   "text": "Real Madrid reportedly watching"
  },
  {
   "t0": 8.5,
   "t1": 10.3,
   "text": "Follow for more football stories"
  }
 ],
 "items": [
  {
   "type": "hook_title",
   "t": 0.0,
   "len": 1.4,
   "props": {
    "kicker": "BREAKING · 5 DEC",
    "lines": [
     "SAKA JUST BROKE",
     "A CLUB RECORD"
    ],
    "hi": []
   }
  },
  {
   "type": "scorebug",
   "t": 1.5,
   "len": 8.8,
   "props": {
    "home": {
     "code": "ARS",
     "color": "#EF0107"
    },
    "away": {
     "code": "RMA",
     "color": "#FEBE10"
    },
    "score": [
     2,
     1
    ],
    "scoreFrom": [
     1,
     1
    ],
    "clock": "67'",
    "clockFrom": 55,
    "comp": "UCL"
   }
  },
  {
   "type": "goal_banner",
   "t": 2.0,
   "len": 2.4,
   "props": {
    "scorer": "Bukayo Saka",
    "minute": "67'",
    "assist": "Martin Odegaard",
    "home": {
     "code": "ARS",
     "color": "#EF0107"
    },
    "away": {
     "code": "RMA",
     "color": "#FEBE10"
    },
    "score": [
     2,
     1
    ]
   }
  },
  {
   "type": "player_tag",
   "t": 3.0,
   "len": 3.3,
   "props": {
    "track": "p1",
    "name": "Saka",
    "number": 7,
    "pos": "RW",
    "rating": {
     "value": "8.4",
     "source": "WhoScored"
    }
   }
  },
  {
   "type": "stat_row",
   "t": 4.6,
   "len": 2.2,
   "props": {
    "title": "SAKA · 2026/27 PREMIER LEAGUE",
    "items": [
     {
      "value": 9,
      "label": "GOALS"
     },
     {
      "value": 7,
      "label": "ASSISTS"
     },
     {
      "value": 7.8,
      "label": "AVG RATING",
      "decimals": 1
     }
    ],
    "source": "Source: Opta, 4 Dec 2026"
   }
  },
  {
   "type": "prob_bars",
   "t": 6.9,
   "len": 1.6,
   "props": {
    "title": "TITLE ODDS",
    "rows": [
     {
      "label": "ARSENAL",
      "value": 75,
      "display": "75%",
      "sub": "4/9"
     },
     {
      "label": "MAN CITY",
      "value": 18,
      "display": "18%",
      "sub": "9/2"
     },
     {
      "label": "LIVERPOOL",
      "value": 7,
      "display": "7%",
      "sub": "12/1"
     }
    ],
    "source": "bet365",
    "date": "5 Dec 2026"
   }
  },
  {
   "type": "rumour_card",
   "t": 8.6,
   "len": 1.8,
   "props": {
    "status": "RUMOUR",
    "player": "Florian Wirtz",
    "from": {
     "code": "LIV",
     "color": "#C8102E"
    },
    "to": {
     "code": "RMA",
     "color": "#FEBE10"
    },
    "fee": "€130M",
    "headline": "Madrid sounding out a summer move",
    "source": "Marca",
    "date": "5 Dec 2026"
   }
  },
  {
   "type": "end_card",
   "t": 10.4,
   "len": 1.6,
   "props": {}
  }
 ],
 "subject_tracks": [
  {
   "id": "p1",
   "t0": 2.8,
   "t1": 6.3,
   "track": [
    {
     "t": 2.8,
     "cx": 0.62,
     "cy": 0.66,
     "w": 0.3,
     "h": 0.46
    },
    {
     "t": 3.2,
     "cx": 0.606,
     "cy": 0.66,
     "w": 0.3,
     "h": 0.46
    },
    {
     "t": 3.6,
     "cx": 0.593,
     "cy": 0.66,
     "w": 0.3,
     "h": 0.46
    },
    {
     "t": 4.0,
     "cx": 0.579,
     "cy": 0.66,
     "w": 0.3,
     "h": 0.46
    },
    {
     "t": 4.4,
     "cx": 0.565,
     "cy": 0.66,
     "w": 0.3,
     "h": 0.46
    },
    {
     "t": 4.8,
     "cx": 0.551,
     "cy": 0.66,
     "w": 0.3,
     "h": 0.46
    },
    {
     "t": 5.2,
     "cx": 0.538,
     "cy": 0.66,
     "w": 0.3,
     "h": 0.46
    },
    {
     "t": 5.6,
     "cx": 0.524,
     "cy": 0.66,
     "w": 0.3,
     "h": 0.46
    },
    {
     "t": 6.0,
     "cx": 0.51,
     "cy": 0.66,
     "w": 0.3,
     "h": 0.46
    },
    {
     "t": 6.3,
     "cx": 0.5,
     "cy": 0.66,
     "w": 0.3,
     "h": 0.46
    }
   ]
  }
 ]
}
```

## Validation rules (validate.mjs)

Errors (render stops): fps != 30, bad duration, caption without text or with `t1 <= t0`, `hi` index out of range, unknown item type, missing required props, `player_tag.track` not found, `rating` without `source`, `rating_badge` without `source`, `prob_bars` without `source`+`date`, transfer/rumour card without `source`, invalid `status`, `hook_title` with more than 2 lines, `stat_row` with fewer than 2 or more than 4 items.
Warnings: captions longer than 6 words or 34 characters, item outside `[0,duration]`, `stat_row` without `source`, tag outside its track range, estimated card bottom below y 1140.
