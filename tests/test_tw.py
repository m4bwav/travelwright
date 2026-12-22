import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "travelwright")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import tw  # noqa: E402

FIX = os.path.join(SKILL, "evals", "fixtures")
EMAILS = os.path.join(FIX, "emails.json")
PEOPLE = os.path.join(FIX, "people")


class Extract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trip = tw.extract([EMAILS])
        cls.items = cls.trip["items"]

    def test_kinds_and_skip(self):
        self.assertEqual([i["kind"] for i in self.items], ["flight", "flight", "stay", "ride"])
        self.assertEqual(len(self.trip["skipped"]), 1)  # the deals newsletter

    def test_flight_legs_take_preceding_date(self):
        f1, f2 = self.items[0], self.items[1]
        self.assertEqual((f1["flight"], f1["date"], f1["from"], f1["to"]), ("UA 1234", "2026-04-10", "AUS", "DEN"))
        self.assertEqual((f2["flight"], f2["date"], f2["from"], f2["to"]), ("UA 987", "2026-04-12", "DEN", "AUS"))
        self.assertEqual(f1["confirmation"], "QWERTY")

    def test_stay_from_forwarded_email(self):
        s = self.items[2]
        self.assertEqual(s["name"], "Pinecrest Suites Denver Airport")
        self.assertEqual((s["check_in"], s["check_out"]), ("2026-04-10", "2026-04-12"))
        self.assertEqual(s["confirmation"], "55512345")
        self.assertIn("Denver CO 80249", s["address"])

    def test_ride_mentioning_suites_is_not_a_stay(self):
        r = self.items[3]
        self.assertEqual(r["kind"], "ride")
        self.assertTrue(r["paid"])

    def test_everything_unverified(self):
        self.assertTrue(all(i["verified"] is False for i in self.items))

    def test_trip_window(self):
        self.assertEqual(self.trip["trip"], {"start": "2026-04-10", "end": "2026-04-12"})


class ExtractStacked(unittest.TestCase):
    """Real-mail layouts (synthetic values): stacked airline legs, IHG-style stay with a car ad."""
    @classmethod
    def setUpClass(cls):
        cls.trip = tw.extract([os.path.join(FIX, "emails-stacked.json")])
        cls.items = cls.trip["items"]

    def test_kinds(self):
        self.assertEqual([i["kind"] for i in self.items], ["flight"] * 3 + ["stay"])

    def test_stacked_legs(self):
        got = [(i["flight"], i["date"], i["from"], i["to"], i["depart"], i["arrive"]) for i in self.items[:3]]
        self.assertEqual(got, [
            ("AA 2201", "2026-10-15", "SAT", "DFW", "6:10 AM", "7:15 AM"),
            ("AA 2302", "2026-10-15", "DFW", "BOS", "8:40 AM", "1:05 PM"),
            ("AA 2403", "2026-10-19", "BOS", "SAT", "5:20 PM", "9:35 PM")])
        self.assertEqual(self.items[0]["confirmation"], "QZPLMK")

    def test_stay_not_car(self):
        s = self.items[3]
        self.assertEqual(s["name"], "Example Inn & Suites Riverside - Millbrook North")
        self.assertEqual((s["check_in"], s["check_out"]), ("2026-10-15", "2026-10-19"))
        self.assertEqual((s["check_in_time"], s["check_out_time"]), ("3:00 pm", "11:00 am"))
        self.assertEqual(s["address"], "123 Sample Mill Road Riverside MA 01999 United States")
        self.assertEqual(s["phone"], "15555550123")
        self.assertEqual(s["confirmation"], "10203040")


class Dates(unittest.TestCase):
    def test_parse_forms(self):
        self.assertEqual(tw.parse_date("Saturday, November 21", 2026), "2026-11-21")
        self.assertEqual(tw.parse_date("11/27/26"), "2026-11-27")
        self.assertEqual(tw.parse_date("21 Nov 2026"), "2026-11-21")
        self.assertIsNone(tw.parse_date("Nov 31", 2026))

    def test_thanksgiving(self):
        h = tw.us_holidays(2026)
        self.assertEqual(h[tw.dt.date(2026, 11, 26)], "Thanksgiving")
        self.assertEqual(h[tw.dt.date(2026, 11, 27)], "Black Friday")

    def test_events_birthday_and_unknown(self):
        ev = tw.events({"trip": {"start": "2026-04-10", "end": "2026-04-12"}}, PEOPLE)
        self.assertEqual(ev, [{"date": "2026-04-11", "event": "Alex Sample's birthday (turns 8)", "kind": "birthday"}])

    def test_events_holiday(self):
        ev = tw.events({"trip": {"start": "2026-11-21", "end": "2026-11-27"}}, None)
        self.assertEqual([e["event"] for e in ev], ["Thanksgiving", "Black Friday"])

    def test_easter_known_dates(self):
        """The earliest and the latest possible date included."""
        for y, m, d in ((1818, 3, 22), (1943, 4, 25), (2000, 4, 23), (2024, 3, 31), (2025, 4, 20), (2026, 4, 5), (2027, 3, 28), (2038, 4, 25)):
            self.assertEqual(tw.easter(y), tw.dt.date(y, m, d))

    def test_every_holiday_is_there(self):
        h = {n: d.isoformat() for d, n in tw.us_holidays(2027).items()}
        self.assertEqual((h["Columbus Day / Indigenous Peoples' Day"], h["Veterans Day"], h["Easter Sunday"]), ("2027-10-11", "2027-11-11", "2027-03-28"))
        self.assertEqual(len(h), 16)

    def test_birthday_on_29_february(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "lee-sample.md"), "w", encoding="utf-8") as f:
                f.write("# Lee Sample\n\n- Birthdate: 2020-02-29\n")

            def got(a, b):
                return [(e["date"], e["event"]) for e in tw.events({"trip": {"start": a, "end": b}}, d) if e["kind"] == "birthday"]
            self.assertEqual(got("2027-02-26", "2027-03-02"), [("2027-02-28", "Lee Sample's birthday (turns 7)")])
            self.assertEqual(got("2028-02-26", "2028-03-02"), [("2028-02-29", "Lee Sample's birthday (turns 8)")])

    def test_events_without_people(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "trip.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump({"trip": {"start": "2026-12-24", "end": "2026-12-26"}, "items": []}, f)
            r = subprocess.run([sys.executable, tw.__file__, "events", p], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual([e["event"] for e in json.loads(r.stdout)], ["Christmas Eve", "Christmas Day"], r.stderr)


class Render(unittest.TestCase):
    def test_checklist(self):
        md = tw.render(tw.extract([EMAILS]), PEOPLE, today="2026-04-08")
        self.assertIn("## Today (Wed Apr 8)", md)
        self.assertIn("Alex Sample's birthday (turns 8)", md)
        self.assertIn("(unverified)", md)
        self.assertNotIn("Late arrival", md)  # 9:45 PM is the return leg, not the check-in day

    def test_abroad_controlled_medicine_line(self):
        trip = tw.extract([EMAILS])
        trip["items"][0]["to"] = "NRT"  # any non-US code makes it abroad
        md = tw.render(trip, PEOPLE, today="2026-04-08")
        self.assertIn("Japan: do not carry amphetamine", md)
        self.assertIn("UAE:", md)
        self.assertIn("one month's supply", md)
        self.assertIn("6 months left", md)

    def test_domestic_skips_abroad_lines(self):
        md = tw.render(tw.extract([EMAILS]), PEOPLE, today="2026-04-08")  # AUS-DEN
        self.assertNotIn("Japan:", md)
        self.assertNotIn("6 months left", md)
        trip = tw.extract([EMAILS])
        trip["abroad"] = True  # explicit flag wins
        self.assertIn("Japan:", tw.render(trip, PEOPLE, today="2026-04-08"))

    def test_id_lines(self):
        md = tw.render(tw.extract([EMAILS]), PEOPLE, today="2026-04-08")
        self.assertIn("ConfirmID costs $45", md)
        self.assertIn("Children under 18 with an adult need no ID", md)

    def test_late_arrival_on_check_in_day(self):
        trip = {"trip": {"start": "2026-11-21", "end": "2026-11-27"}, "items": [
            {"kind": "flight", "airline": "X", "flight": "AA 1", "date": "2026-11-21", "arrive": "11:44 PM", "verified": False},
            {"kind": "stay", "name": "H", "check_in": "2026-11-21", "verified": False}]}
        self.assertIn("Late arrival", tw.render(trip, today="2026-11-20"))

    def test_cli_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            t = os.path.join(d, "trip.json")
            out = os.path.join(d, "new-trip-dir", "checklist.md")  # render makes the folder
            py = [sys.executable, os.path.join(SKILL, "scripts", "tw.py")]
            r = subprocess.run(py + ["extract", EMAILS, "--people", PEOPLE, "-o", t], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["items"], 4)
            r = subprocess.run(py + ["render", t, "-o", out, "--today", "2026-04-08"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(out, encoding="utf-8") as f:
                self.assertIn("# Trip checklist", f.read())

    def test_drive_trip(self):
        trip = {"trip": {"start": "2027-03-19", "end": "2027-03-20"}, "items": [
            {"kind": "drive", "date": "2027-03-19", "from": "Denver", "to": "Kansas City", "minutes": 520,
             "miles": 605, "depart": "8:00 AM", "source": "plan", "verified": True},
            {"kind": "stay", "name": "Pinecrest Suites", "check_in": "2027-03-19", "check_out": "2027-03-20", "verified": False},
            {"kind": "drive", "date": "2027-03-20", "from": "Kansas City", "to": "Nashville", "minutes": 480,
             "miles": None, "depart": None, "source": "plan", "verified": False}]}
        self.assertFalse(tw.is_abroad(trip))  # no flights, but drive legs: domestic unless the file says so
        md = tw.render(trip, today="2027-03-18")
        self.assertIn("- Fri Mar 19: Drive Denver to Kansas City, 8 h 40 min (605 mi), leave 8:00 AM", md)
        self.assertIn("## In the car", md)
        self.assertIn("Driving east loses an hour", md)
        self.assertIn("confirm the pool is open that night", md)
        self.assertNotIn("ConfirmID", md)
        self.assertNotIn("6 months left", md)
        self.assertIn("drive Kansas City to Nashville: not found in email: miles, depart", md)
        trip["abroad"] = True  # a border crossing by car, set by hand
        self.assertIn("6 months left", tw.render(trip, today="2027-03-18"))


class Stops(unittest.TestCase):
    PLAN = os.path.join(FIX, "stops.json")

    @classmethod
    def setUpClass(cls):
        with open(cls.PLAN, encoding="utf-8") as f:
            cls.plan = json.load(f)
        cls.res = tw.stops(cls.plan)
        cls.by = {r["name"]: r for r in cls.res["stops"]}

    def test_times_cross_the_zone_line(self):
        r = self.by["Pinecrest Suites"]  # 8:00 at UTC-6, 520 min + 4 breaks, read at UTC-5
        self.assertEqual(r["arrive_stop"], "Fri Mar 19, 6:40 PM")
        self.assertEqual(r["leave_by"], "Sat Mar 20, 8:30 AM")  # 5:30 PM less 480 min and 4 breaks
        self.assertEqual((r["total_minutes"], r["extra_minutes_vs_direct"]), (1000, 20))
        self.assertEqual((r["cost"], r["cost_basis"], r["flags"]), (247, "with taxes and fees", []))

    def test_outdoor_pool_in_the_cold_is_ruled_out(self):
        r = self.by["Lakeshore Resort"]  # heated, open, children allowed: still not a pool stop at 52 F
        self.assertFalse(r["fits"])
        self.assertIn("outdoor pool only and expected high 52 F", r["ruled_out"][0])
        self.assertEqual(self.res["stops"][-1]["name"], "Lakeshore Resort")  # ruled-out stops sort last
        warm = json.loads(json.dumps(self.plan))
        warm["expected_high_f"] = 88
        self.assertTrue({r["name"]: r for r in tw.stops(warm)["stops"]}["Lakeshore Resort"]["fits"])
        unknown = json.loads(json.dumps(self.plan))
        del unknown["expected_high_f"]  # no high given: March counts as cold
        self.assertFalse({r["name"]: r for r in tw.stops(unknown)["stops"]}["Lakeshore Resort"]["fits"])
        unknown["needs"]["outdoor_pool_ok"] = True  # the user said an outdoor pool is fine
        self.assertTrue({r["name"]: r for r in tw.stops(unknown)["stops"]}["Lakeshore Resort"]["fits"])

    def test_flags(self):
        f = "; ".join(self.by["Example Grand Hotel"]["flags"])
        for want in ("day 1 is 12 h 25 min", "arrives after the pool closes (21:00)", "children in the pool not confirmed",
                     "pool hours on the date not confirmed", "before taxes and mandatory fees", "bed type not guaranteed",
                     "room sleeps 4, party is 5", "not checked against the hotel's own page"):
            self.assertIn(want, f)
        self.assertIn("check-in needs an adult of 21 or over", self.by["Lakeshore Resort"]["flags"])

    def test_missing_leg_gives_a_maps_link(self):
        r = self.by["Sample Inn"]
        self.assertIsNone(r["leave_by"])
        self.assertEqual(self.res["to_check"], [{"what": "Sample Inn: leg2 drive time",
                                                 "open": "https://www.google.com/maps/dir/Salina%2C+KS/Nashville%2C+TN"}])

    def test_early_start_flag(self):
        plan = json.loads(json.dumps(self.plan))
        plan["destination"]["arrive_by"] = "2027-03-20T15:00"
        r = {r["name"]: r for r in tw.stops(plan)["stops"]}["Pinecrest Suites"]
        self.assertIn("day 2 has to start by 6:00 AM", r["flags"])

    def test_zone_needed(self):
        plan = json.loads(json.dumps(self.plan))
        del plan["origin"]["utc_offset"]
        with self.assertRaises(ValueError):
            tw.stops(plan)

    def test_cli_markdown(self):
        py = [sys.executable, os.path.join(SKILL, "scripts", "tw.py")]
        r = subprocess.run(py + ["stops", self.PLAN, "--md"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("| Pinecrest Suites, Kansas City, MO | 8 h 40 min | Fri Mar 19, 6:40 PM | Sat Mar 20, 8:30 AM | 8 h 00 min | +20 min |", r.stdout)
        self.assertIn("Ruled out:", r.stdout)
        self.assertIn("- Lakeshore Resort: outdoor pool only", r.stdout)


if __name__ == "__main__":
    unittest.main()
