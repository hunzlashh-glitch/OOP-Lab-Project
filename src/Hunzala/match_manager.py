from re import match

from src.match import Match


class MatchManager:

    def __init__(self):
        self.__matches = []


    def create_match(self, match_id, match_number):

        if not match_id:
            print("Match ID is required!!!")
            return

        if match_number <= 0:
            print("Match Number must be greater than zero!!!")
            return

        for match in self.__matches:

            if match.get_match_id() == match_id:
                print("Match ID already exists!!!")
                return

            if match.get_match_number() == match_number:
                print("Match Number already exists!!!")
                return

        new_match = Match(match_id, match_number)

        self.__matches.append(new_match)

        print("Match Created Successfully!")


    def find_match(self, match_id):

        for match in self.__matches:

            if match.get_match_id() == match_id:
                return match

        print("Match Not Found!!!")
        return None


    def add_team_score(self, match_id, team, placement_points, kill_points):

        match = self.find_match(match_id)

        if match is None:
            return

        if team is None:
            print("Team is required!!!")
            return

        if placement_points < 0 or kill_points < 0:
            print("Points cannot be negative!!!")
            return

        match.add_team_score(team, placement_points, kill_points)

    def start_match(self, match_id):

        match = self.find_match(match_id)

        if match is None:
            return

        match.start_match()

    def complete_match(self, match_id):

        match = self.find_match(match_id)

        if match is None:
            return

        match.complete_match()

    def display_match(self, match_id):

        match = self.find_match(match_id)

        if match is None:
            return

        match.display_match()

    def view_all_matches(self):

        if not self.__matches:
            print("No Matches Available!!!")
            return

        print("\n========== ALL MATCHES ==========")

        for match in self.__matches:
            match.display_match()

