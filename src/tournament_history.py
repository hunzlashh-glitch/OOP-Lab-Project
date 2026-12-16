from src.file_manager import FileManager
class TournamentHistory:

    def __init__(self):
        self.__history = {}
        self.__file_manager = FileManager()
    def add_tournament(self, tournament):
        if tournament is None:
            print("Tournament not found!!!")
            return

        tournament_id = tournament.get_tournament_id()

        if not tournament_id:
            print("Tournament ID is required!!!")
            return

        if tournament_id in self.__history:
            print("Tournament history already exists!!!")
            return

        team_names = []

        for team in tournament.get_teams():
            team_names.append(team.get_team_name())

        self.__history[tournament_id] = {
            "tournament_name": tournament.get_name(),
            "game": tournament.get_game(),
            "registered_teams": team_names,
            "total_teams": len(team_names),
            "winner": None,
            "status": "Ongoing"
        }

        print(f"Tournament {tournament.get_name()} added to history!")

    def declare_winner(self, tournament_id, winner_name):
        if not tournament_id or not winner_name:
            print("Tournament ID and winner name are required!!!")
            return
        
        if tournament_id not in self.__history:
            print("Tournament history not found!!!")
            return

        tournament = self.__history[tournament_id]

        if tournament["status"] == "Completed":
            print("Tournament winner already declared!!!")
            return

        if winner_name not in tournament["registered_teams"]:
            print("Winner must be a registered team!!!")
            return

        tournament["winner"] = winner_name
        tournament["status"] = "Completed"

        print(f"Tournament Winner Declared: {winner_name}")

    def display_tournament_history(self, tournament_id):
        if tournament_id not in self.__history:
            print("Tournament history not found!!!")
            return

        tournament = self.__history[tournament_id]

        print("\n========== TOURNAMENT HISTORY ==========")
        print(f"Tournament ID: {tournament_id}")
        print(f"Tournament Name: {tournament['tournament_name']}")
        print(f"Game: {tournament['game']}")
        print(f"Total Teams: {tournament['total_teams']}")
        print(f"Registered Teams: {', '.join(tournament['registered_teams'])}")
        print(f"Winner: {tournament['winner'] or 'Not Declared'}")
        print(f"Status: {tournament['status']}")

    def display_all_history(self):
        if not self.__history:
            print("No tournament history available!!!")
            return

        print("\n========== ALL TOURNAMENT HISTORY ==========")

        for tournament_id in self.__history:
            tournament = self.__history[tournament_id]

            print(f"\nTournament ID: {tournament_id}")
            print(f"Name: {tournament['tournament_name']}")
            print(f"Total Teams: {tournament['total_teams']}")
            print(f"Winner: {tournament['winner'] or 'Not Declared'}")
            print(f"Status: {tournament['status']}")

    def save_history(self):
        history_list = []

        for tournament_id, tournament in self.__history.items():
            record = tournament.copy()
            record["tournament_id"] = tournament_id
            history_list.append(record)

        self.__file_manager.save_data(
            "tournament_history.json",
            history_list
        )


    def load_history(self):
        saved_data = self.__file_manager.load_data(
            "tournament_history.json"
        )

        self.__history = {}

        for record in saved_data:
            tournament_id = record["tournament_id"]

            self.__history[tournament_id] = {
                "tournament_name": record["tournament_name"],
                "game": record["game"],
                "registered_teams": record["registered_teams"],
                "total_teams": record["total_teams"],
                "winner": record["winner"],
                "status": record["status"]
            }

        print("Tournament history loaded successfully!")
