
import file_manager
from player import Player
from admin import Admin
from organizer import Organizer
from team import Team
from pubg_tournament import PUBGTournament
from registration import Registration
from match import Match
from leaderboard import Leaderboard
from file_manager import FileManager


def main():

    print("================================")
    print(" PUBG ESPORTS TOURNAMENT SYSTEM ")
    print("================================")

    file_manager = FileManager()

    while True:

        print("\n1. Register Player")
        print("2. View Registered Players")
        print("3. Create Team")
        print("4. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":

            print("\n--- Player Registration ---")

            user_ingame_name = input("Enter Player Ingame Name: ")
            name = input("Enter Name: ")
            email = input("Enter Email: ")
            password = input("Enter Password: ")
            game_id = input("Enter PUBG Game ID: ")

            players = file_manager.load_data("players.json")

            duplicate = False

            for existing_player in players:

                if (existing_player["user_ingame_name"].lower() == user_ingame_name.lower()
                    or existing_player["game_id"] == game_id):

                    print("Player Ingame Name or PUBG ID already exists!!!")
                    duplicate = True
                    break

            if not duplicate:

                player = Player(
                    user_ingame_name,
                    name,
                    email,
                    password,
                    "PUBG Mobile",
                    game_id
                )

                player_data = {
                    "user_ingame_name": user_ingame_name,
                    "name": name,
                    "email": email,
                    "game_name": "PUBG Mobile",
                    "game_id": game_id
                }

                players.append(player_data)

                file_manager.save_data("players.json", players)

                print("Player registered successfully!")

                player.display_info()

        elif choice == "2":

            print("\n--- Registered Players ---")

            players = file_manager.load_data("players.json")

            if not players:

                print("No players registered yet!!!")

            else:

                for player in players:

                    print("------------------------")
                    print(f"Ingame Name: {player['user_ingame_name']}")
                    print(f"Name: {player['name']}")
                    print(f"Email: {player['email']}")
                    print(f"Game: {player['game_name']}")
                    print(f"PUBG ID: {player['game_id']}")

        
        elif choice == "3":

            print("\n--- Create PUBG Team ---")

            
            
            team_name = input("Enter Team Name: ")

            teams = file_manager.load_data("teams.json")
            team_id = f"T{len(teams) + 1:03d}"

            captain_name = input("Enter Captain Ingame Name: ")

            players = file_manager.load_data("players.json")

            captain = None

            for player in players:

                if player["user_ingame_name"].lower() == captain_name.lower():

                    captain = Player(
                        player["user_ingame_name"],
                        player["name"],
                        player["email"],
                        "",
                        "PUBG Mobile",
                        player["game_id"]
                    )

                    break

            if captain is None:

                print("Captain not found!!!")

            else:

                team = Team(team_id, team_name, captain)                
                team_players = [captain_name]

                while len(team_players) < 4:

                    member_name = input("Enter Player Ingame Name: ")
                    member_game_id = input("Enter PUBG Game ID: ")

                    member = None

                    for player in players:

                        if (player["user_ingame_name"].lower() == member_name.lower()
                            and player["game_id"] == member_game_id):

                            member = player
                            break

                    if member is None:

                        print("Invalid Ingame Name or PUBG ID!!!")

                    elif member_name.lower() in [p.lower() for p in team_players]:

                        print("Player already added!!!")

                    else:

                        new_player = Player(
                            member["user_ingame_name"],
                            member["name"],
                            member["email"],
                            "",
                            "PUBG Mobile",
                            member["game_id"]
                        )

                        team.add_player(new_player)
                        team_players.append(member["user_ingame_name"])

                print("Complete PUBG Squad Created!")

                team.display_team()

                team_data = {
                    "team_id": team_id,
                    "team_name": team_name,
                    "captain": captain_name,
                    "players": [team_players]
                    }

                teams.append(team_data)

                file_manager.save_data("teams.json", teams)

                print("Team saved successfully!")


        elif choice == "4":

            print("\nExiting System...")
            break

        else:

            print("Invalid choice!!!")


if __name__ == "__main__":
    main()
