# AGENTS.md

Notes for AI agents working in this repo.

## What this is

Flightmode is a one-file indoor cycling page: `index.html`. It uses three.js from a CDN and has no build step. The only asset files are the riders in `riders/` (`m1`–`m6`, `f1`–`f8`) the three sounds in `sounds/`, and `rides.json`, the public rides under the Rides button: `name`, `minutes`, and `scenery` for the mountain. A listed ride has no admin: every page starts and restarts it by the clock (`clock()`), so only a commit to `rides.json` changes one.

## Riders

- The riders are MakeHuman characters, CC0 like everything in the MakeHuman system assets: no credit needed, and they may be shared from this public repo. Use only CC0 MakeHuman assets in them; some community packs are CC-BY.
- `riders/make.py` builds all the `.glb` files in Blender with the MPFB extension and the "MakeHuman system assets" pack installed. To change a rider, edit the script and run it again; don't hand-edit the `.glb` files:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b -P riders/make.py -- riders
```

- The page poses them: `aim()` turns bones toward points worked out on the bike, `joint()` finds knees and elbows, `bend()` curls the fingers over the hoods. The kit is drawn over the skin by `kitted()`: `make.py` gives each body vertex a `_KIT` attribute (metres inside the jersey's and the shorts' hems), and the shader cuts at 0 and lays the chosen jersey's pattern on the standing body.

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

- A ride is laps of one road: out on the right to the far turn (`FAR`), back on the other side under FINISH, round again behind the start (`HOME`). On the mountain the far turn is on the first top.
- Address options: `?ride=<id>` joins a game, `key=<password>` is that game's password, `name=<name>` sets the rider's name, `scenery=mountain` picks the mountain pass, `road=asphalt|worn|gravel|cobbles` keeps one road surface (it changes along the ride otherwise), `turn=<user>:<password>@turn.example.org:3478` adds a TURN server for riders whose routers allow no direct link, `ice=https://turn.example.org/servers` fetches a JSON list of such servers, `#generic` picks the generic bike (the aero bike is the default).
- The page checks itself with `console.assert`; a failed check prints to the browser console.
- `VERSION` in `index.html` is the first line in the chat. Bump it with every change to `main`.
