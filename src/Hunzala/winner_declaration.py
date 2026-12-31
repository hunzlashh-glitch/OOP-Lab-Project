from src.Hunzala.bracket_manager import BracketManager
import json
import os


class WinnerDeclaration:

    def __init__(self, data_file="data/winners.json", bracket_file="data/brackets.json"):

        self.__data_file = data_file
        self.__winners = []
        self.__bracket_manager = BracketManager(bracket_file)

        self.load_winners()

    def load_winners(self):

        if os.path.exists(self.__data_file):

            with open(self.__data_file, "r") as file:
                self.__winners = json.loads(file.read().strip() or "[]")

        else:
            self.__winners = []

    def save_winners(self):

        with open(self.__data_file, "w") as file:
            json.dump(self.__winners, file, indent=4)

    def declare_winner(self, tournament_id):

        if not tournament_id:
            print("Tournament ID is required!!!")
            return

        for winner in self.__winners:

            if winner["tournament_id"] == tournament_id:
                print("Winner already declared for this tournament!!!")
                return

        team_name = self.__bracket_manager.get_tournament_winner(tournament_id)

        if team_name is None:
            return

        winner = {
            "tournament_id": tournament_id,
            "winner": team_name
        }

        self.__winners.append(winner)

        self.save_winners()

        print(f"Tournament Winner Declared: {team_name}")

    def view_winners(self):

        if not self.__winners:
            print("No Winners Declared Yet!!!")
            return

        print("\n========== TOURNAMENT WINNERS ==========")

        for winner in self.__winners:

            print(f"\nTournament ID: {winner['tournament_id']}")
            print(f"Winner: {winner['winner']}")

