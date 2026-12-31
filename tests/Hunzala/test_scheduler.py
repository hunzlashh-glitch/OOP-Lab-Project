"""Standalone demonstration. Run with python -m tests.Hunzala.test_scheduler."""

if __name__ == "__main__":
    import os

    from src.Hunzala.match_scheduler import MatchScheduler

    test_file = "data/test_schedules.json"

    scheduler = MatchScheduler(test_file)

    scheduler.schedule_match(
        "T001",
        "Team Alpha",
        "Team Bravo",
        "2026-12-20",
        "18:00"
    )

    scheduler.view_schedules()

    print("\nTesting Tournament Schedules:")
    print(scheduler.get_tournament_schedules("T001"))

    print("\nTesting Schedule Update:")
    scheduler.update_schedule("M001", "2026-12-21", "19:00")

    print("\nTesting Schedule Deletion:")
    scheduler.delete_schedule("M001")

    if os.path.exists(test_file):
        os.remove(test_file)

    print("\nAll Basic Tests Completed!")
