
if __package__:
    from .tournament import Tournament
else:
    from tournament import Tournament


class PUBGTournament(Tournament):

    def __init__(self, tournament_id, name, max_teams, tournament_date, prize_pool, tournament_format):

        super().__init__(
            tournament_id,
            name,
            max_teams,
            tournament_date,
            prize_pool,
            tournament_format
        )

    def generate_schedule(self):

        teams = self.get_teams()

        total_teams = len(teams)

        print("\n========== PUBG TOURNAMENT SCHEDULE ==========")
        print(f"Total Registered Teams: {total_teams}")

        if total_teams < 2:

            print("At least 2 teams are required!!!")

        else:

            match_number = 1

            for i in range(0, total_teams, 2):

                if i + 1 < total_teams:

                    team1 = teams[i].get_team_name()
                    team2 = teams[i + 1].get_team_name()

                    print(f"\nMatch {match_number}")
                    print(f"{team1} vs {team2}")

                    match_number += 1

                else:

                    print(f"\n{teams[i].get_team_name()} has a BYE!")
