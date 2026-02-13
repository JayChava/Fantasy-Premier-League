#!/usr/bin/env python3
"""
Fetch latest FPL data for one or more seasons.

Usage:
    # Pull current season (auto-detected):
    python fetch_latest.py

    # Pull a specific season:
    python fetch_latest.py --season 2024-25

    # Pull all missing seasons since 2021-22:
    python fetch_latest.py --all-missing

    # Pull specific range of seasons:
    python fetch_latest.py --from-season 2022-23 --to-season 2025-26

    # Skip understat data:
    python fetch_latest.py --skip-understat
"""

import argparse
import os
import sys
from datetime import datetime

from global_scraper import parse_data, get_current_season_string


EXISTING_SEASONS = [
    '2016-17', '2017-18', '2018-19', '2019-20', '2020-21', '2021-22'
]


def generate_season_range(from_season, to_season):
    """Generate a list of season strings between from_season and to_season (inclusive)."""
    start_year = int(from_season.split('-')[0])
    end_year = int(to_season.split('-')[0])
    seasons = []
    for year in range(start_year, end_year + 1):
        seasons.append(f"{year}-{str(year + 1)[-2:]}")
    return seasons


def get_missing_seasons():
    """Return season strings that don't have a data directory yet."""
    current = get_current_season_string()
    current_start = int(current.split('-')[0])
    last_existing_start = int(EXISTING_SEASONS[-1].split('-')[0])
    missing = []
    for year in range(last_existing_start + 1, current_start + 1):
        s = f"{year}-{str(year + 1)[-2:]}"
        data_dir = os.path.join('data', s)
        if not os.path.isdir(data_dir):
            missing.append(s)
    return missing


def main():
    parser = argparse.ArgumentParser(
        description='Fetch FPL data for one or more seasons from the official API'
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--season', type=str, default=None,
                       help="Single season to fetch, e.g. '2024-25'")
    group.add_argument('--all-missing', action='store_true',
                       help='Fetch all seasons that are missing since 2021-22')
    group.add_argument('--from-season', type=str, default=None,
                       help="Start of season range, e.g. '2022-23' (use with --to-season)")
    parser.add_argument('--to-season', type=str, default=None,
                        help="End of season range (inclusive), e.g. '2025-26'")
    parser.add_argument('--skip-understat', action='store_true',
                        help='Skip fetching Understat data')
    args = parser.parse_args()

    # Determine which seasons to fetch
    if args.all_missing:
        seasons = get_missing_seasons()
        if not seasons:
            print("No missing seasons found. All data is up to date!")
            return
        print(f"Missing seasons to fetch: {', '.join(seasons)}")
    elif args.from_season:
        to_season = args.to_season or get_current_season_string()
        seasons = generate_season_range(args.from_season, to_season)
        print(f"Seasons to fetch: {', '.join(seasons)}")
    elif args.season:
        seasons = [args.season]
    else:
        # Default: current season only
        seasons = [get_current_season_string()]
        print(f"Fetching current season: {seasons[0]}")

    # Note: The FPL API only serves the *current* season's data.
    # For past seasons that are no longer on the API, data must come
    # from cached/archived sources. This script will attempt each season
    # and report which ones succeed.
    print(f"\nNote: The FPL API (fantasy.premierleague.com/api/) only serves")
    print(f"data for the CURRENT season. Past seasons that have ended")
    print(f"are no longer available via the API.\n")

    for season in seasons:
        print(f"\n{'='*60}")
        print(f"  Fetching season: {season}")
        print(f"{'='*60}\n")
        try:
            parse_data(season=season, skip_understat=args.skip_understat)
            print(f"\nSeason {season}: SUCCESS")
        except Exception as e:
            print(f"\nSeason {season}: FAILED - {e}")
            print(f"  (This is expected if the season is not the current one)")
            continue


if __name__ == '__main__':
    main()
