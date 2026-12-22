# Esport Tournament Management System

## Purpose and scope

A spreadsheet can show two different teams claiming the same player, or a winner who no longer matches the latest score. This local Python console gives organizers one registration record per event and derives standings from completed fixtures. It supports four roles and three head-to-head competition formats. The [user manual](../README.md) covers installation, accounts and a complete demonstration.

## Requirements and allocation

The assignment divides responsibilities as follows. These are the planned responsibilities from the brief.

| Member | Components | Active implementation | Report sections |
|---|---|---|---|
| Muhammad Ehtisham Sarwar, SU92-BSAIM-F25-357 | 1 players, 2 teams, 3 creation, 4 enrollment, 13 dashboard | DataManager, User subclasses, Team, create_event, dashboard | Scope, use cases, manual |
| Hunzla Athar, SU92-BSAIM-F25-281 | 5 scheduling, 6 matches, 9 brackets, 10 results | Scheduler, Fixture, Referee and BracketEngine in competition.py | UML and algorithms |
| Bilal Akram, SU92-BSAIM-F25-274 | 7 scoring, 8 standings, 11 player stats, 12 history | ScoreManager, Leaderboard, PlayerStats, DataManager | Design, schema, tests and defense |
| All members | 14 documentation | README, this report, test evidence and PowerPoint | Integrated submission |

## Use cases

| Actor and precondition | Main flow and outcome | Exception |
|---|---|---|
| Player with an active account | Create a squad or ask to join. Captain submits the complete squad to an open event. | A repeated handle or wrong squad size blocks entry. |
| Organizer with registered teams | Set up an event. After admin approval and enrollment, schedule matches and assign referees. | Pending applications or fewer than two teams block scheduling. |
| Admin with a pending application | Inspect roster, accept or reject. Acceptance freezes the event roster. | A changed roster needs a new application. A player already in the event cannot enter again. |
| Assigned referee with a scheduled match | Start play, enter totals in fixture order and confirm. The system advances the round when all matches finish. | A negative total, unauthorized action or tied final result fails. A live tie can be corrected. |
| Any signed-in user | Open history to inspect results, statistics and the final two places. | Unfinished events remain under view. |

## Design and class diagram

Inheritance shares login and profile behavior among four roles. Abstraction requires each User to provide a menu and each Tournament to generate a schedule. Polymorphism lets finish dispatch to the selected format's process_match_result. Encapsulation keeps the password digest and fixture record private to their objects. Team returns a copy of its roster. The application trusts local JSON and code with direct access to the records.

Open the diagrams in a Mermaid-capable Markdown viewer. A plus indicates public access, a minus private access and a hash protected access by Python convention.

```mermaid
classDiagram
class User {
  <<abstract>>
  -str user_id
  -str name
  -str email
  -str password
  #_digest(password,salt)
  +login(password)
  +display_menu()*
}
User <|-- Admin
User <|-- Organizer
User <|-- Referee
User <|-- Player
class Player {
  -str game_id
  +get_game_id()
}
class Team {
  -Player captain
  -list players
  +int limit
  +add_player(player)
  +remove_player(player)
}
Team "1" o-- "1..*" Player
class Tournament {
  <<abstract>>
  -int max_teams
  +generate_schedule()*
}
class BracketEngine {
  <<abstract>>
  +dict event
  +enroll_team(team)
  +finish(number,referee)
  +process_match_result(match)*
  +declare_champion(champion,second)
}
Tournament <|-- BracketEngine
BracketEngine <|-- SingleElimination
BracketEngine <|-- DoubleElimination
BracketEngine <|-- RoundRobin
BracketEngine ..> Team
BracketEngine ..> Scheduler
BracketEngine "1" *-- "0..*" Fixture : owns records
Match <|-- Fixture
class Fixture {
  -dict record
  +assign_referee(referee)
  +start_match(referee)
  +add_team_score(referee,a,b)
  +complete_match(referee)
}
Fixture --> Referee : checks ID
Fixture ..> ScoreManager
class Scheduler {
  +slot(start,events)
}
class ScoreManager {
  +record_score(match,referee,scores)
}
class PlayerStats {
  +int played
  +int wins
  +int losses
  +int difference
  +summary()
}
Leaderboard ..> PlayerStats
class DataManager {
  +dict data
  +register()
  +build_team()
  +archive_tournament(event)
  +save()
}
DataManager ..> User
DataManager ..> Team
DataManager ..> BracketEngine : stores event records
```

## Scheduling and bracket algorithm

The first draw pairs teams in enrollment order. For an odd group the last eligible team with the fewest previous byes advances without a match. A bye earns no points. Later knockout rounds order survivors by wins, score difference and original entry order. Each round waits for every fixture to finish. The scheduler uses one shared playing area and advances an hour until it finds an unused slot across active events. Times are local and advisory.

Single elimination removes teams after one loss. Double elimination pairs unbeaten teams separately from one-loss teams and eliminates teams after two losses. If the lower finalist wins the grand final, both teams have one loss and play again. Round robin creates n(n−1)/2 fixtures. A win earns three points. Score difference breaks equal points, then enrollment order resolves an exact tie. All formats require decisive scores. The knockout champion comes from elimination results even when another team has more total points.

### Sequence diagram

```mermaid
sequenceDiagram
actor O as Organizer
participant E as BracketEngine
participant S as Scheduler
actor R as Referee
participant F as Fixture
participant D as DataManager
O->>E: generate_schedule()
loop Each pair
 E->>S: slot(start, events)
 S-->>E: First free hour
end
O->>F: assign_referee(referee)
R->>F: start_match(referee)
R->>F: add_team_score(referee, a, b)
F->>F: Validate identity, state and totals
R->>E: finish(number, referee)
E->>F: complete_match(referee)
alt Round complete
 E->>E: process_match_result(match)
 alt Champion decided
  E-->>D: Console archives completed event
 else More teams remain
  E->>S: Reserve next round
 end
end
D->>D: Save current state
```

### Activity diagram

```mermaid
flowchart TD
 A[Approve event and teams] --> B{Two or more eligible teams?}
 B -->|No| A
 B -->|Yes| C[Pair teams and allocate byes]
 C --> D[Find free hours and assign referees]
 D --> E[Assigned referee starts match]
 E --> F[Enter score]
 F --> G{Decisive and valid?}
 G -->|No| F
 G -->|Yes| H[Lock result and update standings]
 H --> I{All fixtures complete?}
 I -->|No| E
 I -->|Yes| J{Champion known?}
 J -->|No| C
 J -->|Yes| K[Archive champion, runner-up and fixtures]
```

## Persistence and limits

DataManager saves a JSON object in data/system.json by writing a temporary file and replacing the prior save. The original PUBG files supply the initial import. The independent scripts in src/Hunzala remain available for standalone demonstrations. The integrated console uses competition.py for role checks and automatic progression.

| Key | Stored values |
|---|---|
| users | Lowercase handle mapped to role, name, email, game ID, active flag and salted password digest. Imported accounts begin with a null credential. |
| teams and requests | Team name mapped to ordered handles with captain first, plus separate join requests. |
| events | Name mapped to game, squad size, capacity, prize, date, mode, status, frozen rosters, pending applications, round, byes and matches. |
| matches within each event | Event-local ID, pair in scoring order, time slot, bracket, round, referee ID, status, totals and winner. |
| history | Completed event snapshots including champion and runner-up. Statistics derive from locked scores each time a user views them. |

This is a single-process lab application. The referee enters team totals. Every enrolled member receives the team result. Substitutions, game-server verification and concurrent network clients are outside this version.

## Verification

[Recorded run](tests.txt) and [test source](../tests/test_system.py). The format test checks 16 sizes per format, from 2 to 17 teams. The other tests check the reset final, slot conflicts, invalid scores, roster limits, credential checks, legacy import and a restart during a live match.

For the console test, p scores 2 and q scores 5. After reopening the archive, q has one win in one match, a score difference of +3 and a win rate of 100%. The expected final line is shown below.

    Champion q Runner-up p

