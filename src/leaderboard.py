
class Leaderboard:

    def __init__(self):

        self.__team_points = {}

    def add_points(self, team_name, points):

        if team_name not in self.__team_points:
            self.__team_points[team_name] = 0

        self.__team_points[team_name] += points

    def display_leaderboard(self):

        print("\nPUBG MOBILE LEADERBOARD")

        ranked_teams = sorted(
            self.__team_points.items(),
            key=lambda item: item[1],
            reverse=True
        )

        for position, (team_name, points) in enumerate(ranked_teams, start=1):

            print(f"{position}. {team_name} | {points} Points")

