import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_FOLDER = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_FOLDER) not in sys.path:
    sys.path.insert(0, str(SRC_FOLDER))

from player import Player
from team import Team
from pubg_tournament import PUBGTournament
from registration import Registration
from file_manager import FileManager

from src.Hunzala.bracket_manager import BracketManager
from src.Hunzala.match_manager import MatchManager
from src.Hunzala.match_scheduler import MatchScheduler
from src.Hunzala.winner_declaration import WinnerDeclaration
from src.player_statistics import PlayerStatistics
from src.tournament_history import TournamentHistory

def save_tournament_data(file_manager, tournament):

    tournament_data = []

    for registered_team in tournament.get_teams():

        tournament_data.append({
            "team_id": registered_team.get_team_id(),
            "team_name": registered_team.get_team_name(),
            "captain": registered_team.get_captain().get_user_id(),
            "players": [
                player.get_user_id()
                for player in registered_team.get_players()
            ]
        })

    file_manager.save_data("tournament.json", tournament_data)

def login():

    print("\n========== SYSTEM LOGIN ==========")
    print("1. Admin Login")
    print("2. Organizer Login")
    print("3. Player Login")
    print("4. Player Signup")

    choice = input("\nEnter your choice: ").strip()

    if choice == "1":

        for attempt in range(3):

            user_id = input("Enter Admin ID: ").strip()
            password = input("Enter Password: ").strip()

            if user_id == "admin0577" and password == "AWAN7866":

                print("\nAdmin Login Successful!")
                return "admin"

            print("Invalid ID or Password!!!")

        return None

    elif choice == "2":

        for attempt in range(3):

            user_id = input("Enter Organizer ID: ").strip()
            password = input("Enter Password: ").strip()

            if user_id == "organizer01" and password == "org7866":

                print("\nOrganizer Login Successful!")
                return "organizer"

            print("Invalid ID or Password!!!")

        return None

    elif choice == "3":

        user_id = input("Enter Email: ").strip()
        password = input("Enter Password: ").strip()

        players = FileManager().load_data("players.json")

        for player in players:

            if (
                player["email"].lower() == user_id.lower()
                and player.get("password") == password
            ):
                print("\nPlayer Login Successful!")
                return ("player", user_id)

        print("Invalid Email or Password!!!")
        return None

    elif choice == "4":
        return "signup"

    else:

        print("Invalid choice!!!")
        return None

def player_signup(file_manager):

    print("\n========== PLAYER SIGNUP ==========")

    name = input("Enter Full Name: ").strip()
    email = input("Enter Email: ").strip()
    password = input("Create Password: ").strip()
    user_ingame_name = input("Enter PUBG Ingame Name: ").strip()
    game_id = input("Enter PUBG Game ID: ").strip()

    if not all([name, email, password, user_ingame_name, game_id]):
        print("All fields are required!!!")
        return None

    players = file_manager.load_data("players.json")

    for player in players:
        if (
            player["email"].lower() == email.lower()
            or player["user_ingame_name"].lower() == user_ingame_name.lower()
            or str(player["game_id"]) == game_id
        ):
            print("Player account already exists!!!")
            return None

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
        "password": password,
        "game_name": "PUBG Mobile",
        "game_id": game_id
    }

    players.append(player_data)
    file_manager.save_data("players.json", players)

    print("\nPlayer Signup Successful!")
    player.display_info()

    return ("player", email)


def get_player_object(player_data):

    return Player(
        player_data["user_ingame_name"],
        player_data["name"],
        player_data["email"],
        "",
        player_data.get("game_name", "PUBG Mobile"),
        player_data["game_id"]
    )


def manage_bracket(tournament, bracket_manager, winner_declaration, tournament_history):

    tournament_id = tournament.get_tournament_id()
    team_names = [team.get_team_name() for team in tournament.get_teams()]

    while True:
        print("\n========== BRACKET MANAGEMENT ==========")
        print("1. Create Bracket")
        print("2. Generate First Round")
        print("3. View Bracket")
        print("4. Record Match Winner")
        print("5. Generate Next Round")
        print("6. Declare Tournament Winner")
        print("7. View Declared Winners")
        print("8. Back")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            bracket_manager.create_bracket(tournament_id, team_names)
        elif choice == "2":
            bracket_manager.generate_first_round(tournament_id)
        elif choice == "3":
            bracket_manager.view_bracket(tournament_id)
        elif choice == "4":
            try:
                match_number = int(input("Enter Match Number: ").strip())
                winner = input("Enter Winning Team Name: ").strip()
                bracket_manager.record_winner(tournament_id, match_number, winner)
            except ValueError:
                print("Invalid Match Number!!!")
        elif choice == "5":
            bracket_manager.generate_next_round(tournament_id)
        elif choice == "6":
            winner_declaration.declare_winner(tournament_id)
            winner = bracket_manager.get_tournament_winner(tournament_id)
            if winner:
                tournament_history.add_tournament(tournament)
                tournament_history.declare_winner(tournament_id, winner)
                tournament_history.save_history()
        elif choice == "7":
            winner_declaration.view_winners()
        elif choice == "8":
            return
        else:
            print("Invalid choice!!!")


def manage_match_schedule(tournament, match_scheduler):

    teams = [team.get_team_name() for team in tournament.get_teams()]

    while True:
        print("\n========== MATCH SCHEDULING ==========")
        print("1. Schedule Match")
        print("2. View All Schedules")
        print("3. Update Schedule")
        print("4. Delete Schedule")
        print("5. Back")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            if len(teams) < 2:
                print("At least two registered teams are required!!!")
                continue
            print("Registered Teams:", ", ".join(teams))
            team1 = input("Enter First Team: ").strip()
            team2 = input("Enter Second Team: ").strip()
            if team1 not in teams or team2 not in teams:
                print("Select teams from the registered teams list!!!")
                continue
            match_date = input("Enter Match Date (DD-MM-YYYY): ").strip()
            match_time = input("Enter Match Time (e.g. 06:00 PM): ").strip()
            match_scheduler.schedule_match(
                tournament.get_tournament_id(), team1, team2, match_date, match_time
            )
        elif choice == "2":
            match_scheduler.view_schedules()
        elif choice == "3":
            match_id = input("Enter Match ID: ").strip()
            new_date = input("Enter New Date: ").strip()
            new_time = input("Enter New Time: ").strip()
            match_scheduler.update_schedule(match_id, new_date, new_time)
        elif choice == "4":
            match_id = input("Enter Match ID: ").strip()
            match_scheduler.delete_schedule(match_id)
        elif choice == "5":
            return
        else:
            print("Invalid choice!!!")


def manage_matches(tournament, match_manager):

    teams = {team.get_team_name(): team for team in tournament.get_teams()}

    while True:
        print("\n========== MATCH MANAGEMENT ==========")
        print("1. Create Match")
        print("2. Start Match")
        print("3. Add Team Score")
        print("4. Complete Match")
        print("5. View Match")
        print("6. View All Matches")
        print("7. Back")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            match_id = input("Enter Match ID: ").strip()
            try:
                match_number = int(input("Enter Match Number: ").strip())
                match_manager.create_match(match_id, match_number)
            except ValueError:
                print("Invalid Match Number!!!")
        elif choice == "2":
            match_manager.start_match(input("Enter Match ID: ").strip())
        elif choice == "3":
            match_id = input("Enter Match ID: ").strip()
            team_name = input("Enter Team Name: ").strip()
            team = teams.get(team_name)
            if team is None:
                print("Team not found in this tournament!!!")
                continue
            try:
                placement_points = int(input("Enter Placement Points: ").strip())
                kill_points = int(input("Enter Kill Points: ").strip())
                match_manager.add_team_score(match_id, team, placement_points, kill_points)
            except ValueError:
                print("Points must be whole numbers!!!")
        elif choice == "4":
            match_manager.complete_match(input("Enter Match ID: ").strip())
        elif choice == "5":
            match_manager.display_match(input("Enter Match ID: ").strip())
        elif choice == "6":
            match_manager.view_all_matches()
        elif choice == "7":
            return
        else:
            print("Invalid choice!!!")


def record_player_statistics(file_manager, player_statistics):

    players = file_manager.load_data("players.json")
    if not players:
        print("No registered players found!!!")
        return

    print("\n========== REGISTERED PLAYERS ==========")
    for player_data in players:
        print(player_data["user_ingame_name"], "| Game ID:", player_data["game_id"])

    player_name = input("Enter Player Ingame Name: ").strip()
    selected_player = None

    for player_data in players:
        if player_data["user_ingame_name"].lower() == player_name.lower():
            selected_player = get_player_object(player_data)
            break

    if selected_player is None:
        print("Player not found!!!")
        return

    match_id = input("Enter Match ID: ").strip()
    try:
        kills = int(input("Enter Total Kills: ").strip())
        damage = float(input("Enter Total Damage: ").strip())
    except ValueError:
        print("Kills and damage must be numeric values!!!")
        return

    player_statistics.add_player_performance(selected_player, match_id, kills, damage)
    player_statistics.save_statistics()


def view_player_statistics(file_manager, player_statistics, player_email=None):

    if player_email:
        players = file_manager.load_data("players.json")
        for player_data in players:
            if player_data["email"].lower() == player_email.lower():
                player_statistics.display_player_statistics(player_data["user_ingame_name"])
                return
        print("Player Profile Not Found!!!")
    else:
        player_statistics.display_all_statistics()


def main():

    print("================================")
    print(" PUBG ESPORTS TOURNAMENT SYSTEM ")
    print("================================")

    file_manager = FileManager()

    data_folder = PROJECT_ROOT / "data"
    data_folder.mkdir(exist_ok=True)

    for file_name in ["brackets.json", "schedules.json", "winners.json",
                      "player_statistics.json", "tournament_history.json"]:
        file_path = data_folder / file_name
        if not file_path.exists():
            file_path.write_text("[]", encoding="utf-8")

    bracket_manager = BracketManager(str(data_folder / "brackets.json"))
    match_manager = MatchManager()
    match_scheduler = MatchScheduler(str(data_folder / "schedules.json"))
    winner_declaration = WinnerDeclaration(
        str(data_folder / "winners.json"),
        str(data_folder / "brackets.json")
    )

    player_statistics = PlayerStatistics()
    player_statistics.load_statistics()
    tournament_history = TournamentHistory()
    tournament_history.load_history()

    role = login()

    if role == "signup":
        role = player_signup(file_manager)

    if isinstance(role, tuple):

        role, player_email = role

    else:

        player_email = None

    if role == "player":

        while True:
            print("\n========== PLAYER DASHBOARD ==========")
            print("1. View My Profile")
            print("2. View My Team")
            print("3. View Tournament")
            print("4. Exit")
            print("5. View My Statistics")
            print("6. View Tournament History")

            choice = input("\nEnter your choice: ").strip()

            if choice == "1":

                players = file_manager.load_data("players.json")

                for player in players:

                    if player["email"].lower() == player_email.lower():

                        print("\n========== MY PROFILE ==========")
                        print(f"Name: {player['name']}")
                        print(f"Email: {player['email']}")
                        print(f"PUBG Name: {player['user_ingame_name']}")
                        print(f"Game: {player['game_name']}")
                        print(f"PUBG ID: {player['game_id']}")

                        break

                else:
                    print("Player Profile Not Found!!!")

            elif choice == "2":

                players = file_manager.load_data("players.json")
                teams = file_manager.load_data("teams.json")

                player_ingame_name = None

                for player in players:

                    if player["email"].lower() == player_email.lower():
                        player_ingame_name = player["user_ingame_name"]
                        break

                player_team = None

                for team in teams:

                    if any(
                        member.lower() == player_ingame_name.lower()
                        for member in team["players"]
                    ):
                        player_team = team
                        break

                if player_team is None:

                    print("You are not registered in any team!!!")

                else:

                    print("\n========== MY TEAM ==========")
                    print(f"Team Name: {player_team['team_name']}")
                    print(f"Team ID: {player_team['team_id']}")
                    print(f"Captain: {player_team['captain']}")

                    print("\nTeam Members:")

                    for member in player_team["players"]:
                        print(f"- {member}")

            elif choice == "3":

                tournament_details = file_manager.load_data("tournament_details.json")
                tournament_teams = file_manager.load_data("tournament.json")

                print("\n========== TOURNAMENT DETAILS ==========")

                print(f"Tournament Name: {tournament_details['name']}")
                print(f"Tournament ID: {tournament_details['tournament_id']}")
                print(f"Game: {tournament_details['game']}")
                print(f"Tournament Date: {tournament_details['tournament_date']}")
                print(f"Prize Pool: Rs. {tournament_details['prize_pool']}")
                print(f"Tournament Format: {tournament_details['tournament_format']}")
                print(f"Maximum Teams: {tournament_details['max_teams']}")
                print(f"Registered Teams: {len(tournament_teams)}")

            elif choice == "4":
                return

            elif choice == "5":
                view_player_statistics(file_manager, player_statistics, player_email)

            elif choice == "6":
                tournament_history.display_all_history()

            else:
                print("Invalid choice!!!")
            

    if role is None:

        print("Login Failed! Exiting System...")
        return

    

    tournament_details = file_manager.load_data("tournament_details.json")

    tournament = PUBGTournament(
        tournament_details["tournament_id"],
        tournament_details["name"],
        tournament_details["max_teams"],
        tournament_details["tournament_date"],
        tournament_details["prize_pool"],
        tournament_details["tournament_format"]
        )

    saved_tournament = file_manager.load_data("tournament.json")
    saved_players = file_manager.load_data("players.json")

    # Load previously registered tournament teams

    players_by_name = {}

    for player_data in saved_players:

        players_by_name[player_data["user_ingame_name"].lower()] = player_data

    for team_data in saved_tournament:

        captain_data = players_by_name.get(team_data["captain"].lower())

        if captain_data is None:
            print(f"Could not load {team_data['team_name']}: Captain not found!!!")
            continue

        captain = Player(
            captain_data["user_ingame_name"],
            captain_data["name"],
            captain_data["email"],
            "",
            "PUBG Mobile",
            captain_data["game_id"]
        )

        team = Team(
            team_data["team_id"],
            team_data["team_name"],
            captain
        )

        valid_team = True

        for member_name in team_data["players"]:

            if member_name.lower() == team_data["captain"].lower():
                continue

            member_data = players_by_name.get(member_name.lower())

            if member_data is None:
                print(
                    f"Could not load {team_data['team_name']}: "
                    f"Player {member_name} not found!!!"
                )
                valid_team = False
                break

            member = Player(
                member_data["user_ingame_name"],
                member_data["name"],
                member_data["email"],
                "",
                "PUBG Mobile",
                member_data["game_id"]
            )

            team.add_player(member)

        if valid_team:
            tournament.add_team(team)

    while True:

        if role == "admin":

            print("\n========== ADMIN DASHBOARD ==========")
            print("1. Register Player")
            print("2. View Registered Players")
            print("3. Create Team")
            print("4. Register Team in Tournament")
            print("5. View Tournament")
            print("6. Generate Schedule")
            print("7. Exit")
            print("8. Create / Update Tournament")
            print("9. Manage Tournament Bracket")
            print("10. Manage Match Schedule")
            print("11. Manage Match Results")
            print("12. Record Player Statistics")
            print("13. View Player Statistics")
            print("14. View Tournament History")

        elif role == "organizer":

            print("\n========== ORGANIZER DASHBOARD ==========")
            print("5. View Tournament")
            print("6. Generate Schedule")
            print("7. Exit")
            print("9. Manage Tournament Bracket")
            print("10. Manage Match Schedule")
            print("11. Manage Match Results")
            print("14. View Tournament History")

        choice = input("\nEnter your choice: ").strip()

        if role == "organizer" and choice not in ["5", "6", "7", "9", "10", "11", "14"]:

            print("Access Denied! Admin Permission Required!!!")
            continue

        if choice == "1":

            print("\n--- Player Registration ---")

            user_ingame_name = input("Enter Player Ingame Name: ").strip()
            name = input("Enter Name: ").strip()
            email = input("Enter Email: ").strip()
            password = input("Enter Password: ").strip()
            game_id = input("Enter PUBG Game ID: ").strip()

            if not all([user_ingame_name, name, email, password, game_id]):
                print("All fields are required!!!")
                continue

            players = file_manager.load_data("players.json")

            duplicate = False

            for existing_player in players:

                if (
                    existing_player["user_ingame_name"].lower() == user_ingame_name.lower()
                    or str(existing_player["game_id"]) == game_id
                ):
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
                    "password": password,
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
                    print(f"Game: {player['game_name']}")

        elif choice == "3":

            print("\n--- Create PUBG Team ---")

            team_name = input("Enter Team Name: ").strip()

            if not team_name:
                print("Team name cannot be empty!!!")
                continue

            teams = file_manager.load_data("teams.json")

            duplicate = False

            for existing_team in teams:

                if existing_team["team_name"].lower() == team_name.lower():
                    print("Team name already exists!!!")
                    duplicate = True
                    break

            if duplicate:
                continue

            players = file_manager.load_data("players.json")

            players_in_teams = []

            for existing_team in teams:

                for existing_player in existing_team["players"]:

                    if isinstance(existing_player, list):

                        for player_name in existing_player:
                            players_in_teams.append(player_name.lower())
                    else:
                        players_in_teams.append(existing_player.lower())
            captain_name = input("Enter Captain Ingame Name: ").strip()

            if not captain_name:
                print("Captain name cannot be empty!!!")
                continue

            if captain_name.lower() in players_in_teams:
                print("Captain is already in a team!!!")
                continue

            captain_data = None

            for player_data in players:

                if player_data["user_ingame_name"].lower() == captain_name.lower():
                    captain_data = player_data
                    break

            if captain_data is None:
                print("Captain not found!!!")
                continue

            team_id = f"T{len(teams) + 1:03d}"

            captain = Player(
                captain_data["user_ingame_name"],
                captain_data["name"],
                captain_data["email"],
                "",
                "PUBG Mobile",
                captain_data["game_id"]
            )

            team = Team(team_id, team_name, captain)
            team_players = [captain_data["user_ingame_name"]]

            while len(team_players) < 4:

                member_name = input("Enter Player Ingame Name: ").strip()
                member_game_id = input("Enter PUBG Game ID: ").strip()

                if not member_name or not member_game_id:
                    print("Ingame Name and PUBG ID are required!!!")
                    continue

                member_data = None

                for player_data in players:

                    if (
                        player_data["user_ingame_name"].lower() == member_name.lower()
                        and str(player_data["game_id"]) == member_game_id
                    ):
                        member_data = player_data
                        break

                if member_data is None:
                    print("Invalid Ingame Name or PUBG ID!!!")

                elif member_name.lower() in [player.lower() for player in team_players]:
                    print("Player already added!!!")

                elif member_name.lower() in players_in_teams:
                    print("Player already belongs to another team!!!")

                else:

                    new_player = Player(
                        member_data["user_ingame_name"],
                        member_data["name"],
                        member_data["email"],
                        "",
                        "PUBG Mobile",
                        member_data["game_id"]
                    )

                    team.add_player(new_player)
                    team_players.append(member_data["user_ingame_name"])

            print("Complete PUBG Squad Created!")
            team.display_team()

            team_data = {
                "team_id": team_id,
                "team_name": team_name,
                "captain": captain_data["user_ingame_name"],
                "players": team_players
            }

            teams.append(team_data)

            file_manager.save_data("teams.json", teams)

            print("Team saved successfully!")

        elif choice == "4":

            print("\n--- Tournament Registration ---")

            teams = file_manager.load_data("teams.json")
            players = file_manager.load_data("players.json")

            if not teams:
                print("No teams available!!!")
                continue

            for team_data in teams:
                print(f"{team_data['team_id']} | {team_data['team_name']}")

            selected_id = input("\nEnter Team ID: ").strip()

            selected_team = None

            for team_data in teams:

                if team_data["team_id"].lower() == selected_id.lower():
                    selected_team = team_data
                    break

            if selected_team is None:
                print("Team not found!!!")
                continue

            captain_data = None

            for player_data in players:

                if (
                    player_data["user_ingame_name"].lower()
                    == selected_team["captain"].lower()
                ):
                    captain_data = player_data
                    break

            if captain_data is None:
                print("Captain not found!!!")
                continue

            captain = Player(
                captain_data["user_ingame_name"],
                captain_data["name"],
                captain_data["email"],
                "",
                "PUBG Mobile",
                captain_data["game_id"]
            )

            team = Team(
                selected_team["team_id"],
                selected_team["team_name"],
                captain
            )

            team_is_valid = True

            for member_name in selected_team["players"]:

                if member_name.lower() == selected_team["captain"].lower():
                    continue

                member_data = None

                for player_data in players:

                    if player_data["user_ingame_name"].lower() == member_name.lower():
                        member_data = player_data
                        break

                if member_data is None:
                    print(f"Player {member_name} not found!!!")
                    team_is_valid = False
                    break

                member = Player(
                    member_data["user_ingame_name"],
                    member_data["name"],
                    member_data["email"],
                    "",
                    "PUBG Mobile",
                    member_data["game_id"]
                )

                team.add_player(member)

            if not team_is_valid:
                continue

            registration_id = f"R{len(tournament.get_teams()) + 1:03d}"

            registration = Registration(
                registration_id,
                team,
                tournament
            )

            registration.register_team()

            if registration.get_status() == "Approved":
                save_tournament_data(file_manager, tournament)

            registration.display_registration()

        elif choice == "5":

            print("\n--- Tournament Details ---")
            tournament.display_tournament()

        elif choice == "6":

            tournament.generate_schedule()

        elif choice == "7":

            print("\nExiting System...")
            break


        elif choice == "8":

            print("\n========== CREATE / UPDATE TOURNAMENT ==========")

            tournament_name = input("Enter Tournament Name: ").strip()
            tournament_date = input("Enter Tournament Date (DD-MM-YYYY): ").strip()

            try:

                max_teams = int(input("Enter Maximum Teams: "))
                prize_pool = int(input("Enter Prize Pool: "))

                tournament_format = input(
                    "Enter Format (Single Elimination / Round Robin): "
                ).strip()

                if not tournament_name or not tournament_date:
                    print("Tournament Name and Date are required!!!")
                    continue

                if max_teams < 2:
                    print("Tournament must have at least 2 teams!!!")
                    continue

                if prize_pool < 0:
                    print("Invalid Prize Pool!!!")
                    continue

                if tournament_format not in ["Single Elimination", "Round Robin"]:
                    print("Invalid Tournament Format!!!")
                    continue

                if max_teams < len(tournament.get_teams()):
                    print("Maximum Teams cannot be less than registered teams!!!")
                    continue

                updated_tournament = PUBGTournament(
                    "T001",
                    tournament_name,
                    max_teams,
                    tournament_date,
                    prize_pool,
                    tournament_format
                )

                for team in tournament.get_teams():
                    updated_tournament.add_team(team)

                tournament = updated_tournament

                tournament_details = {
                    "tournament_id": tournament.get_tournament_id(),
                    "name": tournament.get_name(),
                    "game": tournament.get_game(),
                    "max_teams": tournament.get_max_teams(),
                    "tournament_date": tournament.get_tournament_date(),
                    "prize_pool": tournament.get_prize_pool(),
                    "tournament_format": tournament.get_tournament_format()
                }

                file_manager.save_data(
                    "tournament_details.json",
                    tournament_details
                )

                print("\nTournament Created / Updated Successfully!")

            except ValueError:
                print("Invalid Numeric Value!!!")


        elif choice == "9":

            manage_bracket(tournament, bracket_manager, winner_declaration, tournament_history)

        elif choice == "10":

            manage_match_schedule(tournament, match_scheduler)

        elif choice == "11":

            manage_matches(tournament, match_manager)

        elif choice == "12" and role == "admin":

            record_player_statistics(file_manager, player_statistics)

        elif choice == "13" and role == "admin":

            view_player_statistics(file_manager, player_statistics)

        elif choice == "14":

            tournament_history.display_all_history()

        else:

            print("Invalid choice!!!")


if __name__ == "__main__":
    main()
