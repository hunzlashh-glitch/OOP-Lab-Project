
from src.player import Player
from src.player_statistics import PlayerStatistics


# Create a sample player
player = Player(
    "P001",
    "Test Player",
    "test@example.com",
    "test123",
    "TestPlayer",
    "PUBG001"
)

# Create statistics manager
statistics = PlayerStatistics()

# Record player performance
statistics.add_player_performance(player, "M001", 5, 1200)
statistics.add_player_performance(player, "M002", 8, 1800)
statistics.add_player_performance(player, "M001", 10, 2000)

# Display statistics
statistics.display_player_statistics("P001")

# Save statistics
statistics.save_statistics()

# Load saved statistics
new_statistics = PlayerStatistics()
# Test invalid inputs
statistics.add_player_performance(None, "M003", 5, 1000)
statistics.add_player_performance(player, "", 5, 1000)
statistics.add_player_performance(player, "M003", -5, 1000)
statistics.add_player_performance(player, "M003", 5, -1000)
statistics.add_player_performance(player, "M003", 5.5, 1000)
statistics.add_player_performance(player, "M003", 5, "invalid")
new_statistics.load_statistics()

# Display loaded statistics
new_statistics.display_player_statistics("P001")
# Clean temporary test data
open("data/player_statistics.json", "w").write("[]")
