
class Leaderboard:

    def __init__(self):

        self.__team_points = {}
        self.__processed_matches = []

    @staticmethod
    def calculate_standings(event, individual=False):
        from .competition import standings
        return standings(event, individual)

    # Getters

    def get_team_points(self):
        return self.__team_points.copy()

    # Leaderboard Management

    def add_match_results(self, match):

        if match.get_status() != "Completed":
            print("Match is not completed yet!!!")
            return

        match_id = match.get_match_id()

        if match_id in self.__processed_matches:
            print("Match results already added!!!")
            return

        for team_name, score in match.get_team_scores().items():

            if team_name not in self.__team_points:
                self.__team_points[team_name] = 0

            self.__team_points[team_name] += score["total_points"]

        self.__processed_matches.append(match_id)

        print("Match results added to leaderboard!")

    def display_leaderboard(self):

        print("\n========== PUBG MOBILE LEADERBOARD ==========")

        ranked_teams = sorted(
            self.__team_points.items(),
            key=lambda item: item[1],
            reverse=True
        )

        if not ranked_teams:
            print("No scores available yet!!!")
            return

        for position, (team_name, points) in enumerate(
            ranked_teams, start=1
        ):

            print(f"{position}. {team_name} | {points} Points")
