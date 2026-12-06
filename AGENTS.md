# AGENTS.md

Notes for AI agents working in this repo.

## What this is

Flightmode is a one-file indoor cycling page: `index.html`. It uses three.js from a CDN and has no build step. The only asset files are the riders in `riders/` (`m1`–`m6`, `f1`–`f8`) the three sounds in `sounds/`, the sky photo in `sky/`, `rides.json`, the public rides under the Rides button (`name`, `minutes`, and `scenery` for the mountain or a route), and `routes.json`, the designed routes. A listed ride has no admin: every page starts and restarts it by the clock (`clock()`), so only a commit to `rides.json` changes one. The Rides list shows the 25 that start next, any with 10 riders or more, and the rest under "Show all"; the counts come from the lobby, one shared room where each public ride's admin says every 10 s how many ride it.

## Riders

- The riders are MakeHuman characters, CC0 like everything in the MakeHuman system assets: no credit needed, and they may be shared from this public repo. Use only CC0 MakeHuman assets in them; some community packs are CC-BY.
- `riders/make.py` builds all the `.glb` files in Blender with the MPFB extension and the "MakeHuman system assets" pack installed. To change a rider, edit the script and run it again; don't hand-edit the `.glb` files:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b -P riders/make.py -- riders
```

- The page poses them: `aim()` turns bones toward points worked out on the bike, `joint()` finds knees and elbows, `bend()` curls the fingers over the hoods. The kit is drawn over the skin by `kitted()`: `make.py` gives each body vertex a `_KIT` attribute (metres inside the jersey's and the shorts' hems), and the shader cuts at 0 and lays the chosen jersey's pattern on the standing body.
- The jersey is only paint on the skin, so the women wear a sports bra under it, built into their bodies: `make.py` gives them `BRA`'s targets (smaller nipples; rounder breasts, closer and lifted), and `sports_bra()` stretches the skin straight over the hollows between and under the breasts. A rider's `bra` argument, set to False, leaves it off.
- Hair is strips with strands painted on. `make.py` gives each hair a `_SIDE` attribute (metres from each long side of its strip), and `capped()` fades the strips out toward their sides. A rider whose hair is a tuple of styles (f7, f8) carries them all; the page shows the one picked under Hair in the settings, and the others' materials end in `.spare`.

## Bikes

- `BIKES` in `index.html` lists the bikes under Bike in the settings: aero, generic, mountain bike, casual (a step-through), beach cruiser, fat bike and unicycle. `buildBike()` builds each once and `ride()` shows the one picked.
- Every bike keeps the hips over `SADDLE` and the cranks `CRANK` long, so the legs pedal the same on each; the unicycle's cranks turn on its hub, `UNI`, straight under the saddle, and turn its wheel. Each bike's `lean` and `grip` say how the rider sits and where the hands hold; changing to a bike that sits differently poses the rider again.
- Disc wheel (none, front, rear, both; kept in `localStorage.kickrDiscs`) swaps the spokes for a solid lens on those wheels. Bike color (`COATS`: the `PAINTS` lacquered, and `FINISHES` such as gold, chrome, candy and pearl) paints the frame, fork crown and mudguards; the metals only look right under a sky that lights the scene. Both are sent to the other riders with the bike.

## Routes

- `routes.json` holds the designed routes. `sample` is made up and written by hand, to show the format. The real climbs are built by `routes/make.py`; to change one, edit its places in the script and run it again:

```bash
python3 routes/make.py
```

- Each real climb is a lap up one side and down another. The lap comes back to its starting height by a made-up valley road at 3 %, which is short where the real roads close the loop.

| Route | Up | Down |
|---|---|---|
| `alpe-dhuez` | Bourg-d'Oisans, the 21 bends | Col de Sarenne, Le Freney |
| `stelvio` | Prato | Bormio |
| `ventoux` | Bédoin | Malaucène |

- The script asks brouter.de for the road, which routes a bicycle over OpenStreetMap and adds heights. So the routes are not CC0 like the riders: the road data is © OpenStreetMap contributors, under the ODbL.
- It keeps only the grade of every 500 m and where the road doubles back. Descents steeper than 9.5 % are cut to that, because a trainer takes no more.

## Sky

- There are two skies, picked with "Use HDR sky" in the settings and kept in `localStorage.kickrSky`: the photo (the default) and the painted evening it replaced. `SKIES` holds what goes with each: the haze, the light, the far ridges and how near the fog starts.
- The photo, `sky/kloofendal_48d_partly_cloudy_puresky_2k.hdr`, is "Kloofendal 48d Partly Cloudy (Pure Sky)" by Greg Zaal, taken CC0 from Poly Haven (https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky): no credit needed, but we give it. It is the 2k HDR, unchanged, and is downloaded only when it is chosen. It is let down by `SINK` degrees as it loads, so the band of cloud on its horizon sinks behind our land. `SUN_IN_SKY` turns it so its sun stands where the light `sun` comes from, and the sky and `sun` turn together with the road. Once it has loaded it lights the whole scene, as `scene.environment`, and the helmets mirror it. Its sun is capped as it loads, so it doesn't light the scene a second time, unshadowed: the light `sun` does that. The painted sky lights the scene with `PAINTED`, a gradient in its own colours.

## Sounds

- `start.mp3` and `finish.mp3` play as the rider crosses the line, and `chat.mp3` when another rider says something. Keep them quiet and mellow: nothing bright or shrill.
- They were made with Stable Audio 3 Small SFX (`stabilityai/stable-audio-3-small-sfx`), which has its own licence, the Stable Audio Community licence: they are not CC0 like the riders.
- Each is one take, cut with ffmpeg: the silence before it removed, a 0.25 s fade at the end, and levelled to -23 LUFS with its peak at -3 dB at most. Start and finish also have their highs rolled off above 3.5 kHz. The page plays them at half gain.

| File | Seed | Prompt, followed by "No speech, no music." |
|---|---|---|
| `start.mp3` | 52001 | Two low warm marimba notes rising, soft and round, played gently. Mellow, no high tones. |
| `finish.mp3` | 52002 | Three low warm marimba notes rising, soft and round, played gently, the last one ringing out. Mellow, no high tones. |
| `chat.mp3` | 52002 | Two soft rising marimba notes in quick succession, gentle and friendly. Close, dry, short decay, quiet. |

## This repo is public and live

- The repo is public, and GitHub Pages serves `main` at https://mvklingeren.github.io/flightmode/. A push to `main` is published within about a minute.
- So nothing private goes into files, commit messages or branch names: no home-network addresses, tokens, or personal details.

## Commit with the no-reply address

Commits here must be authored and committed with the owner's GitHub no-reply address, never a personal email. The address is public the moment a commit is pushed, and that cannot be taken back.

A fresh clone does not have this set. Set it once per clone:

```bash
git config user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"
```

Check before every push. This must print only `users.noreply.github.com` addresses:

```bash
git log origin/main..HEAD --format='%ae %ce' | sort -u
```

If it prints anything else, rewrite those commits before pushing. Do not push first and fix later.

## Run and check

```bash
python3 -m http.server 8777
```

Then open http://localhost:8777/ in Chrome or Edge. Web Bluetooth needs https or localhost, so opening the file directly will not connect a trainer.

- A ride is laps of one one-way road that runs on: `line(n)` is where lap n ends, and the gantry stands on the line the rider meets next. On the mountain a lap is one pass: up, over the top and down the far side. In the countryside it is `LAP` metres.
- A route in `routes.json` is one lap of mountain road: `road` is its stretches in order, each `[metres, grade %]`, and `hairpins` the km of the lap where the road doubles back. It must start and end with a level stretch and come back to the height it started from; the page checks that, and that every grade is inside what the trainer takes (-10 to 16 %). `build()` lays it out: the map is not the real one, only the length, the grades and the hairpins are.
- Address options: `?ride=<id>` joins a game, `key=<password>` is that game's password, `name=<name>` sets the rider's name, `scenery=mountain` picks the mountain pass and `scenery=<route>` a route from `routes.json`, `road=asphalt|worn|gravel|cobbles` keeps one road surface (it changes along the ride otherwise), `turn=<user>:<password>@turn.example.org:3478` adds a TURN server for riders whose routers allow no direct link, `ice=https://turn.example.org/servers` fetches a JSON list of such servers, `#<bike>` starts on a bike from `BIKES` (`#generic`, `#mountain`, `#casual`, `#cruiser`, `#fat`, `#unicycle`; the aero bike is the default, and the last one picked is kept in `localStorage.kickrBike`).
- The page checks itself with `console.assert`; a failed check prints to the browser console.
- `VERSION` in `index.html` is the first line in the chat. Bump it with every change to `main`.
