# Undervisited Radar: Rank the Next Roblox Breakout

[![make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/museF787/makefun-roblox-radar/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/museF787/makefun-roblox-radar/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Entry for the [Undervisited Radar](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) bounty on make.fun. Ranks eligible Roblox games (`visits < 25,000`) most likely to reach `100,000` total visits within 30 days.

## How It Works

1. **Platform Drift**: Estimates macro weekly drift from the median log-linear daily slope of established games (`visits >= 25,000`).
2. **Spike Winsorization**: Strips pre-release leading zeros and detects sudden single-day jumps (`> 2.8x` above both the prior day and prior median), replacing the spike and its fading tail with the pre-spike median so one-day spikes do not distort the trend.
3. **Empirical Bayes Growth & Staying Power**: Fits a log-linear OLS slope on the cleaned active days, shrinks short-history slopes toward a mild launch prior using `S_xx / (S_xx + 25)`, and adjusts both the effective daily growth rate (capped at `[-0.20, 0.20]`) and 30-day growth persistence using favorites-to-visits ratio, average session length, and platform drift.
4. **30-Day Projection & Empty-List Rule**: Projects 30 days of daily visits from the 3-day recent level with staying-power-dependent growth decay. Games with `projected_total >= 105,000` are ranked descending (ties broken by game ID) and capped at 10; if none pass, an empty list `{"ranked":[]}` is returned.

## How to Run

```bash
python3 main.py
```

Reads the single `*.in` snapshot from `/input/<id>.in` and writes the ranked JSON output to `/output/<id>.out`.
