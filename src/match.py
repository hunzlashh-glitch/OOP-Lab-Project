
from copy import deepcopy


class Match:

    def __init__(self, match_id, match_number):

        self.__match_id = match_id
        self.__match_number = match_number
        self.__team_scores = {}
        self.__status = "Scheduled"

    # Getters

    def get_match_id(self):
        return self.__match_id

    def get_match_number(self):
        return self.__match_number

    def get_team_scores(self):
        return deepcopy(self.__team_scores)

    def get_status(self):
        return self.__status

    # Match Lifecycle

    def start_match(self):

        if self.__status != "Scheduled":
            print("Only scheduled matches can be started!!!")
            return

        self.__status = "Live"

        print(f"Match {self.__match_number} is now Live!")

    def complete_match(self):

        if self.__status != "Live":
            print("Only live matches can be completed!!!")
            return

        self.__status = "Completed"

        print(f"Match {self.__match_number} completed!")

    # Score Management

    def add_team_score(self, team, placement_points, kill_points):

        if self.__status == "Completed":
            print("Match is already completed!!!")
            return

        if self.__status != "Live":
            print("Scores can only be added to live matches!!!")
            return

        if placement_points < 0 or kill_points < 0:
            print("Points cannot be negative!!!")
            return

        team_name = team.get_team_name()

        if team_name in self.__team_scores:
            print("Team score already exists!!!")
            return

        total_points = placement_points + kill_points

        self.__team_scores[team_name] = {
            "placement_points": placement_points,
            "kill_points": kill_points,
            "total_points": total_points
        }

        print(f"{team_name} score added successfully!")

    # Display Match

    def display_match(self):

        print("\n========== MATCH RESULTS ==========")

        print(f"Match ID: {self.__match_id}")
        print(f"Match Number: {self.__match_number}")
        print(f"Status: {self.__status}")

        print("\nTeam Scores:")

        for team, score in self.__team_scores.items():

            print(f"\nTeam: {team}")
            print(f"Placement Points: {score['placement_points']}")
            print(f"Kill Points: {score['kill_points']}")
            print(f"Total Points: {score['total_points']}")
