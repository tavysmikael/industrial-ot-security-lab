"""Deterministic unit and rule tests; live HTTP checks are in lab.py."""
import sqlite3
import unittest

from lab import SCENARIOS, generate
from soc import advance_case, health, ingest, initialize, maintenance, normalize, search


class LabTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        initialize(self.db)

    def test_generation_and_normalization(self):
        raw = generate("ot-outside", "test")[0]
        self.assertEqual(raw, generate("ot-outside", "test")[0])
        raw["timestamp"] = "2026-01-15T08:00:00-03:00"
        result = normalize(raw)
        self.assertEqual(result["timestamp"], "2026-01-15T11:00:00+00:00")
        self.assertEqual(result["zone"], "Supervisão OT")
        self.assertEqual(result["original"], raw)
        with self.assertRaises(ValueError):
            normalize(dict(raw, synthetic=False))
        with self.assertRaises(ValueError):
            normalize(dict(raw, timestamp="2026-01-15T11:00:00"))

    def test_maintenance_bounds_and_enrichment(self):
        raw = generate("ot-outside", "test")[0]
        for minute, expected in (("11:59:59", True), ("12:00:00", False),
                                 ("12:59:59", False), ("13:00:00", True)):
            timestamp = f"2026-01-15T{minute}+00:00"
            self.assertEqual(maintenance("eng-01", timestamp) is None, expected)
            ingest(self.db, dict(raw, id=minute, timestamp=timestamp))
        rows = search(self.db, "alerts")
        self.assertEqual([row["events"] for row in rows], [["11:59:59"], ["13:00:00"]])
        self.assertEqual(rows[0]["criticality"], "high")
        self.assertEqual(rows[0]["maintenance"][0]["ticket"], "LAB-42")

    def test_duplicate_is_noop_and_conflict_rejected(self):
        raw = generate("ot-outside", "test")[0]
        self.assertTrue(ingest(self.db, raw))
        self.assertFalse(ingest(self.db, raw))
        with self.assertRaises(ValueError):
            ingest(self.db, dict(raw, result="failure"))
        self.assertEqual(len(search(self.db, "events")), 1)
        self.assertEqual(len(search(self.db, "alerts")), 1)

    def test_auth_out_of_order_and_window(self):
        events = generate("auth-chain", "test")
        for row in events[:3]:
            ingest(self.db, row)
        self.assertEqual(search(self.db, "alerts"), [])
        ingest(self.db, events[3])
        self.assertFalse(ingest(self.db, events[3]))
        finding, = search(self.db, "alerts")
        self.assertEqual(finding["events"], [row["id"] for row in [*events[1:4], events[0]]])
        self.assertEqual(finding["start"], "2026-01-15T11:00:00+00:00")
        self.assertEqual(finding["end"], "2026-01-15T11:05:00+00:00")

    def test_rule_matrix_without_timer(self):
        for name in SCENARIOS:
            if name.startswith("health-"):
                continue
            with self.subTest(name=name):
                for event in generate(name, "test"):
                    ingest(self.db, event)
                self.assertEqual([entry["rule"] for entry in search(self.db, "alerts", f"test/{name}")],
                                 SCENARIOS[name]["expected"])

    def test_health_boundary_out_of_order_and_recovery(self):
        old, new, _ = generate("health-control", "test")
        ingest(self.db, new, "2026-01-15T11:00:07+00:00")
        ingest(self.db, old, "2026-01-15T11:00:15+00:00")
        self.assertEqual(health(self.db, "2026-01-15T11:00:16.999+00:00")[0]["status"], "ativa")
        self.assertEqual(health(self.db, "2026-01-15T11:00:17+00:00")[0]["status"], "sem heartbeat")
        health(self.db, "2026-01-15T11:00:18+00:00")
        finding, = search(self.db, "alerts")
        self.assertEqual(finding["rule"], "SOURCE_GAP")
        self.assertEqual(finding["events"], [new["id"]])
        ingest(self.db, dict(new, id="recovered", timestamp="2026-01-15T11:00:19Z"),
               "2026-01-15T11:00:19+00:00")
        self.assertEqual(health(self.db, "2026-01-15T11:00:19+00:00")[0]["status"], "ativa")
        self.assertEqual(len(search(self.db, "alerts")), 1)

    def test_health_control_closes_monitoring_without_gap(self):
        events = generate("health-control", "test")
        for event in events:
            ingest(self.db, event, event["timestamp"])
        row = health(self.db, "2026-01-15T11:10:00Z")[0]
        self.assertEqual(row["status"], "exercício concluído")
        self.assertEqual(search(self.db, "alerts"), [])

    def test_case_transition_and_evidence(self):
        event = generate("ot-outside", "test")[0]
        ingest(self.db, event)
        initial = {"id": "case", "state": "aberto", "alert": f"OT_CONFIG:{event['id']}", "note": "OT"}
        case = advance_case(self.db, initial)
        self.assertEqual(advance_case(self.db, initial), case)
        self.assertEqual(case["timeline"][0]["id"], event["id"])
        with self.assertRaises(ValueError):
            advance_case(self.db, dict(initial, state="encerrado"))
        for state in ("em triagem", "investigado", "encerrado"):
            case = advance_case(self.db, dict(initial, state=state))
        self.assertTrue(case["dry_run"])
        self.assertEqual(len(case["history"]), 4)


if __name__ == "__main__":
    unittest.main()
