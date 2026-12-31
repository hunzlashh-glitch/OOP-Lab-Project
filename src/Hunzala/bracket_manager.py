import json
import os


class BracketManager:

    def __init__(self, data_file="data/brackets.json"):

        self.__data_file = data_file
        self.__brackets = []

        self.load_brackets()

    def load_brackets(self):

        if os.path.exists(self.__data_file):

            with open(self.__data_file, "r") as file:
                self.__brackets = json.loads(file.read().strip() or "[]")

        else:
            self.__brackets = []

    def save_brackets(self):

        with open(self.__data_file, "w") as file:
            json.dump(self.__brackets, file, indent=4)

    def create_bracket(self, tournament_id, teams):

        if not tournament_id:
            print("Tournament ID is required!!!")
            return

        if len(teams) < 2:
            print("At least two teams are required!!!")
            return

        for bracket in self.__brackets:

            if bracket["tournament_id"] == tournament_id:
                print("Bracket already exists for this tournament!!!")
                return

        bracket = {
            "tournament_id": tournament_id,
            "teams": teams,
            "rounds": [],
            "status": "Created"
        }

        self.__brackets.append(bracket)

        self.save_brackets()

        print("Tournament Bracket Created Successfully!")

    def view_bracket(self, tournament_id):

        for bracket in self.__brackets:

            if bracket["tournament_id"] == tournament_id:

                print("\n========== TOURNAMENT BRACKET ==========")
                print(f"Tournament ID: {tournament_id}")
                print(f"Status: {bracket['status']}")

                print("\nParticipating Teams:")

                for team in bracket["teams"]:
                    print(f"- {team}")

                return

        print("Bracket Not Found!!!")


    def generate_first_round(self, tournament_id):

        for bracket in self.__brackets:

            if bracket["tournament_id"] == tournament_id:

                if bracket["rounds"]:
                    print("First Round Already Generated!!!")
                    return

                teams = bracket["teams"]
                first_round = []

                for i in range(0, len(teams), 2):

                    if i + 1 < len(teams):

                        match = {
                            "match_number": (i // 2) + 1,
                            "team1": teams[i],
                            "team2": teams[i + 1],
                            "winner": None,
                            "status": "Upcoming"
                        }

                    else:

                        match = {
                            "match_number": (i // 2) + 1,
                            "team1": teams[i],
                            "team2": None,
                            "winner": teams[i],
                            "status": "Bye"
                        }

                    first_round.append(match)

                bracket["rounds"].append(first_round)
                bracket["status"] = "In Progress"

                self.save_brackets()

                print("First Knockout Round Generated Successfully!")
                return

        print("Bracket Not Found!!!")

    def generate_next_round(self, tournament_id):

        for bracket in self.__brackets:

            if bracket["tournament_id"] == tournament_id:

                if not bracket["rounds"]:
                    print("Generate the first round first!!!")
                    return

                previous_round = bracket["rounds"][-1]
                winners = []

                for match in previous_round:

                    if match["winner"] is None:
                        print("Previous round is not completed yet!!!")
                        return

                    winners.append(match["winner"])

                if len(winners) < 2:
                    print("Tournament has reached its final winner!")
                    bracket["status"] = "Completed"
                    self.save_brackets()
                    return

                next_round = []

                for i in range(0, len(winners), 2):

                    if i + 1 < len(winners):

                        match = {
                            "match_number": len(next_round) + 1,
                            "team1": winners[i],
                            "team2": winners[i + 1],
                            "winner": None,
                            "status": "Upcoming"
                        }

                    else:

                        match = {
                            "match_number": len(next_round) + 1,
                            "team1": winners[i],
                            "team2": None,
                            "winner": winners[i],
                            "status": "Bye"
                        }

                    next_round.append(match)

                bracket["rounds"].append(next_round)

                self.save_brackets()

                print("Next Knockout Round Generated Successfully!")
                return

        print("Bracket Not Found!!!")

    def record_winner(self, tournament_id, match_number, winner):

        for bracket in self.__brackets:

            if bracket["tournament_id"] == tournament_id:

                if not bracket["rounds"]:
                    print("No rounds available!!!")
                    return

                current_round = bracket["rounds"][-1]

                for match in current_round:

                    if match["match_number"] == match_number:

                        if match["status"] == "Bye":
                            print("This match is already decided by a bye!!!")
                            return

                        if match["status"] == "Completed":
                            print("Winner already declared!!!")
                            return

                        if winner not in [match["team1"], match["team2"]]:
                            print("Winner must be one of the participating teams!!!")
                            return

                        match["winner"] = winner
                        match["status"] = "Completed"

                        self.save_brackets()

                        print(f"Winner declared: {winner}")
                        return

                print("Match Not Found!!!")
                return

        print("Bracket Not Found!!!")

    def get_tournament_winner(self, tournament_id):

        for bracket in self.__brackets:

            if bracket["tournament_id"] == tournament_id:

                if bracket["status"] != "Completed":
                    print("Tournament is not completed yet!!!")
                    return None

                if not bracket["rounds"]:
                    return None

                final_round = bracket["rounds"][-1]

                if len(final_round) != 1:
                    print("Final round is not completed!!!")
                    return None

                winner = final_round[0]["winner"]

                if winner is None:
                    print("Tournament winner has not been decided!!!")
                    return None

                return winner

        print("Bracket Not Found!!!")
        return None        