# Riding together

How rides, passwords, the public ride list and the cheat check work in Flightmode. Everything here is in `index.html` and `rides.json`; there is no server.

## Three ways to ride

| | Solo | Your own ride | Public ride |
|---|---|---|---|
| How you get in | Open the page and close the ride list | `/ride <name>` or `?ride=<name>` | Pick one from the ride list |
| Who starts it | Nobody, you just ride | The admin: the first rider in | The clock |
| Password | – | Optional | None |
| When it ends | Never | Never | After its minutes, then it starts again |

## Joining a ride

There are three ways in, and they all end at the same address, `?ride=<name>`:

- **The ride list.** Opening the page without `?ride=` shows the public rides on a panel over the screen. Click one to join it. Esc closes the panel and you ride alone; the Rides button opens it again.
- **The chat.** `/ride sunday` joins the ride called `sunday`, or starts it if nobody is there. `/ride` alone says which ride you are in.
- **A link.** Everyone who opens the same `?ride=<name>` address is in the same ride.

Things to know about `/ride`:

- A name typed in the chat is one word. Anything after it is the password.
- The whole line is at most 50 characters, like every chat line.
- On a solo ride `ride sunday` works without the `/`. In a ride the `/` is required, so that "ride on" is still a chat line.
- Joining loads the page again, and a connected trainer then needs one click to connect again.

## How riders find each other

The browsers talk to each other directly over WebRTC. [Trystero](https://github.com/dmotz/trystero) introduces them through public Nostr relays; after that no relay sees the ride.

A ride's room is its name plus a short code for the road, so riders on the countryside and riders on the mountain pass never share a room, even under the same name. Riders behind a strict router need a TURN server; see the address options in `AGENTS.md`.

## Your own ride: the admin

In a ride that is not on the public list, the first rider in is the admin.

- Everyone waits at the start until the admin starts a countdown (10 seconds to 5 minutes). The admin can also override it and start at once.
- When the admin leaves, another rider takes over, and a running countdown carries on.
- The admin's page also keeps the directory: it tells each rider who is around them, so a page draws at most 32 other riders however large the ride is.

## A ride with a password

`/ride sunday secret`, or `&key=secret` in the address, joins the ride `sunday` with the password `secret`.

- **Who sets it:** whoever starts the ride with it. Nobody stores it.
- **How it is enforced:** the password is part of the key the riders use to find each other. A rider without it cannot decrypt the others' connection offers, so they never link up, whatever their page does.
- **Wrong or missing password:** that rider rides alone, and the chat says that someone in the ride has another password.
- **Same name, no password:** that is a different ride. No server owns the names.
- **Not possible:** adding or changing the password of a ride that is under way.
- **Where it shows:** in the address bar, and it is sent to the web host as part of the address. Treat it as a door latch, not a vault.

## Public rides

### The list

`rides.json` is the list. Each ride has a name, a length in minutes, and `"scenery": "mountain"` if it is on the mountain pass:

```json
[
  { "name": "country-20-easy", "minutes": 20 },
  { "name": "mountain-45-brisk", "minutes": 45, "scenery": "mountain" }
]
```

To add, change or remove a public ride, commit to `rides.json` on `main`. The live site follows within about a minute.

The 48 rides in the list are 2 sceneries × 6 lengths × 4 paces. The pace word (`easy`, `steady`, `brisk`, `fast`) is only part of the name. Nothing enforces it.

### The clock

A public ride has no admin. It runs in rounds: the ride, then a wait at the start, then the ride again, forever.

| Length | Wait after it | One round |
|---|---|---|
| Under 30 minutes | 2 minutes | length + 2 |
| 30 minutes or more | 5 minutes | length + 5 |

Every page works out where the ride is from its own computer's clock: the time since 1 January 1970, divided into rounds. A 20 minute ride starts whenever that time is a multiple of 22 minutes. Because every page does the same sum, nobody has to start the ride and nobody can hold it up.

Two consequences:

- All rides of the same length start at the same moment.
- Riders set off as far apart as their computers' clocks are, which is usually well under a second.

### During a public ride

- **At the start:** the lobby shows the countdown to the next start. There are no start buttons.
- **Joining late:** you are placed just behind the riders already there, riding the same way. The status line shows the time left.
- **When it is over:** everyone is put back at the start, the chat says how far you rode, and the countdown runs again.

A public name joined with a password is not the public ride. It is a private ride like any other, with an admin.

### Who is the admin of a public ride

Nobody in the ride. The list is, and only someone who can commit to `rides.json` can change it.

- A start sent by another rider is ignored.
- One rider's page still keeps the directory of who is near whom, but that role cannot start, stop or restart the ride.

## Cheating

In a public ride every page holds every other rider to one rule:

> A rider cannot have covered more than 100 m plus 25 m for every second since the start.

That is an average of 90 km/h from the start, with 100 m of slack for clocks that differ. Three seconds in, the limit is 175 m. While the riders wait at the start it is 100 m.

- **A rider beyond the limit** is not heard. After 5 seconds they are gone from every screen, and the directory stops counting them. They can still chat.
- **No admin is needed.** Each page checks for itself, so the rule holds in every ride at once.
- **A late joiner** is never placed beyond the limit either, so a rider keeping the directory cannot send newcomers ahead.

What the rule cannot catch:

- **A believable invented speed.** A changed page can report a steady 45 km/h. No page, and no admin, can tell that from real watts.
- **The keyboard.** A rider without a trainer rides with the W and S keys, at up to 60 km/h. Nothing marks them in a public ride.

## Not built

- **A fixed admin.** Trystero can pin an identity as a verified admin. That would allow kicking a rider and signing results, but only in the rides that admin is present in.
- **Results.** A public ride ends by the clock. There is no results table and no finish message.
- **Marking keyboard riders,** or keeping them out of the places.
- **Rider counts** in the ride list.
- **Leaving a ride** from the chat. Open the page without `?ride=`.

## Where it is in the code

All in `index.html`:

| Name | What it does |
|---|---|
| `RIDES`, `listed` | The list from `rides.json`, and the public ride this page is in, if any |
| `clock(min, t)` | Whether a public ride is waiting, how long that or the ride still lasts, and when it next starts |
| `reach(min, t)`, `far(p)` | The cheat limit, and whether a rider who covered `p` metres is beyond it |
| `address(name, pass)` | The address of a ride, keeping this page's other options |
| `RIDE` | The pattern that reads `/ride <name> <password>` |
| `joinRoom(...)` | Joins the room; the password goes in here |

`clock`, `reach` and `RIDE` each have a `console.assert` self-check next to them. A failed check prints to the browser console.
