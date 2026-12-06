# AGENTS.md

Notes for AI agents working in this repo.

## What this is

Flightmode is a one-file indoor cycling page: `index.html`. It uses three.js from a CDN and has no build step. The only other files are the riders in `riders/` (`m1`–`m6`, `f1`–`f8`) and `rides.json`, the public rides under the Rides button: `name`, `minutes`, and `scenery` for the mountain. A listed ride has no admin: every page starts and restarts it by the clock (`clock()`), so only a commit to `rides.json` changes one.

## Riders

- The riders are MakeHuman characters, CC0 like everything in the MakeHuman system assets: no credit needed, and they may be shared from this public repo. Use only CC0 MakeHuman assets in them; some community packs are CC-BY.
- `riders/make.py` builds all the `.glb` files in Blender with the MPFB extension and the "MakeHuman system assets" pack installed. To change a rider, edit the script and run it again; don't hand-edit the `.glb` files:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b -P riders/make.py -- riders
```

- The page poses them: `aim()` turns bones toward points worked out on the bike, `joint()` finds knees and elbows, `bend()` curls the fingers over the hoods. The kit is drawn over the skin by `kitted()`: `make.py` gives each body vertex a `_KIT` attribute (metres inside the jersey's and the shorts' hems), and the shader cuts at 0 and lays the chosen jersey's pattern on the standing body.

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

- Address options: `?ride=<id>` joins a game, `key=<password>` is that game's password, `name=<name>` sets the rider's name, `scenery=mountain` picks the mountain pass, `turn=<user>:<password>@turn.example.org:3478` adds a TURN server for riders whose routers allow no direct link, `ice=https://turn.example.org/servers` fetches a JSON list of such servers, `#generic` picks the generic bike (the aero bike is the default).
- The page checks itself with `console.assert`; a failed check prints to the browser console.
- `VERSION` in `index.html` is the first line in the chat. Bump it with every change to `main`.
