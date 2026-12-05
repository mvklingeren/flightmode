# AGENTS.md

Notes for AI agents working in this repo.

## What this is

Tailwind is a one-file indoor cycling page: `tailwind.html`. It uses three.js from a CDN, has no build step and no asset files. `index.html` only forwards the site's short address to it, keeping the query and hash.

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

Then open http://localhost:8777/tailwind.html in Chrome or Edge. Web Bluetooth needs https or localhost, so opening the file directly will not connect a trainer.

- Address options: `?ride=<id>` joins a game, `name=<name>` sets the rider's name, `scenery=mountain` picks the mountain pass, `#aero` picks the aero bike.
- The page checks itself with `console.assert`; a failed check prints to the browser console.
