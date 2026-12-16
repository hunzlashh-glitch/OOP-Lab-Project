
from src.tournament_history import TournamentHistory


# Sample team for testing
class TestTeam:
    def get_team_name(self):
        return "Dplus"


# Sample tournament for testing
class TestTournament:
    def get_tournament_id(self):
        return "T001"

    def get_name(self):
        return "PUBG Championship"

    def get_game(self):
        return "PUBG"

    def get_teams(self):
        return [TestTeam()]


# Create tournament history manager
history = TournamentHistory()

# Add tournament
tournament = TestTournament()
history.add_tournament(tournament)

# Test empty tournament ID
history.declare_winner("", "Dplus")

# Test empty winner name
history.declare_winner("T001", "")

# Display tournament history
history.display_tournament_history("T001")

# Test invalid winner
history.declare_winner("T001", "Team Alpha")

# Declare valid winner
history.declare_winner("T001", "Dplus")

# Test duplicate winner declaration
history.declare_winner("T001", "Dplus")

# Display updated history
history.display_tournament_history("T001")

# Save history
history.save_history()

# Load history into a new object
new_history = TournamentHistory()
new_history.load_history()

# Display loaded history
new_history.display_all_history()
# Clean temporary test data
open("data/tournament_history.json", "w").write("[]")