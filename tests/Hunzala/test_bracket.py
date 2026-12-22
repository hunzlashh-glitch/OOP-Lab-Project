"""Standalone demonstration. Run with python -m tests.Hunzala.test_bracket."""

if __name__ == "__main__":
    import os
    from src.Hunzala.bracket_manager import BracketManager

    test_file = "data/test_brackets.json"

    manager = BracketManager(test_file)

    # Create bracket
    manager.create_bracket(
        "T001",
        ["Team Alpha", "Team Bravo", "Team Charlie", "Team Delta"]
    )

    # Generate first round
    manager.generate_first_round("T001")

    # Declare first-round winners
    manager.record_winner("T001", 1, "Team Alpha")
    manager.record_winner("T001", 2, "Team Charlie")

    # Generate final round
    manager.generate_next_round("T001")

    # Declare final winner
    manager.record_winner("T001", 1, "Team Alpha")

    # Complete tournament
    manager.generate_next_round("T001")

    # Display bracket
    manager.view_bracket("T001")

    if os.path.exists(test_file):
        os.remove(test_file)

    print("\nAll Bracket Tests Completed!")
