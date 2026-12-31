



class Team:

    def __init__(self, team_id, team_name, captain, limit=4):
        self.limit = limit

        self.__team_id = team_id
        self.__team_name = team_name
        self.__captain = captain
        self.__players = [captain]

    # Getters

    def get_team_id(self):
        return self.__team_id

    def get_team_name(self):
        return self.__team_name

    def get_captain(self):
        return self.__captain

    def get_players(self):
        return self.__players.copy()

    # Team Management

    def add_player(self, player):

        if len(self.__players) >= self.limit:
            print("Team is already full!!!")

        elif any(p.get_user_id() == player.get_user_id() for p in self.__players):
            print("Player already exists in team!!!")

        else:
            self.__players.append(player)
            print(f"{player.get_name()} added to {self.__team_name}")

    def remove_player(self, player):

        if player is self.__captain:
            raise ValueError("Cannot remove captain")
        if player in self.__players:
            self.__players.remove(player)
            print(f"{player.get_name()} removed from {self.__team_name}")

        else:
            print("Player not found!!!")

    def display_team(self):

        print("\n========== TEAM DETAILS ==========")

        print(f"Team ID: {self.__team_id}")
        print(f"Team Name: {self.__team_name}")
        print(f"Captain: {self.__captain.get_name()}")
        print(f"Total Players: {len(self.__players)}")

        print("\nTeam Members:")

        for position, player in enumerate(self.__players, start=1):

            print(f"{position}. {player.get_name()} | {player.get_user_id()} | PUBG ID: {player.get_game_id()}")