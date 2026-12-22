"""Console entry point. Run python -m src.main or python src/main.py."""
import sys
from pathlib import Path
from getpass import getpass as hidden_password
from datetime import datetime

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.system import DataManager, create_event
from src.competition import FORMATS, Fixture, require
from src.player import Player
from src.leaderboard import Leaderboard


def getpass(prompt):
    # Windows getpass reads the console directly even when input is redirected.
    return hidden_password(prompt) if sys.stdin.isatty() else input(prompt)


def ask(label):
    value = input(label + " > ").strip()
    require(value, "A value is required")
    return value


def signup(store, role):
    uid = ask("Unique handle / in-game name").casefold()
    name, email = ask("Full name"), ask("Email")
    game_id = ask("Game ID") if role == "player" else ""
    store.register(uid, role, name, email, game_id, getpass("Password (8+ characters) > "))


def select(items, label):
    require(items, "No " + label + " available")
    for i, key in enumerate(items, 1):
        print(i, key)
    index = int(ask(label + " number"))
    require(1 <= index <= len(items), "Invalid number")
    return list(items)[index-1]


def show(event):
    print(event["name"], event["game"], event["mode"], event["status"],
          "Start", event["date"], "Prize", event["prize"], "Squad size", event["size"])
    for r, label, team in event["byes"]:
        print("Bye", r, label, team)
    for m in event["matches"]:
        print(m["id"], m["slot"], m["bracket"], "Round", m["round"], " vs ".join(m["teams"]),
              m["status"], m["scores"], "Referee", m["ref"])
    for title, individual in [("Standings", False), ("Player statistics", True)]:
        print(title)
        for key, row in Leaderboard.calculate_standings(event, individual).items():
            print(key, row)
    if event["status"] == "Completed":
        print("Champion", event["champion"], "Runner-up", event["runner_up"])


def dashboard(store, user, action):
    require(action in user.display_menu() + "profile password teams view history".split(), "Access denied")
    data = store.data
    users, teams, events = data["users"], data["teams"], data["events"]
    uid = user.get_user_id()
    if action == "profile":
        user.display_info()
        name, email = ask("New name"), ask("New email")
        require("@" in email, "Invalid email")
        users[uid].update(name=name, email=email)
    elif action == "password":
        user.set_password(getpass("New password > "))
        users[uid]["password"] = user.credential()
    elif action == "accounts":
        for key, row in users.items():
            print(key, row["role"], "active" if row["active"] else "disabled")
        op = ask("add / reset / toggle")
        if op == "add":
            signup(store, ask("player / organizer / referee / admin"))
        elif op in ("reset", "toggle"):
            key = select(users, "account")
            require(key != uid, "Use password for your own account")
            if op == "reset":
                target = store.user(key)
                target.set_password(getpass("Temporary password > "))
                users[key]["password"] = target.credential()
            else:
                if users[key]["active"]:
                    require(not any(m["status"] == "Live" and m["ref"] == key
                                    for e in events.values() for m in e["matches"]),
                            "Referee has a live match")
                users[key]["active"] = not users[key]["active"]
        else:
            raise ValueError("Unknown operation")
    elif action == "teams":
        for name, roster in teams.items():
            print(name, "Captain", roster[0], "Roster", ", ".join(roster))
    elif action == "join":
        name = select(teams, "team")
        require(uid not in teams[name], "Already a member")
        require(not any(name in e["teams"] for e in events.values()), "Roster already enrolled")
        requests = data.setdefault("requests", {}).setdefault(name, [])
        require(uid not in requests, "Already requested")
        requests.append(uid)
    elif action in ("team", "roster"):
        if action == "team":
            name = ask("New team name")
            require(name.casefold() not in {n.casefold() for n in teams}, "Name taken")
        else:
            name = select(teams, "team")
            require(not isinstance(user, Player) or teams[name][0] == uid, "Captain only")
            require(not any(name in e["teams"] for e in events.values()), "Roster already enrolled")
        requests = data.setdefault("requests", {}).get(name, [])
        print("Join requests", requests)
        players = [k for k,v in users.items() if v["role"] == "player" and v["active"]]
        print("Players", ", ".join(players))
        roster = [x.strip().casefold() for x in ask("Player handles, comma separated, captain first").split(",")]
        require(not isinstance(user, Player) or roster[0] == uid, "Put yourself first as captain")
        require(len(roster) == len(set(roster)) and set(roster) <= set(players), "Invalid roster")
        teams[name] = roster
        data["requests"][name] = [p for p in requests if p not in roster]
    elif action == "create":
        name = ask("Tournament name")
        require(name not in events and name not in data["history"], "Name taken")
        events[name] = create_event(name, ask("Game"), int(ask("Squad size")),
                                    ask("Start YYYY-MM-DD HH:00"), int(ask("Prize pool")),
                                    int(ask("Team capacity")), ask("single / double / league"))
    elif action == "history":
        show(data["history"][select(data["history"], "archive")])
    else:
        name = select(events, "event")
        e = events[name]
        engine = FORMATS[e["mode"]](e, events.values())
        if action == "view":
            show(e)
        elif action == "approve":
            require(e["status"] == "Pending", "Already approved")
            e["status"] = "Open"
        elif action == "delete":
            require(e["status"] in ("Pending","Open") or all(
                m["status"] == "Scheduled" for m in e["matches"]), "Already started")
            require(ask("Type event name to delete") == name, "Cancelled")
            del events[name]
        elif action == "enroll":
            team = select(teams, "team")
            require(not isinstance(user, Player) or teams[team][0] == uid, "Captain only")
            roster = store.build_team(team, e["size"])
            if users[uid]["role"] == "admin":
                engine.enroll_team(roster)
                e.setdefault("pending", {}).pop(team, None)
            else:
                require(e["status"] == "Open" and team not in e["teams"], "Not open or already enrolled")
                e.setdefault("pending", {})[team] = teams[team].copy()
                print("Awaiting admin review")
        elif action == "review":
            pending = e.get("pending", {})
            team = select(pending, "application")
            print(team, pending[team])
            decision = ask("approve / reject")
            require(decision in ("approve", "reject"), "Invalid decision")
            if decision == "approve":
                require(teams[team] == pending[team], "Roster changed. Reject and resubmit")
                engine.enroll_team(store.build_team(team, e["size"]))
            del pending[team]
        elif action == "schedule":
            require(not e.get("pending"), "Review pending applications first")
            if not e["date"]:
                e["date"] = datetime.strptime(ask("Start YYYY-MM-DD HH:00"), "%Y-%m-%d %H:00").isoformat(timespec="minutes")
            engine.generate_schedule()
            show(e)
        else:
            show(e)
            number = int(ask("Match ID"))
            require(1 <= number <= len(e["matches"]), "Invalid match")
            fixture = Fixture(e["matches"][number-1])
            if action == "assign":
                refs = [k for k,v in users.items() if v["role"] == "referee" and v["active"]]
                fixture.assign_referee(store.user(select(refs, "referee")))
            elif action == "start":
                fixture.start_match(user)
            elif action == "score":
                fixture.add_team_score(user, int(ask("First team total")), int(ask("Second team total")))
            elif action == "finish":
                engine.finish(number, user)
                if e["status"] == "Completed":
                    store.archive_tournament(e)
                show(e)


def main():
    store = DataManager(Path(__file__).resolve().parents[1] / "data")
    uid = None
    print("Esport Tournament Management")
    while True:
        try:
            users = store.data["users"]
            if not any(row["role"] == "admin" for row in users.values()):
                print("First use - create the administrator account")
                signup(store, "admin")
            elif uid is None:
                action = ask("login / register / exit").lower()
                if action in ("exit","7"):
                    return
                if action == "register":
                    signup(store, "player")
                elif action == "login":
                    key = ask("Handle").casefold()
                    password = getpass("Password > ")
                    require(key in users and users[key]["active"] and store.user(key).login(password),
                            "Invalid login or inactive account")
                    uid = key
                    continue
                else:
                    continue
            else:
                user = store.user(uid)
                actions = user.display_menu() + "profile password teams view history logout exit".split()
                print(uid, "|", " / ".join(actions))
                action = ask("Action").lower()
                require(action in actions, "Action unavailable")
                if action == "exit":
                    return
                if action == "logout":
                    uid = None
                    continue
                dashboard(store, user, action)
            store.save()
            print("Done")
        except ValueError as error:
            store = DataManager(store.path.parent)
            print(error)
        except (KeyboardInterrupt, EOFError):
            return


if __name__ == "__main__":
    main()
