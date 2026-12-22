
import json
import os


class MatchScheduler:

    def __init__(self, data_file="data/schedules.json"):

        self.__data_file = data_file
        self.__schedules = []

        self.load_schedules()

    def load_schedules(self):

        if os.path.exists(self.__data_file):

            with open(self.__data_file, "r") as file:
                self.__schedules = json.load(file)

        else:
            self.__schedules = []

    def save_schedules(self):

        with open(self.__data_file, "w") as file:
            json.dump(self.__schedules, file, indent=4)

    def _busy(self, teams, date, time, ignore=None):
        return any(m["match_id"] != ignore and m["match_date"] == date
                   and m["match_time"] == time and teams.intersection((m["team1"], m["team2"]))
                   for m in self.__schedules)

    def schedule_match(self, tournament_id, team1, team2, match_date, match_time):

        if not tournament_id or not team1 or not team2:
            print("Tournament ID and Team Names are required!!!")
            return

        if not match_date or not match_time:
            print("Match Date and Time are required!!!")
            return

        if team1 == team2:
            print("A team cannot play against itself!!!")
            return

        if self._busy({team1, team2}, match_date, match_time):
            print("Team already booked")
            return

        # Prevent duplicate matches
        for match in self.__schedules:

            if (match["tournament_id"] == tournament_id and
                match["team1"] == team1 and
                match["team2"] == team2):

                print("This match is already scheduled!!!")
                return

            if (match["tournament_id"] == tournament_id and
                match["team1"] == team2 and
                match["team2"] == team1):

                print("This match is already scheduled!!!")
                return

        # Generate a unique Match ID
        match_number = len(self.__schedules) + 1

        while True:

            match_id = f"M{match_number:03d}"

            id_exists = False

            for match in self.__schedules:

                if match["match_id"] == match_id:
                    id_exists = True
                    break

            if not id_exists:
                break

            match_number += 1

        match = {
            "match_id": match_id,
            "tournament_id": tournament_id,
            "team1": team1,
            "team2": team2,
            "match_date": match_date,
            "match_time": match_time,
            "status": "Scheduled"
        }

        self.__schedules.append(match)

        self.save_schedules()

        print("Match Scheduled Successfully!")

    def view_schedules(self):

        if not self.__schedules:
            print("No Matches Scheduled Yet!!!")
            return

        print("\n===== MATCH SCHEDULES =====")

        for match in self.__schedules:

            print(f"\nMatch ID: {match['match_id']}")
            print(f"Tournament ID: {match['tournament_id']}")
            print(f"Team 1: {match['team1']}")
            print(f"Team 2: {match['team2']}")
            print(f"Date: {match['match_date']}")
            print(f"Time: {match['match_time']}")
            print(f"Status: {match['status']}")

    def delete_schedule(self, match_id):

        for match in self.__schedules:

            if match["match_id"] == match_id:

                self.__schedules.remove(match)

                self.save_schedules()

                print("Match Schedule Deleted Successfully!")
                return

        print("Match Not Found!!!")

    def get_tournament_schedules(self, tournament_id):

        tournament_matches = []

        for match in self.__schedules:

            if match["tournament_id"] == tournament_id:
                tournament_matches.append(match)

        if not tournament_matches:
            print("No Matches Found For This Tournament!!!")
            return []

        return tournament_matches

    def update_schedule(self, match_id, new_date, new_time):

        for match in self.__schedules:

            if match["match_id"] == match_id:

                if not new_date or not new_time:
                    print("Date and Time are required!!!")
                    return

                if self._busy({match["team1"], match["team2"]}, new_date, new_time, match_id):
                    print("Team already booked")
                    return
                match["match_date"] = new_date
                match["match_time"] = new_time

                self.save_schedules()

                print("Match Schedule Updated Successfully!")
                return

        print("Match Not Found!!!")
