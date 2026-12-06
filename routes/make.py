"""Builds the real climbs in routes.json: python3 routes/make.py

Each is a lap: up one side of the pass and down the other. The road comes from brouter.de, which routes a bicycle over
OpenStreetMap (ODbL, (c) OpenStreetMap contributors) and adds heights. From its track this keeps what the page uses: the
grade of every STRETCH m and where the hairpins are. Routes in routes.json that are not in CLIMBS are left as they are.
"""
import json, math, os, urllib.request

# name, then the places the way up and the way down pass through, as (longitude, latitude)
CLIMBS = {
    "alpe-dhuez": ("Alpe d'Huez", [(6.0314, 45.0553), (6.0706, 45.0906)], [(6.0706, 45.0906), (6.1491, 45.0875), (6.1270, 45.0457), (6.0314, 45.0553)]),
    "stelvio": ("Stelvio", [(10.5922, 46.6189), (10.4531, 46.5286)], [(10.4531, 46.5286), (10.3711, 46.4678)]),
    "ventoux": ("Mont Ventoux", [(5.1803, 44.1242), (5.2787, 44.1741)], [(5.2787, 44.1741), (5.1328, 44.1736)]),
}
STEP, STRETCH, LEVEL = 10, 500, 500  # metres between samples, per grade, and of level road at the start and the end
STEEPEST = (-9.5, 15.5)  # % a stretch may have: inside what the trainer takes, which the page checks
VALLEY = 3  # % of the made-up valley road that brings a lap back to the height it started from


def track(places):
    """The road through `places`, sampled every STEP m of road: [(east m, north m, height m)]."""
    url = "https://brouter.de/brouter?profile=fastbike&alternativeidx=0&format=geojson&lonlats=" + "|".join(f"{lon},{lat}" for lon, lat in places)
    with urllib.request.urlopen(url, timeout=60) as reply:
        nodes = json.load(reply)["features"][0]["geometry"]["coordinates"]
    lon0, lat0 = nodes[0][:2]
    flat = [((lon - lon0) * 111320 * math.cos(math.radians(lat0)), (lat - lat0) * 110540, height) for lon, lat, height in nodes]
    out, due = [flat[0]], STEP
    for a, b in zip(flat, flat[1:]):
        span = math.dist(a[:2], b[:2])
        while due <= span:
            out.append(tuple(p + (q - p) * due / span for p, q in zip(a, b)))
            due += STEP
        due -= span
    seen = {}  # a place off the road is reached by a side trip there and back, or the router turns round at it
    for i, (x, y, _) in enumerate(out):
        assert i - seen.setdefault((round(x / 8), round(y / 8)), i) < 30, f"the road through {places} comes back on itself"
    return out


def stretches(road):
    """[[metres, grade %]] every STRETCH m, from heights averaged over 200 m of road: one node's height can be metres off."""
    high = [sum(p[2] for p in road[max(0, i - 10): i + 11]) / len(road[max(0, i - 10): i + 11]) for i in range(len(road))]
    cuts = list(range(0, len(road) - 1, STRETCH // STEP))
    if len(road) - 1 - cuts[-1] < 10:  # under 100 m left over: part of the stretch before
        cuts.pop()
    cuts.append(len(road) - 1)
    return [[(b - a) * STEP, min(max(round((high[b] - high[a]) / (b - a) / STEP * 100, 1), STEEPEST[0]), STEEPEST[1])] for a, b in zip(cuts, cuts[1:])]


def hairpins(road):
    """Metres of road to every place where it doubles back: over 120 degrees between 40 m before and 40 m after."""
    def turn(i):
        (ax, ay), (bx, by) = [(road[j + 3][0] - road[j][0], road[j + 3][1] - road[j][1]) for j in (i - 4, i + 1)]
        return abs(math.atan2(ax * by - ay * bx, ax * bx + ay * by))
    found = []
    for i in range(4, len(road) - 4):
        if turn(i) > math.radians(120):
            if found and i - found[-1] < 6:  # the same hairpin: keep where it turns most
                if turn(i) > turn(found[-1]):
                    found[-1] = i
            else:
                found.append(i)
    return [i * STEP for i in found]


def lap(up, down):
    road = [[LEVEL, 0]]
    turns = []
    for part in (up, down):
        start = sum(m for m, _ in road)
        turns += [round((start + m) / 1000, 2) for m in hairpins(part)]
        road += stretches(part) + [[300, 0]]
    off = sum(m * g for m, g in road) / 100  # metres the lap ends above its start
    if abs(off) > 1:
        far = max(500, round(abs(off) / VALLEY) * 100)
        road.append([far, round(-off / far * 100, 3)])
    return road + [[LEVEL, 0]], turns


if __name__ == "__main__":
    path = os.path.join(os.path.dirname(__file__), "..", "routes.json")
    routes = json.load(open(path))
    for key, (name, up, down) in CLIMBS.items():
        up, down = track(up), track(down)
        road, turns = lap(up, down)
        routes[key] = {"name": name, "road": road, "hairpins": turns}
        print(f"{key}: up {len(up) * STEP / 1000:.1f} km, {up[-1][2] - up[0][2]:.0f} m, {len(hairpins(up))} hairpins; "
              f"down {len(down) * STEP / 1000:.1f} km, {down[-1][2] - down[0][2]:.0f} m, {len(hairpins(down))} hairpins; "
              f"lap {sum(m for m, _ in road) / 1000:.1f} km, steepest {max(g for _, g in road)} %")
    rows = [f'  {json.dumps(key)}: {{\n    "name": {json.dumps(r["name"], ensure_ascii=False)},\n    "road": {json.dumps(r["road"])},\n'
            f'    "hairpins": {json.dumps(r["hairpins"])}\n  }}' for key, r in routes.items()]
    open(path, "w").write("{\n" + ",\n".join(rows) + "\n}\n")
