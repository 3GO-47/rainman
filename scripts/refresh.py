"""RAINMAN one-command refresh: rebuild everything derivable from data on disk.

Usage: python3 scripts/refresh.py [--week N]

Runs: game logs (every season with raw box lines) -> DvP tables -> matchups -> dashboard.
--week sets the matchup week for the 2026/27 season; if omitted it is auto-detected as the
first week whose games have not all been played yet (falls back to 1 pre-season, 18 after).

This does NOT scrape. Scraping new box scores / depth charts requires the Chrome workflow —
see notes/scrape_recipe.md. Once raw files land, this command makes every derived number
consistent with them. All derived tables are reproducible from data/game_logs + data/raw.
"""
import csv, datetime, glob, json, os, subprocess, sys

os.chdir(os.path.join(os.path.dirname(__file__), '..'))

def run(cmd):
    print(f'\n=== {" ".join(cmd)}')
    r = subprocess.run([sys.executable] + cmd)
    if r.returncode != 0:
        sys.exit(f'FAILED: {cmd}')

def auto_week():
    today = datetime.date.today()
    weeks = {}
    for r in csv.DictReader(open('data/processed/games_2026.csv')):
        weeks.setdefault(int(r['week']), []).append(datetime.date.fromisoformat(r['date']))
    for wk in sorted(weeks):
        if max(weeks[wk]) >= today:
            return wk
    return 18

def main():
    week = None
    if '--week' in sys.argv:
        week = int(sys.argv[sys.argv.index('--week') + 1])
    if week is None:
        week = auto_week()

    seasons = sorted(f.split('_')[-1].split('.')[0] for f in glob.glob('data/raw/box_lines_*.txt'))
    print(f'RAINMAN refresh — seasons with raw data: {seasons} · matchup week: {week} (2026/27)')

    for s in seasons:
        run(['scripts/build_game_logs.py', s])
    run(['scripts/compute_dvp.py'])
    run(['scripts/build_kickoffs.py'])
    dc = sorted(glob.glob('data/processed/depth_charts_*.csv'))[-1]
    print(f'depth chart snapshot: {dc}')
    run(['scripts/build_matchups.py', dc, str(week)])
    # advanced layer (usage / scheme tags / turnover / coaching) from the nflverse cache in data/raw/nflverse/.
    # The cache is refreshed by scripts/fetch_nflverse.py, which needs github.com access (cloud workspace);
    # build_advanced.py itself is offline and is skipped only if the cache is missing.
    if glob.glob('data/raw/nflverse/pbp_slim_*.parquet'):
        run(['scripts/build_advanced.py'])
        try: run(['scripts/build_redzone.py'])            # v55: red-zone usage layer from the same pbp
        except (Exception, SystemExit) as e: print('  build_redzone skipped:', e)
    else:
        print('!! data/raw/nflverse/ missing — run scripts/fetch_nflverse.py first; Intel tab will be stale')
    # game model + frozen picks ledger (needs data/processed/game_lines.csv from scripts/fetch_games.py — cloud) and
    # player-prop lines (data/raw/props_*.txt from the Chrome recipe) — both offline once their inputs exist
    if os.path.exists('data/processed/game_lines.csv'):
        run(['scripts/build_games.py'])
    else:
        print('!! data/processed/game_lines.csv missing — run scripts/fetch_games.py (cloud) for lines / results / picks')
    if glob.glob('data/raw/props_*.txt'):
        run(['scripts/build_props.py'])
    # betting layer: opponent-adjusted DvP -> prop model (walk-forward tuned) -> priced lines / TD board / ledger
    # FanDuel prices (The Odds API) — only when a key is configured in .env / the environment; never fails the refresh
    if os.environ.get('ODDS_API_KEY') or (os.path.exists('.env') and 'ODDS_API_KEY=' in open('.env').read()):
        r = subprocess.run([sys.executable, 'scripts/fetch_odds_api.py'])
        if r.returncode: print('!! fetch_odds_api failed — continuing with unpriced lines')
    run(['scripts/build_adjusted_dvp.py'])
    run(['scripts/build_prop_model.py'])
    # Kalshi first: build_bets takes this week's Kalshi ladders as lines when no book has one. Built after it (as it was until
    # 2026-12-03), the first refresh of a week read last week's file and priced nothing — Thursday's game had no lines.
    if glob.glob('data/raw/kalshi_*.txt'):
        run(['scripts/build_kalshi.py'])
    run(['scripts/build_bets.py'])
    run(['scripts/build_dfs.py', '--week', str(week)])
    run(['scripts/build_picks.py', '--week', str(week)])
    run(['scripts/build_clv.py'])
    if '--no-signals' not in sys.argv:
        run(['scripts/build_signals.py'])
    if glob.glob('data/raw/espn_birthplaces_*.txt'):
        run(['scripts/build_connections.py'])
    # v5: full units + bios (nflverse), game narratives, Layer 0 landing + sport shells (multi-sport slate)
    if os.path.exists('data/raw/nflverse/depth_charts_2026.parquet'):
        run(['scripts/build_units.py'])
    run(['scripts/build_narratives.py'])
    run(['scripts/build_injuries.py'], check=False) if 'check' in run.__code__.co_varnames else run(['scripts/build_injuries.py'])
    try: run(['scripts/build_td_picks.py'])
    except (Exception, SystemExit) as e: print('  build_td_picks skipped:', e)
    try: run(['scripts/build_meta_backtest.py'])
    except (Exception, SystemExit) as e: print('  build_meta_backtest skipped:', e)
    try: run(['scripts/build_first_td.py'])
    except (Exception, SystemExit) as e: print('  build_first_td skipped:', e)
    try: run(['scripts/build_backtest.py'])
    except SystemExit as e: print('!! build_backtest failed — the Backtest tab keeps its last build:', e)
    for _s in ('scripts/build_qb_targets.py', 'scripts/build_categories.py', 'scripts/build_mix_backtest.py', 'scripts/build_player_score.py'):   # v61: QB Targets + Live Categories feed the dashboard
        try: run([_s])
        except (Exception, SystemExit) as e: print('  %s skipped: %s' % (_s, e))
    run(['scripts/build_dashboard.py'])
    try: run(['scripts/build_tracking.py'])
    except (Exception, SystemExit) as e: print('  build_tracking skipped:', e)
    try: run(['scripts/build_dev.py'])
    except (Exception, SystemExit) as e: print('  build_dev skipped:', e)
    # Simulations (Layer 0): parameters from the fresh pbp / usage / depth chart, the coming week × 10,000, the backtest for any
    # week not yet graded (cached per week), then the page
    try:
        run(['scripts/build_simulations.py', '--n', '10000', '--next'])   # v4.1: plus the following week as an early look (sim_games_next.json)
        run(['scripts/build_simulations.py', '--backtest', '--bt-n', '4000'])
        run(['scripts/build_simulations_page.py'])
    except (Exception, SystemExit) as e: print('  simulations skipped:', e)
    # other sports (NBA / NHL / WNBA): sportsdataverse parquets from GitHub, then the generic Layer-1 builder
    if '--no-sports' not in sys.argv:
        r = subprocess.run([sys.executable, 'scripts/sports/fetch_sdv.py'])
        if r.returncode: print('!! fetch_sdv failed — building the other sports from the cached parquets')
        run(['scripts/sports/build.py'])
    if glob.glob('data/raw/slate_all_*.txt'):
        run(['scripts/build_landing.py'])

    # summary + anomaly report
    st = json.load(open('notes/scrape_state.json'))
    print('\n=== summary')
    for s in seasons:
        n = sum(1 for _ in open(f'data/game_logs/game_logs_{s}.csv')) - 1
        errs = sum(1 for l in open(f'data/raw/box_lines_{s}.txt') if l.startswith('ERR'))
        wd = st['seasons'].get(s, {}).get('weeks_done', [])
        print(f'  {s}: {n} game-log rows · weeks scraped {min(wd) if wd else "-"}-{max(wd) if wd else "-"} '
              f'· raw ERR lines: {errs}')
    age = (datetime.date.today() - datetime.date.fromisoformat(dc.split("_")[-1][:10])).days
    if age > 9:
        print(f'  WARNING: depth chart snapshot is {age} days old — re-pull ESPN depth charts')
    print('  dashboard/rainman.html rebuilt — open it in a browser')

if __name__ == '__main__':
    main()
