"""Standalone demonstration. Run with python -m tests.Hunzala.test_winner."""

if __name__ == "__main__":
    import os

    from src.Hunzala.bracket_manager import BracketManager
    from src.Hunzala.winner_declaration import WinnerDeclaration


    test_bracket_file = "data/test_brackets.json"
    test_winner_file = "data/test_winners.json"

    # Create a completed tournament bracket
    bracket_manager = BracketManager(test_bracket_file)

    bracket_manager.create_bracket(
        "T001",
        ["Team Alpha", "Team Bravo", "Team Charlie", "Team Delta"]
    )

    bracket_manager.generate_first_round("T001")

    bracket_manager.record_winner("T001", 1, "Team Alpha")
    bracket_manager.record_winner("T001", 2, "Team Charlie")

    bracket_manager.generate_next_round("T001")

    bracket_manager.record_winner("T001", 1, "Team Alpha")

    bracket_manager.generate_next_round("T001")

    # Declare the actual tournament champion
    manager = WinnerDeclaration(test_winner_file, test_bracket_file)

    manager.declare_winner("T001")

    # Try declaring another winner
    manager.declare_winner("T001")

    # Display winners
    manager.view_winners()

    # Remove temporary files
    for file in [test_bracket_file, test_winner_file]:
        if os.path.exists(file):
            os.remove(file)

    print("\nAll Integration Tests Completed!")
