from mergers import *
import os

# Legacy seasons that use latin-1 encoding
LATIN1_SEASONS = {'2016-17', '2017-18', '2018-19'}


def discover_seasons():
    """Discover all season directories under data/ that contain a merged_gw.csv."""
    data_dir = os.path.join(os.getcwd(), 'data')
    seasons = []
    for entry in sorted(os.listdir(data_dir)):
        merged_path = os.path.join(data_dir, entry, 'gws', 'merged_gw.csv')
        if os.path.isfile(merged_path):
            seasons.append(entry)
    return seasons


def merge_data():
    """ Merge all the data and export to a new file.

    Dynamically discovers all season directories that contain merged_gw.csv
    instead of relying on a hardcoded list.
    """
    seasons = discover_seasons()
    if not seasons:
        print("No seasons with merged_gw.csv found!")
        return

    print(f"Merging seasons: {', '.join(seasons)}")

    frames = []
    for season in seasons:
        encoding = 'latin-1' if season in LATIN1_SEASONS else 'utf-8'
        path = import_merged_gw(season=season)
        print(f"  Reading {season} ({encoding})...")
        data = pd.read_csv(path, encoding=encoding)
        data['season'] = season
        frames.append(data)

    df = pd.concat(frames, ignore_index=True, sort=False)

    # Select columns that exist across all seasons
    desired_cols = ['season','name', 'position', 'team', 'assists','bonus','bps',
        'clean_sheets','creativity','element','fixture','goals_conceded',
        'goals_scored','ict_index','influence','kickoff_time','minutes',
        'opponent_team','own_goals','penalties_missed','penalties_saved',
        'red_cards','round','saves','selected','team_a_score','team_h_score',
        'threat','total_points','transfers_balance','transfers_in',
        'transfers_out','value','was_home','yellow_cards','GW']
    available_cols = [c for c in desired_cols if c in df.columns]
    df = df[available_cols]

    df = clean_players_name_string(df, col='name')
    df = filter_players_exist_latest(df, col='position')
    df = get_opponent_team_name(df)

    # After merge, select final columns (handle renamed columns from merge)
    final_desired = ['season_x', 'name', 'position', 'team_x', 'assists', 'bonus', 'bps',
       'clean_sheets', 'creativity', 'element', 'fixture', 'goals_conceded',
       'goals_scored', 'ict_index', 'influence', 'kickoff_time', 'minutes',
       'opponent_team', 'opp_team_name', 'own_goals', 'penalties_missed', 'penalties_saved',
       'red_cards', 'round', 'saves', 'selected', 'team_a_score',
       'team_h_score', 'threat', 'total_points', 'transfers_balance',
       'transfers_in', 'transfers_out', 'value', 'was_home', 'yellow_cards',
       'GW']
    final_cols = [c for c in final_desired if c in df.columns]
    df = df[final_cols]

    export_cleaned_data(df)
    print(f"Merged {len(seasons)} seasons, {len(df)} total rows")

def main():
    merge_data()

if __name__ == "__main__":
    main()