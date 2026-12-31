import json
from pathlib import Path
from datetime import datetime
from .admin import Admin
from .player import Player
from .organizer import Organizer
from .team import Team
from .competition import FORMATS, EsportTitle, Referee, require


ROLES = {"admin": Admin, "organizer": Organizer, "player": Player, "referee": Referee}


def create_event(name, game, size, date, prize, capacity, mode):
    title = EsportTitle(game, size)
    require(name and game and size > 0 and capacity >= 2 and prize >= 0, "Invalid event details")
    require(mode in FORMATS, "Use single, double or league")
    start = datetime.strptime(date, "%Y-%m-%d %H:%M") if date else None
    require(start is None or start.minute == 0, "Choose an hour on the hour")
    return dict(name=name, game=title.name, size=title.squad_size, date=start.isoformat(timespec="minutes") if start else None,
                prize=prize, capacity=capacity, mode=mode, teams={}, matches=[], byes=[],
                status="Pending", round=1)


class DataManager:
    def __init__(self, folder):
        self.path = Path(folder) / "system.json"
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf8"))
        else:
            self.data = self.import_legacy()

    def import_legacy(self):
        def read(key):
            path = self.path.with_name(key + ".json")
            return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else []

        users = {}
        for p in read("players"):
            users[p["user_ingame_name"].casefold()] = dict(
                role="player", name=p["name"], email=p["email"], game_id=str(p["game_id"]),
                password=None, active=True)
        teams = {}
        for t in read("teams"):
            captain = t["captain"].casefold()
            roster = [captain]
            for entry in t["players"]:
                for uid in entry if isinstance(entry, list) else [entry]:
                    if uid.casefold() not in roster:
                        roster.append(uid.casefold())
            teams[t["team_name"]] = roster
        e = create_event("PUBG Championship", "PUBG Mobile", 4, None, 0, 16, "single")
        e.update(status="Open", date=None)
        for t in read("tournament"):
            name = t["team_name"]
            e["teams"][name] = teams[name].copy()
        return dict(users=users, teams=teams, events={e["name"]: e} if e["teams"] else {}, history={})

    def save(self):
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(self.data, indent=2), encoding="utf8")
        temp.replace(self.path)

    def archive_tournament(self, event):
        require(event["status"] == "Completed", "Event is still active")
        name = event["name"]
        self.data["history"][name] = self.data["events"].pop(name)

    def user(self, uid):
        row = self.data["users"][uid]
        args = [uid, row["name"], row["email"], ""]
        if row["role"] == "player":
            args.extend(["Esport", row["game_id"]])
        elif row["role"] in ("admin", "organizer"):
            args.append(row["role"])
        user = ROLES[row["role"]](*args)
        user.restore_credential(row["password"])
        return user

    def register(self, uid, role, name, email, game_id, password):
        users = self.data["users"]
        require(uid and "," not in uid and uid == uid.casefold() and uid not in users, "Handle unavailable")
        require(role in ROLES and name and "@" in email, "Invalid role, name or email")
        if role == "player":
            require(game_id and all(r["game_id"] != game_id for r in users.values()), "Invalid or duplicate game ID")
        require(len(password) >= 8, "Use at least eight characters")
        users[uid] = dict(role=role, name=name, email=email, game_id=game_id, active=True, password=None)
        user = self.user(uid)
        user.set_password(password)
        users[uid]["password"] = user.credential()

    def build_team(self, name, size):
        roster = self.data["teams"][name]
        require(len(roster) == size, "Roster must match the event squad size")
        require(all(self.data["users"][p]["active"] for p in roster), "Inactive player")
        team = Team(name, name, self.user(roster[0]), size)
        for uid in roster[1:]:
            team.add_player(self.user(uid))
        return team
