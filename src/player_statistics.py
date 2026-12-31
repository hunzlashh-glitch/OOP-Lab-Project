from src.file_manager import FileManager
class PlayerStatistics:

    def __init__(self):
        self.__statistics = {}
        self.__file_manager = FileManager()

    def add_player_performance(self, player, match_id, kills, damage):
        if player is None:
            print("Player not found!!!")
            return

        if not match_id:
            print("Match ID is required!!!")
            return

        if not isinstance(kills, int) or isinstance(kills, bool):
            print("Kills must be a whole number!!!")
            return

        if not isinstance(damage, (int, float)) or isinstance(damage, bool):
            print("Damage must be a number!!!")
            return

        if not isinstance(kills, int) or isinstance(kills, bool):
            print("Kills must be a whole number!!!")
            return

        if not isinstance(damage, (int, float)) or isinstance(damage, bool):
            print("Damage must be a number!!!")
            return

        if not isinstance(kills, int) or isinstance(kills, bool):
            print("Kills must be a whole number!!!")
            return

        if not isinstance(damage, (int, float)) or isinstance(damage, bool):
            print("Damage must be a number!!!")
            return

        if kills < 0 or damage < 0:
            print("Kills and damage cannot be negative!!!")
            return

        player_id = player.get_user_id()

        if player_id not in self.__statistics:
            self.__statistics[player_id] = {
                "player_name": player.get_name(),
                "game_id": player.get_game_id(),
                "matches_played": 0,
                "total_kills": 0,
                "total_damage": 0,
                "best_kills": 0,
                "match_records": []
            }

        for record in self.__statistics[player_id]["match_records"]:
            if record["match_id"] == match_id:
                print("Player performance already recorded for this match!!!")
                return

        stats = self.__statistics[player_id]

        stats["matches_played"] += 1
        stats["total_kills"] += kills
        stats["total_damage"] += damage

        if kills > stats["best_kills"]:
            stats["best_kills"] = kills

        stats["match_records"].append({
            "match_id": match_id,
            "kills": kills,
            "damage": damage
        })

        print(f"Performance recorded for {player.get_name()}!")


    def get_average_kills(self, player_id):
        if player_id not in self.__statistics:
            print("Player statistics not found!!!")
            return 0

        stats = self.__statistics[player_id]

        if stats["matches_played"] == 0:
            return 0

        average = stats["total_kills"] / stats["matches_played"]
        return round(average, 2)


    def display_player_statistics(self, player_id):
        if player_id not in self.__statistics:
            print("Player statistics not found!!!")
            return

        stats = self.__statistics[player_id]

        print("\n========== PLAYER STATISTICS ==========")
        print(f"Player Name: {stats['player_name']}")
        print(f"Game ID: {stats['game_id']}")
        print(f"Matches Played: {stats['matches_played']}")
        print(f"Total Kills: {stats['total_kills']}")
        print(f"Total Damage: {stats['total_damage']}")
        print(f"Average Kills: {self.get_average_kills(player_id)}")
        print(f"Best Kills in a Match: {stats['best_kills']}")


    def display_all_statistics(self):
        if not self.__statistics:
            print("No player statistics available!!!")
            return

        print("\n========== ALL PLAYER STATISTICS ==========")

        for player_id in self.__statistics:
            stats = self.__statistics[player_id]

            print(f"\nPlayer ID: {player_id}")
            print(f"Player Name: {stats['player_name']}")
            print(f"Matches Played: {stats['matches_played']}")
            print(f"Total Kills: {stats['total_kills']}")
            print(f"Total Damage: {stats['total_damage']}")
            print(f"Average Kills: {self.get_average_kills(player_id)}")


    def save_statistics(self):
        statistics_list = []

        for player_id, stats in self.__statistics.items():
            player_record = stats.copy()
            player_record["player_id"] = player_id
            statistics_list.append(player_record)

        self.__file_manager.save_data(
            "player_statistics.json",
            statistics_list
        )

    def load_statistics(self):
        saved_data = self.__file_manager.load_data(
            "player_statistics.json"
        )

        self.__statistics = {}

        for record in saved_data:
            player_id = record["player_id"]

            self.__statistics[player_id] = {
                "player_name": record["player_name"],
                "game_id": record["game_id"],
                "matches_played": record["matches_played"],
                "total_kills": record["total_kills"],
                "total_damage": record["total_damage"],
                "best_kills": record["best_kills"],
                "match_records": record["match_records"]
            }

        print("Player statistics loaded successfully!")
