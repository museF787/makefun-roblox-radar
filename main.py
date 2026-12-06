import json
import math
from pathlib import Path
from statistics import median


def ols_slope_sxx(ys):
    n = len(ys)
    if n < 2:
        return 0.0, 0.0
    mx = (n - 1) / 2.0
    my = sum(ys) / n
    num = sum((i - mx) * (y - my) for i, y in enumerate(ys))
    den = sum((i - mx) ** 2 for i in range(n))
    return (num / den if den > 0.0 else 0.0), den


def clean_spikes(active):
    m = len(active)
    if m < 4:
        return list(active)
    res = list(active)
    for k in range(2, m):
        pre = res[:k]
        pre_med = median(pre)
        prev = res[k - 1]
        if prev > 0 and pre_med > 0 and res[k] > 2.8 * prev and res[k] > 2.8 * pre_med:
            base = median(pre[-3:])
            res[k] = base
            for j in range(k + 1, m):
                if res[j] > 1.8 * base and res[j] < active[k]:
                    res[j] = base
                else:
                    break
    return res


def rank_games(snapshot):
    games = snapshot.get("games", [])
    estab_slopes = []
    for g in games:
        if g.get("visits", 0) >= 25000:
            dv = g.get("daily_visits", [])
            if len(dv) >= 7 and all(x > 0 for x in dv):
                s, _ = ols_slope_sxx([math.log(x) for x in dv])
                estab_slopes.append(s)
    plat_slope = median(estab_slopes) if len(estab_slopes) >= 5 else 0.0

    scored = []
    for g in games:
        visits = g.get("visits", 0)
        if visits >= 25000:
            continue
        dv = g.get("daily_visits", [])
        first_nz = 0
        while first_nz < len(dv) and dv[first_nz] <= 0:
            first_nz += 1
        active = dv[first_nz:]
        m = len(active)
        if m == 0:
            continue

        clean = clean_spikes(active)
        recent = sum(clean[-min(3, m):]) / min(3, m)
        raw_slope, sxx = ols_slope_sxx([math.log(max(1.0, x)) for x in clean])
        w = sxx / (sxx + 25.0) if m >= 2 else 0.0
        slope = w * raw_slope + (1.0 - w) * (-0.01 + plat_slope)

        fav_rate = g.get("favorites", 0) / max(1, visits)
        sess = float(g.get("avg_session_min", 0.0))
        fav_z = min(1.5, max(-1.2, (fav_rate - 0.05) / 0.03))
        sess_z = min(1.5, max(-1.2, (sess - 13.0) / 8.0))
        stay = 0.5 * fav_z + 0.5 * sess_z

        eff_slope = slope + 0.025 * stay + 0.7 * plat_slope
        eff_slope = max(-0.20, min(0.20, eff_slope))
        decay = min(0.995, max(0.88, 0.955 + 0.02 * stay))

        proj_30 = 0.0
        lvl = recent
        g_t = eff_slope
        for _ in range(30):
            lvl *= math.exp(g_t)
            proj_30 += lvl
            if g_t > 0.0:
                g_t *= decay
        proj_total = visits + proj_30
        if proj_total >= 105000.0:
            scored.append((proj_total, str(g["id"])))

    scored.sort(key=lambda x: (-x[0], x[1]))
    return [gid for _, gid in scored[:10]]


def main():
    in_dir = Path("/input")
    out_dir = Path("/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    in_files = sorted(in_dir.glob("*.in"))
    if not in_files:
        return
    in_path = in_files[0]
    snapshot = json.loads(in_path.read_text(encoding="utf-8"))
    ranked = rank_games(snapshot)
    out_path = out_dir / f"{in_path.stem}.out"
    out_path.write_text(
        json.dumps({"ranked": ranked}, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
