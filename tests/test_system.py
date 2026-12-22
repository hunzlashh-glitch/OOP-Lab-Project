from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

from src.main import dashboard
from src.system import DataManager, create_event
from src.competition import FORMATS, Fixture, Referee, standings


class SystemTests(TestCase):
    def setUp(self):
        self.ref = Referee("ref", "Ref", "r@x", "")
        self.other = Referee("other", "Other", "o@x", "")

    def setup_event(self, mode="single", n=2, others=()):
        e = create_event("Cup", "Test", 1, "2027-01-01 15:00", 100, n, mode)
        e.update(status="Open", teams={str(i): [str(i)] for i in range(n)})
        engine = FORMATS[mode](e, [e, *others])
        engine.generate_schedule()
        return engine

    def play(self, engine, m, scores=(2, 1)):
        f = Fixture(m)
        f.assign_referee(self.ref)
        f.start_match(self.ref)
        f.add_team_score(self.ref, *scores)
        engine.finish(m["id"], self.ref)

    def test_formats(self):
        for mode in FORMATS:
            for n in range(2, 18):
                with self.subTest(mode=mode, n=n):
                    engine = self.setup_event(mode, n)
                    e = engine.event
                    for m in e["matches"]:
                        self.assertLessEqual(m["id"], n*n)
                        self.play(engine, m)
                    self.assertEqual(e["status"], "Completed")
                    self.assertNotEqual(e["champion"], e["runner_up"])
                    self.assertEqual(len(e["matches"]), {"single": n-1, "double": 2*n-2,
                                                         "league": n*(n-1)//2}[mode])
                    self.assertEqual(len({m["slot"] for m in e["matches"]}), len(e["matches"]))
                    self.assertEqual(sum(r["played"] for r in standings(e, True).values()), 2*len(e["matches"]))

    def test_reset_final(self):
        engine = self.setup_event("double")
        matches = engine.event["matches"]
        self.play(engine, matches[0])
        self.play(engine, matches[1], (0, 2))
        self.assertEqual(matches[2]["bracket"], "Reset final")
        self.play(engine, matches[2])
        self.assertEqual(engine.event["status"], "Completed")

    def test_lock_and_permissions(self):
        engine = self.setup_event()
        f = Fixture(engine.event["matches"][0])
        f.assign_referee(self.ref)
        with self.assertRaises(ValueError):
            f.start_match(self.other)
        f.start_match(self.ref)
        for who, scores in [(self.other,(1,0)), (self.ref,(-1,2))]:
            with self.assertRaises(ValueError):
                f.add_team_score(who,*scores)
        f.add_team_score(self.ref,1,1)
        with self.assertRaises(ValueError):
            engine.finish(1,self.ref)
        f.add_team_score(self.ref,1,0)
        engine.finish(1,self.ref)
        with self.assertRaises(ValueError):
            f.add_team_score(self.ref,0,1)
        self.assertEqual(standings(engine.event)["0"]["points"],3)

    def test_shared_slots(self):
        e = self.setup_event().event
        other = self.setup_event(others=[e]).event
        self.assertNotEqual(e["matches"][0]["slot"], other["matches"][0]["slot"])

    def test_console_workflow(self):
        with TemporaryDirectory() as d, redirect_stdout(StringIO()):
            db = DataManager(Path(d))
            for uid, role in [("a","admin"),("r","referee"),("p","player"),("q","player"),("o","organizer")]:
                db.register(uid,role,uid,uid+"@test",uid,"test only")
            self.assertTrue(db.user("r").login("test only"))
            self.assertFalse(db.user("r").login("bad"))

            def run(uid, action, *answers):
                with patch("builtins.input", side_effect=answers):
                    dashboard(db, db.user(uid), action)
                db.save()

            with self.assertRaises(ValueError):
                run("p","approve")
            run("o","create","Cup","Solo","1","2027-01-01 10:00","100","8","single")
            run("a","approve","1")
            for uid in ("p","q"):
                run(uid,"team",uid,uid)
                run(uid,"enroll","1","1" if uid=="p" else "2")
                run("a","review","1","1","approve")
            run("a","team","third","q")
            with self.assertRaises(ValueError):
                run("a","enroll","1","3")
            run("o","schedule","1")
            run("o","assign","1","1","1")
            run("r","start","1","1")
            db = DataManager(Path(d))
            run("r","score","1","1","2","5")
            run("r","finish","1","1")
            saved = DataManager(Path(d)).data
            self.assertFalse(saved["events"])
            self.assertEqual(saved["history"]["Cup"]["champion"],"q")
            self.assertEqual(standings(saved["history"]["Cup"], True)["q"]["win_rate"],100.0)

    def test_import(self):
        import json
        with TemporaryDirectory() as d:
            folder = Path(d)
            player = dict(user_ingame_name="Ace", name="Ace", email="a@example.org", game_id="12")
            team = dict(team_name="Blue", captain="Ace", players=["Ace"])
            for file, row in [("players", player), ("teams", team), ("tournament", team)]:
                (folder / (file + ".json")).write_text(json.dumps([row]))
            store = DataManager(folder)
            self.assertFalse(store.user("ace").login(""))
            self.assertEqual(store.data["events"]["PUBG Championship"]["teams"]["Blue"], ["ace"])
            store.save()
            self.assertEqual(json.loads((folder / "teams.json").read_text()), [team])

    def test_scheduler_update_conflict(self):
        from src.Hunzala.match_scheduler import MatchScheduler
        with TemporaryDirectory() as d, redirect_stdout(StringIO()):
            scheduler = MatchScheduler(Path(d) / "slots.json")
            for team, time in [("B", "10:00"), ("C", "10:00"), ("D", "11:00")]:
                scheduler.schedule_match("Cup", "A", team, "2027-01-01", time)
            scheduler.update_schedule("M002", "2027-01-01", "10:00")
            self.assertEqual([m["match_time"] for m in scheduler.get_tournament_schedules("Cup")],
                             ["10:00", "11:00"])

    def test_roster_and_capacity(self):
        from src.team import Team
        from src.player import Player
        player = Player("p", "P", "p@test", "", "solo", "1")
        team = Team("one", "A", player, 1)
        team.get_players().clear()
        self.assertEqual(team.get_players(), [player])
        event = create_event("Cup", "Solo", 2, "2027-01-01 10:00", 0, 2, "single")
        event["status"] = "Open"
        engine = FORMATS["single"](event, [event])
        with self.assertRaises(ValueError):
            engine.enroll_team(team)
        event["size"] = 1
        engine.enroll_team(team)
        with self.assertRaises(ValueError):
            engine.enroll_team(team)
        event["teams"]["B"] = ["q"]
        with self.assertRaises(ValueError):
            engine.enroll_team(Team("three", "C", Player("x","X","x@test","","solo","3"), 1))
