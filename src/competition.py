"""Competition rules shared by the console and automated tests."""
from datetime import datetime, timedelta
from itertools import combinations
from dataclasses import dataclass, asdict

from abc import abstractmethod
from .user import User
from .match import Match
from .tournament import Tournament


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Referee(User):
    def display_menu(self):
        return ["start", "score", "finish"]


@dataclass(frozen=True)
class EsportTitle:
    name: str
    squad_size: int


class Scheduler:
    @staticmethod
    def slot(start, events):
        busy = {m["slot"] for e in events for m in e["matches"]}
        while start.isoformat(timespec="minutes") in busy:
            start += timedelta(hours=1)
        return start.isoformat(timespec="minutes")


class ScoreManager:
    @staticmethod
    def record_score(match, referee, scores):
        match.check(referee, "Live")
        require(len(scores) == 2 and all(type(n) is int and n >= 0 for n in scores),
                "Enter two nonnegative integer scores")
        return list(scores)


class Fixture(Match):
    def __init__(self, record):
        super().__init__(record["id"], record["id"])
        self.__record = record

    def get_status(self):
        return self.__record["status"]

    def get_team_scores(self):
        return dict(zip(self.__record["teams"], self.__record["scores"]))

    def check(self, referee, status):
        require(isinstance(referee, Referee) and referee.get_user_id() == self.__record["ref"],
                "Only the assigned referee can do that")
        require(self.get_status() == status, "Match must be " + status)

    def assign_referee(self, referee):
        require(isinstance(referee, Referee) and self.get_status() == "Scheduled",
                "Assign a referee before starting")
        self.__record["ref"] = referee.get_user_id()

    def start_match(self, referee):
        self.check(referee, "Scheduled")
        self.__record["status"] = "Live"

    def add_team_score(self, referee, a, b):
        self.__record["scores"] = ScoreManager.record_score(self, referee, [a, b])

    def display_match(self):
        print(self.get_match_id(), self.get_status(), self.get_team_scores())

    def complete_match(self, referee):
        self.check(referee, "Live")
        scores = self.__record["scores"]
        require(scores and scores[0] != scores[1], "Enter a decisive result first")
        self.__record["winner"] = self.__record["teams"][scores.index(max(scores))]
        self.__record["status"] = "Completed"


@dataclass
class PlayerStats:
    played: int = 0
    wins: int = 0
    losses: int = 0
    difference: int = 0

    def update(self, scored, conceded):
        self.played += 1
        self.wins += int(scored > conceded)
        self.losses += int(scored < conceded)
        self.difference += scored - conceded

    def summary(self):
        return dict(asdict(self), points=self.wins * 3,
                    win_rate=round(100 * self.wins / max(self.played, 1), 1))


def standings(event, individual=False):
    rows = {}
    for team, roster in event["teams"].items():
        for key in roster if individual else [team]:
            rows[key] = PlayerStats()
    for m in event["matches"]:
        if m["status"] == "Completed":
            for i, team in enumerate(m["teams"]):
                for key in event["teams"][team] if individual else [team]:
                    rows[key].update(m["scores"][i], m["scores"][1-i])
    order = sorted(rows, key=lambda k: (-rows[k].wins, -rows[k].difference))
    return {k: rows[k].summary() for k in order}


class BracketEngine(Tournament):
    def __init__(self, event, events):
        super().__init__(event["name"], event["name"], event["capacity"])
        self.event = event
        self.events = events

    def get_game(self):
        return self.event["game"]

    def get_teams(self):
        return list(self.event["teams"])

    def get_available_slots(self):
        return self.get_max_teams() - len(self.get_teams())

    def enroll_team(self, team):
        e = self.event
        names = [p.get_user_id() for p in team.get_players()]
        require(e["status"] == "Open" and self.get_available_slots(), "Registration closed or full")
        require(team.get_team_name() not in e["teams"], "Already enrolled")
        require(len(set(names)) == e["size"] == len(names), "Invalid squad size")
        require(not any(set(names).intersection(r) for r in e["teams"].values()),
                "Player already entered this event")
        e["teams"][team.get_team_name()] = names

    def generate_schedule(self):
        e = self.event
        require(e["status"] == "Open" and len(e["teams"]) >= 2, "Need an open event and two teams")
        e["status"] = "Running"
        self.round(self.get_teams(), "Upper")

    def round(self, teams, label):
        if len(teams) % 2:
            # Rotate byes among the teams with the fewest previous byes.
            previous = [entry[2] for entry in self.event["byes"]]
            bye = min(reversed(teams), key=previous.count)
            teams = [t for t in teams if t != bye] + [bye]
            self.event["byes"].append([self.event["round"], label, teams[-1]])
        for a, b in zip(teams[::2], teams[1::2]):
            self.fixture(a, b, label)

    def fixture(self, a, b, label):
        e = self.event
        start = datetime.fromisoformat(e["date"])
        if e["matches"]:
            start = datetime.fromisoformat(e["matches"][-1]["slot"]) + timedelta(hours=1)
        e["matches"].append(dict(id=len(e["matches"])+1, teams=[a,b], round=e["round"],
                                 bracket=label, slot=Scheduler.slot(start, self.events),
                                 status="Scheduled", ref=None, scores=[], winner=None))

    def finish(self, number, referee):
        e = self.event
        require(1 <= number <= len(e["matches"]), "Invalid match number")
        m = e["matches"][number-1]
        Fixture(m).complete_match(referee)
        if all(x["status"] == "Completed" for x in e["matches"]):
            e["round"] += 1
            self.process_match_result(m)

    def declare_champion(self, champion, second):
        self.event.update(status="Completed", champion=champion, runner_up=second)

    @abstractmethod
    def process_match_result(self, match):
        """Advance a completed round."""


class SingleElimination(BracketEngine):
    def process_match_result(self, match):
        remaining = [k for k,v in standings(self.event).items() if not v["losses"]]
        if len(remaining) == 1:
            self.declare_champion(remaining[0], next(t for t in match["teams"] if t != remaining[0]))
        else:
            self.round(remaining, "Upper")


class DoubleElimination(BracketEngine):
    def process_match_result(self, match):
        rows = standings(self.event)
        upper = [k for k,v in rows.items() if v["losses"] == 0]
        lower = [k for k,v in rows.items() if v["losses"] == 1]
        if len(upper + lower) == 1:
            champion = (upper + lower)[0]
            self.declare_champion(champion, next(t for t in match["teams"] if t != champion))
        elif len(upper + lower) == 2:
            self.fixture(*(upper + lower), "Grand final" if upper else "Reset final")
        else:
            self.round(upper, "Upper")
            self.round(lower, "Lower")


class RoundRobin(BracketEngine):
    def generate_schedule(self):
        e = self.event
        require(e["status"] == "Open" and len(e["teams"]) >= 2, "Need an open event and two teams")
        e["status"] = "Running"
        for a,b in combinations(self.get_teams(), 2):
            self.fixture(a, b, "League")

    def process_match_result(self, match):
        self.declare_champion(*list(standings(self.event))[:2])


FORMATS = {"single": SingleElimination, "double": DoubleElimination, "league": RoundRobin}
