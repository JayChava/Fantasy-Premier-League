from parsers import *
from cleaners import *
from getters import *
from collector import collect_gw, merge_gw
from understat import parse_epl_data
import argparse
import csv


def get_current_season_string():
    """Derive the current FPL season string (e.g. '2025-26') from the API events data."""
    from datetime import datetime
    now = datetime.utcnow()
    # FPL season starts in August and ends in May
    if now.month >= 8:
        start_year = now.year
    else:
        start_year = now.year - 1
    end_year = start_year + 1
    return f"{start_year}-{str(end_year)[-2:]}"


def parse_data(season=None, skip_understat=False):
    """ Parse and store all the data

    Args:
        season (str): Season string like '2024-25'. If None, auto-detects from API.
        skip_understat (bool): If True, skip pulling Understat data.
    """
    print("Getting data from FPL API...")
    data = get_data()

    # Auto-detect season from API if not provided
    if season is None:
        season = get_current_season_string()
        print(f"Auto-detected season: {season}")
    else:
        print(f"Using season: {season}")

    base_filename = 'data/' + season + '/'
    os.makedirs(base_filename, exist_ok=True)

    print("Parsing summary data")
    parse_players(data["elements"], base_filename)
    xPoints = []
    for e in data["elements"]:
        xPoint = {}
        xPoint['id'] = e['id']
        xPoint['xP'] = e['ep_this']
        xPoints += [xPoint]
    gw_num = 0
    events = data["events"]
    for event in events:
        if event["is_current"] == True:
            gw_num = event["id"]
    print(f"Current gameweek: {gw_num}")
    print("Cleaning summary data")
    clean_players(base_filename + 'players_raw.csv', base_filename)
    print("Getting fixtures data")
    fixtures(base_filename)
    print("Getting teams data")
    parse_team_data(data["teams"], base_filename)
    print("Extracting player ids")
    id_players(base_filename + 'players_raw.csv', base_filename)
    player_ids = get_player_ids(base_filename)
    num_players = len(data["elements"])
    player_base_filename = base_filename + 'players/'
    gw_base_filename = base_filename + 'gws/'
    os.makedirs(player_base_filename, exist_ok=True)
    os.makedirs(gw_base_filename, exist_ok=True)
    print(f"Extracting player specific data ({num_players} players)")
    for idx, (i, name) in enumerate(player_ids.items()):
        if (idx + 1) % 50 == 0:
            print(f"  Progress: {idx + 1}/{len(player_ids)} players")
        player_data = get_individual_player_data(i)
        parse_player_history(player_data["history_past"], player_base_filename, name, i)
        parse_player_gw_history(player_data["history"], player_base_filename, name, i)
    if gw_num > 0:
        print("Writing expected points")
        with open(os.path.join(gw_base_filename, 'xP' + str(gw_num) + '.csv'), 'w+') as outf:
            w = csv.DictWriter(outf, ['id', 'xP'])
            w.writeheader()
            for xp in xPoints:
                w.writerow(xp)
        print("Collecting gw scores")
        collect_gw(gw_num, player_base_filename, gw_base_filename, base_filename)
        print("Merging gw scores")
        merge_gw(gw_num, gw_base_filename)
    if not skip_understat:
        understat_filename = base_filename + 'understat'
        os.makedirs(understat_filename, exist_ok=True)
        season_start_year = int(season.split('-')[0])
        print("Fetching Understat data")
        try:
            parse_epl_data(understat_filename, season_start_year)
        except Exception as e:
            print(f"Warning: Understat scraping failed: {e}")
    print(f"Done! Data saved to {base_filename}")


def fixtures(base_filename):
    data = get_fixtures_data()
    parse_fixtures(data, base_filename)


def main():
    parser = argparse.ArgumentParser(description='Scrape FPL data for a season')
    parser.add_argument('--season', type=str, default=None,
                        help="Season to scrape, e.g. '2024-25'. Auto-detects if not provided.")
    parser.add_argument('--skip-understat', action='store_true',
                        help='Skip fetching Understat data')
    args = parser.parse_args()
    parse_data(season=args.season, skip_understat=args.skip_understat)

if __name__ == "__main__":
    main()
