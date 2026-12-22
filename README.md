# Esport Tournament Management System

BSAI Section 3E • OOP Lab and Theory

Run these commands from the project root in a terminal with Python 3.10 or later. The app uses only the standard library. The tests ran under Python 3.14.

    python -m src.main
    python -m unittest discover -v

## First run

Create the first admin account when prompted. Use a unique handle without commas, an email address and a password of at least eight characters. Password entry is hidden. Type `login` and supply the handle and password. At a dashboard, enter a command by name. Choose numbered items by number.

The first save imports the old players, teams and tournament into `data/system.json`. The original files remain unchanged. The sample PUBG Championship needs a start date when you schedule it. Imported players have no password. Use `accounts`, then `reset`, and have each player change their temporary password using `password`. Use `accounts` then `toggle` to disable or reactivate an account.

Run only one copy at a time. Back up system.json while the app is closed. It contains personal data and salted password hashes. Git ignores this file.

## Demonstrate a complete tournament

1. As admin, use `accounts` then `add` to create a referee and two players. Alternatively, players can use `register` when logged out. Use `logout` to switch roles.
2. Use `team` twice. For a solo demo enter one player handle per team. For squads, enter all handles separated by commas with the captain first. Players can use `join` to request membership. The captain uses `roster` to review requests and supply the full roster before enrollment.
3. Use `create` to enter an event name, game, squad size 1, a local start such as `2027-02-10 14:00`, a whole-number prize, capacity 2 and format `single`. Other choices are `double` and `league`.
4. Use `approve` on the new event. Use `enroll` once per team. Admin enrollment is immediate. An organizer or captain submits an application that the admin accepts or rejects with `review`.
5. Use `schedule`, then `assign` to choose the match ID and referee. The organizer can also do this. Use `delete` only to cancel an event before play begins.
6. Log in as the assigned referee. Use `start`, `score` and `finish` on the same match. Enter the two totals in fixture order. You can correct a live score. A tie requires a deciding result. Finishing locks it permanently through the menu.
7. Use `view` for active fixtures and statistics. Assign referees to newly generated matches after each round. Use `history` for completed tournaments, including champion and runner-up. Use `exit` to close.

[Project report and diagrams](docs/Report.md) · [Automated test log](docs/tests.txt) · [Defense slides](docs/Defense.pptx)
