
class Match:

    def __init__(self, match_id, match_number):

        self.__match_id = match_id
        self.__match_number = match_number
        self.__team_scores = {}
        self.__status = "Upcoming"

    # Getters

    def get_match_id(self):
        return self.__match_id

    def get_match_number(self):
        return self.__match_number

    def get_team_scores(self):
        return self.__team_scores

    def get_status(self):
        return self.__status

    # Match Management

    def add_team_score(self, team, placement_points, kill_points):

        total_points = placement_points + kill_points

        self.__team_scores[team.get_team_name()] = total_points

    def complete_match(self):

        self.__status = "Completed"

        print(f"Match {self.__match_number} completed!")

    def display_match(self):

        print(f"Match ID: {self.__match_id}")
        print(f"Match Number: {self.__match_number}")
        print(f"Status: {self.__status}")

        print("Match Results:")

        for team, score in self.__team_scores.items():
            print(f"{team}: {score} points")

