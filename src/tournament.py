
from abc import ABC, abstractmethod


class Tournament(ABC):

    def __init__(self, tournament_id, name, max_teams):

        self.__tournament_id = tournament_id
        self.__name = name
        self.__game = "PUBG"
        if max_teams < 2:
            raise ValueError("Tournament must have at least 2 teams!!!")
        self.__max_teams = max_teams
        self.__teams = []

    # Getters

    def get_tournament_id(self):
        return self.__tournament_id

    def get_name(self):
        return self.__name

    def get_game(self):
        return self.__game

    def get_max_teams(self):
        return self.__max_teams

    def get_available_slots(self):
        return self.__max_teams - len(self.__teams)

    def get_teams(self):
        return self.__teams.copy()

    # Tournament Management

    def add_team(self, team):

        if any(t.get_team_id() == team.get_team_id() for t in self.__teams):

            print("Team is already registered!!!")
            return False

        elif any(p.get_user_id() == q.get_user_id() for t in self.__teams
                 for p in t.get_players() for q in team.get_players()):
            return False

        elif len(self.__teams) >= self.__max_teams:

            print("Tournament is full!!!")
            return False

        else:

            self.__teams.append(team)
            print(f"{team.get_team_name()} registered successfully!")
            return True
        
    def display_tournament(self):

        print("\n========== TOURNAMENT DETAILS ==========")

        print(f"Tournament ID: {self.__tournament_id}")
        print(f"Tournament Name: {self.__name}")
        print(f"Game: {self.__game}")
        print(f"Registered Teams: {len(self.__teams)}")
        print(f"Maximum Teams: {self.__max_teams}")
        print(f"Available Slots: {self.get_available_slots()}")
        print("\nRegistered Teams:")

        if not self.__teams:

            print("No teams registered yet!!!")

        else:

            for position, team in enumerate(self.__teams, start=1):

                print(f"{position}. {team.get_team_name()}")
    @abstractmethod
    def generate_schedule(self):
        pass
