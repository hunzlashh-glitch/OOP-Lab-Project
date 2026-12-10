
from abc import ABC, abstractmethod


class Tournament(ABC):

    def __init__(self, tournament_id, name, game, max_teams):

        self.__tournament_id = tournament_id
        self.__name = name
        self.__game = "PUBG"
        self.__max_teams = max_teams
        self.__teams = []

    # Getters

    def get_tournament_id(self):
        return self.__tournament_id

    def get_name(self):
        return self.__name

    def get_game(self):
        return self.__game

    def get_teams(self):
        return self.__teams

    # Tournament Management

    def add_team(self, team):

        if any(t.get_team_id() == team.get_team_id() for t in self.__teams):

            print("Team is already registered!!!")
            return False

        elif len(self.__teams) >= self.__max_teams:

            print("Tournament is full!!!")
            return False

        else:

            self.__teams.append(team)
            print(f"{team.get_team_name()} registered successfully!")
            return True
        
    def display_tournament(self):

        print(f"Tournament: {self.__name}")
        print(f"Game: {self.__game}")
        print(f"Total Teams: {len(self.__teams)}")

    @abstractmethod
    def generate_schedule(self):
        pass
