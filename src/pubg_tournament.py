
from tournament import Tournament


class PUBGTournament(Tournament):

    def generate_schedule(self):

        total_teams = len(self.get_teams())

        print("PUBG Mobile Tournament Schedule")
        print(f"Total Registered Teams: {total_teams}")

        if total_teams < 2:
            print("At least 2 teams are required!!!")

        else:
            print("Tournament schedule is ready!")
            print("Matches will be arranged successfully.")
