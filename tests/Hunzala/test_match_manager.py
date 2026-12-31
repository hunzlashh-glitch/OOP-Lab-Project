"""Standalone demonstration. Run with python -m tests.Hunzala.test_match_manager."""

if __name__ == "__main__":
    from src.Hunzala.match_manager import MatchManager


    class TestTeam:

        def __init__(self, name):
            self.__name = name

        def get_team_name(self):
            return self.__name


    manager = MatchManager()

    team1 = TestTeam("Team Alpha")
    team2 = TestTeam("Team Bravo")


    print("\n===== TESTING MATCH CREATION =====")

    manager.create_match("M001", 1)


    print("\n===== TESTING DUPLICATE MATCH ID =====")

    manager.create_match("M001", 2)


    print("\n===== TESTING DUPLICATE MATCH NUMBER =====")

    manager.create_match("M002", 1)


    print("\n===== TESTING MATCH START =====")

    manager.start_match("M001")


    print("\n===== TESTING SCORE MANAGEMENT =====")

    manager.add_team_score("M001", team1, 10, 15)
    manager.add_team_score("M001", team2, 5, 10)


    print("\n===== TESTING INVALID SCORE =====")

    manager.add_team_score("M001", team1, -5, 10)


    print("\n===== TESTING MATCH DISPLAY =====")

    manager.display_match("M001")


    print("\n===== TESTING MATCH COMPLETION =====")

    manager.complete_match("M001")


    print("\n===== TESTING ALL MATCHES =====")

    manager.view_all_matches()


    print("\nAll Match Manager Tests Completed!")
