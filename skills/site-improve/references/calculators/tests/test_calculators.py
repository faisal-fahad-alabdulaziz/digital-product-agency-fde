"""Run: python3 -m unittest discover -s tests   (from the scripts folder)
Each expected value below was worked out by hand from the synthetic files in tests/data."""
import json, os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); SCRIPTS = os.path.dirname(HERE); D = os.path.join(HERE, "data")
sys.path.insert(0, SCRIPTS)
from ops_lib import percentile

def run(script, *args):
    p = subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], capture_output=True, text=True, cwd=SCRIPTS)
    if p.returncode: raise AssertionError(p.stderr)
    return json.loads(p.stdout)

class Percentile(unittest.TestCase):
    def test_methods(self):
        v = [20, 22, 48, 55, 60]
        self.assertAlmostEqual(percentile(v, 60, "linear"), 50.8)      # Excel PERCENTILE.INC
        self.assertAlmostEqual(percentile(v, 60, "exclusive"), 52.2)   # Excel PERCENTILE.EXC: pos 3.6 -> 48 + 0.6*7
        self.assertEqual(percentile(v, 60, "nearest_rank"), 48)
        self.assertEqual(percentile(v, 60, "higher"), 55)
        self.assertIsNone(percentile([], 50))

class LateRootCause(unittest.TestCase):
    def test_example_rules(self):
        # Y rows: A1 A2 A4 A5 A6 A7 A9 A10 A11 A12 = 10
        # night 22:00-08:00: A1 23:10, A4 02:40, A10 07:30, A11 22:00 (start inclusive) = 4
        # A12 08:00 is day (end exclusive) but hour_volume blank -> review
        # remaining day values: A2 48, A5 22, A6 55, A7 20, A9 60 -> P60 linear 50.8 -> above: A6, A9 = 2; at/below: A2 A5 A7 = 3
        s = run("late_root_cause.py", os.path.join(D, "late_orders.csv"), "--config", "configs/late_rules.example.json")
        c = s["counts"]
        self.assertEqual(s["rows_after_filter"], 10)
        self.assertEqual(c["HRX / Vendor Inbound Operational Pressure"], 4)
        self.assertEqual(c["High Order Volume During Peak Time"], 2)
        self.assertEqual(c["All Pickers Engaged with Active Orders"], 3)
        self.assertEqual(c["Needs review"], 1)
        self.assertAlmostEqual(s["thresholds"]["daytime_volume"]["threshold"], 50.8)
        self.assertTrue(s["check"].endswith("True"))

    def test_end_inclusive(self):
        import json as j, tempfile
        cfg = j.load(open(os.path.join(SCRIPTS, "configs/late_rules.example.json")))
        cfg["rules"][0]["end_inclusive"] = True
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f: j.dump(cfg, f)
        s = run("late_root_cause.py", os.path.join(D, "late_orders.csv"), "--config", f.name)
        self.assertEqual(s["counts"]["HRX / Vendor Inbound Operational Pressure"], 5)   # A12 08:00 now night
        self.assertEqual(s["counts"]["Needs review"], 0)

class SLA(unittest.TestCase):
    def test_on_time(self):
        # eligible 6 (order 5 missing actual -> review). on time: 1,2,6 = 3; late: 3 (20m), 4 (5m), 7 (60m)
        s = run("sla.py", os.path.join(D, "sla.csv"), "--promised", "promised_at", "--actual", "delivered_at", "--group", "shift")
        t = s["total"]
        self.assertEqual((t["eligible"], t["on_time"], t["late"], t["review"]), (6, 3, 3, 1))
        self.assertEqual(t["on_time_pct"], 50.0)
        self.assertEqual(t["late_minutes_p50"], 20.0)
        self.assertEqual(s["by_group"]["Evening"]["review"], 1)
    def test_grace(self):
        s = run("sla.py", os.path.join(D, "sla.csv"), "--promised", "promised_at", "--actual", "delivered_at", "--grace-min", "5")
        self.assertEqual(s["total"]["on_time"], 4)   # order 4 now on time

class Productivity(unittest.TestCase):
    def test_sum_over_sum(self):
        # valid: p1 800/5, p2 100/0.5, p3 700/4 -> 1600 / 9.5 = 168.42 (mean of rates would be 158.3: wrong)
        s = run("productivity.py", os.path.join(D, "productivity.csv"), "--units", "units", "--hours", "hours", "--group", "shift", "--target", "160")
        self.assertEqual(s["total"]["UPH"], 168.42)
        self.assertEqual(s["total"]["review"], 2)
        self.assertEqual(s["by_group"]["Morning"]["UPH"], 163.64)  # 900/5.5

class Attendance(unittest.TestCase):
    def test_hours_ot_overnight(self):
        # config: 8 regular h, 60 min break, 10 min grace
        # E1 d1 08:00-17:00 = 9h -1 = 8.0, ot 0; d2 08:20-18:30 = 10h10 -1 = 9.1667 -> ot 1.1667, late 20>10
        # E1 d2 duplicate -> review; E2 d1 22:00-07:30 overnight = 9.5 -1 = 8.5 -> ot 0.5; E2 d2 missing in -> review
        s = run("attendance.py", os.path.join(D, "attendance.csv"), "--employee", "emp", "--date", "date", "--in", "in",
                "--out-col", "out", "--scheduled-start", "sched", "--config", "configs/attendance.example.json")
        e1, e2 = s["by_employee"]["E1"], s["by_employee"]["E2"]
        self.assertEqual(e1["days_worked"], 2); self.assertEqual(e1["overtime_hours"], 1.17); self.assertEqual(e1["late_days"], 1)
        self.assertEqual(e1["duplicates"], 1)
        self.assertEqual(e2["hours"], 8.5); self.assertEqual(e2["overtime_hours"], 0.5); self.assertEqual(e2["missing_punch"], 1)
    def test_after_scheduled_end(self):
        # E1 d2: sched 08:00 + 8h + 1h break = 17:00 end; out 18:30 -> 1.5 OT. E2: 22:00 -> 07:00 end; out 07:30 -> 0.5
        import json as j, tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            j.dump({"shift_hours": 8, "break_minutes": 60, "late_grace_minutes": 10, "ot_method": "after_scheduled_end"}, f)
        s = run("attendance.py", os.path.join(D, "attendance.csv"), "--employee", "emp", "--date", "date", "--in", "in",
                "--out-col", "out", "--scheduled-start", "sched", "--config", f.name)
        self.assertEqual(s["by_employee"]["E1"]["overtime_hours"], 1.5); self.assertEqual(s["by_employee"]["E2"]["overtime_hours"], 0.5)

class Inventory(unittest.TestCase):
    def test_bridges(self):
        # S1 -2 C->V Temp Zone; S2 0; S3 -3 C->C suggested expiry; S4 -3 PBLM problem bin; S5 -2 existing kept
        # S6 -3 V->V unbridged; S7 +1 F->F (F not in same_zone list) unbridged; S8 review
        s = run("inventory_reconcile.py", os.path.join(D, "inventory.csv"), "--sku", "sku", "--expected", "expected",
                "--counted", "counted", "--existing-bridge", "bridge", "--config", "configs/bridges.example.json")
        b = s["by_bridge"]
        self.assertEqual(s["review"], 1); self.assertEqual(s["loss_units"], 13.0); self.assertEqual(s["gain_units"], 1.0)
        self.assertEqual(b["Temp Zone Issue"]["net_units"], -2.0)
        self.assertEqual(b["Attached Expiry Date (likely date change)"]["kind"], "suggested (confirm)")
        self.assertEqual(b["Problem Bin"]["net_units"], -3.0)
        self.assertEqual(b["Shorts RT"]["kind"], "existing (kept)")
        self.assertEqual(b["Unbridged"]["rows"], 2); self.assertEqual(b["Unbridged"]["net_units"], -2.0)
        self.assertEqual((b["Unbridged"]["loss_units"], b["Unbridged"]["gain_units"]), (3.0, 1.0))

class Validate(unittest.TestCase):
    def test_validate(self):
        s = run("validate.py", os.path.join(D, "attendance.csv"), "--required", "emp,date,in,out")
        self.assertEqual((s["accepted"], s["review"]), (4, 1))
    def test_blank_numeric_to_review(self):
        s = run("validate.py", os.path.join(D, "late_orders.csv"), "--required", "order_id", "--numeric", "hour_volume")
        self.assertEqual((s["accepted"], s["review"]), (11, 1))   # A12 blank hour_volume
    def test_plain_dates_and_composite_key(self):
        s = run("validate.py", os.path.join(D, "attendance.csv"), "--required", "emp,date,in,out", "--date", "date", "--unique", "emp+date")
        self.assertEqual((s["accepted"], s["review"], s["rejected"]), (3, 1, 1))   # E1 2 Dec duplicate rejected
        self.assertEqual(s["distinct_days"], 2)

class Pareto(unittest.TestCase):
    def test_pareto(self):
        s = run("pareto.py", os.path.join(D, "errors.csv"), "--col", "error_type")
        self.assertEqual(s["table"][0], {"category": "Wrong bin scanned", "value": 3.0, "pct": 50.0, "cumulative_pct": 50.0})
        self.assertIn("(blank)", [t["category"] for t in s["table"]])
        w = run("pareto.py", os.path.join(D, "errors.csv"), "--col", "error_type", "--weight", "minutes_lost")
        self.assertEqual(w["table"][0]["category"], "Missed expiry check")   # 30 of 60 minutes

if __name__ == "__main__":
    unittest.main()


class KPIEngine(unittest.TestCase):
    LIB = os.path.join(SCRIPTS, "configs/kpi_library.json")
    def lib(self, f, section, *extra):
        s = run("kpi_engine.py", os.path.join(D, f), "--library", self.LIB, "--section", section, *extra)
        return {k["kpi"]: k for k in s["kpis"]}, s
    def test_inbound(self):
        # accuracy: P1, P3, P4 match / 4 = 75%. damage 3/41 = 7.32%. damage value 2*3 + 1*4 = 10.
        # dock-to-stock h: 2, 6, (P3 blank), 3 -> median 3, within 4h: 2 of 3 = 66.67%
        k, _ = self.lib("inbound.csv", "inbound")
        self.assertEqual(k["Receiving accuracy %"]["value"], 75.0)
        self.assertEqual(k["Inbound damage %"]["value"], 7.32)
        self.assertEqual(k["Inbound damage value"]["value"], 10.0)
        self.assertEqual(k["Dock-to-stock median (h)"]["value"], 3.0)
        self.assertEqual(k["Putaway within target %"]["value"], 66.67)
        self.assertEqual(k["ASN variance units"]["value"], 2.0)
    def test_inventory_value_and_group(self):
        # counted rows S1 S2 S3 S5 (S4 blank -> excluded). accuracy 1/4 = 25%. loss units 2 + 3 = 5; expected sum 39
        # shrinkage % = 5/39 = 12.82; loss value 2*4 + 3*2.5 = 15.5; net value -8 + 0 + 3 - 7.5 = -12.5
        k, _ = self.lib("inventory_value.csv", "inventory")
        self.assertEqual(k["Inventory record accuracy %"]["value"], 25.0)
        self.assertEqual(k["Shrinkage units"]["value"], 5.0)
        self.assertEqual(k["Shrinkage %"]["value"], 12.82)
        self.assertEqual(k["Shrinkage value"]["value"], 15.5)
        self.assertEqual(k["Net variance value"]["value"], -12.5)
        self.assertEqual(k["Shrinkage %"]["excluded_rows"], 1)
        g, _ = self.lib("inventory_value.csv", "inventory", "--group", "zone", "--kpis", "Shrinkage value")
        self.assertEqual(g["Shrinkage value"]["by_group"]["Chiller"]["value"], 15.5)
        self.assertIsNone(g["Shrinkage value"]["by_group"]["Freezer"]["value"])   # only row has blank count: not computable, not 0
    def test_orders(self):
        # late min: O1 -5, O2 +10, O3 0, O4 blank. on time 2/3 = 66.67. unit fill 14/17 = 82.35. order fill O1 O3 = 2/4 = 50
        # OTIF: O1, O3 = 2 of 3 with all values = 66.67. pick accuracy (5+3+5)/14 = 92.86. cancel 1/4 = 25
        # cost per order with total_cost_sar=100 -> 25
        k, _ = self.lib("orders.csv", "orders_outbound", "--param", "total_cost_sar=100")
        self.assertEqual(k["On-time dispatch %"]["value"], 66.67)
        self.assertEqual(k["Unit fill rate %"]["value"], 82.35)
        self.assertEqual(k["Order fill rate %"]["value"], 50.0)
        self.assertEqual(k["OTIF %"]["value"], 66.67)
        self.assertEqual(k["Pick accuracy %"]["value"], 92.86)
        self.assertEqual(k["Cancellation rate %"]["value"], 25.0)
        self.assertEqual(k["Cost per order"]["value"], 25.0)
    def test_labour_and_not_computable(self):
        # UPH 3220/21 = 153.33; utilisation 21/27 = 77.78; absenteeism 1/4 = 25; OT% 3/27 = 11.11
        # OT cost with rate 20, x1.5: 3*20*1.5 = 90
        k, s = self.lib("labour.csv", "labour", "--param", "hourly_rate_sar=20")
        self.assertEqual(k["UPH (units per productive hour)"]["value"], 153.33)
        self.assertEqual(k["Utilisation %"]["value"], 77.78)
        self.assertEqual(k["Absenteeism %"]["value"], 25.0)
        self.assertEqual(k["Overtime % of worked hours"]["value"], 11.11)
        self.assertEqual(k["Overtime pay (full)"]["value"], 90.0)
        self.assertEqual(k["Overtime premium cost"]["value"], 30.0)   # 3 x 20 x 0.5
        self.assertEqual(k["Idle cost"]["value"], 120.0)             # (27 - 21) x 20
        _, s2 = self.lib("labour.csv", "inventory")
        self.assertEqual(len(s2["kpis"]), 0); self.assertTrue(s2["not_computable"])
    def test_expression_safety(self):
        import json as j, tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            j.dump({"derived": [{"name": "x", "type": "expr", "expr": "__import__('os').system('echo hi')"}], "kpis": []}, f)
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "kpi_engine.py"), os.path.join(D, "labour.csv"), "--config", f.name],
                           capture_output=True, text=True, cwd=SCRIPTS)
        self.assertNotEqual(p.returncode, 0); self.assertNotIn("hi", p.stdout)


class LabourPlan(unittest.TestCase):
    def test_plan(self):
        # rate 160, allowance 20% -> 128/h. 08: 300/128 = 2.34 -> 3 req, rostered 2 -> -1. 09: 500/128 = 3.9 -> 4, rostered 3 -> -1
        # 10: 0 -> 0 req, +1. 11: blank -> review
        s = run("labor_plan.py", os.path.join(D, "forecast.csv"), "--period", "hour", "--forecast", "forecast_units",
                "--rostered", "rostered_heads", "--rate", "160", "--allowance-pct", "20")
        self.assertEqual(s["effective_rate"], 128.0)
        self.assertEqual([t["required_heads"] for t in s["table"]], [3, 4, 0])
        self.assertEqual((s["periods_short"], s["head_hours_short"], s["review"]), (2, 2, 1))


class BridgeChangeControl(unittest.TestCase):
    def test_review_and_approved_changes(self):
        # S5 existing "Shorts RT"; rule says nothing for V->V, so no challenge there.
        # S3 has no existing bridge. Add a challenge case: existing bridge on S1 would differ from rule -> use review flag on inventory.csv
        # Approved change: S5 -> Temp Zone Issue (reason + approver) applied; S6 change has no reason -> not applied.
        s = run("inventory_reconcile.py", os.path.join(D, "inventory.csv"), "--sku", "sku", "--expected", "expected", "--counted", "counted",
                "--existing-bridge", "bridge", "--config", "configs/bridges.example.json", "--review-existing", "--changes", os.path.join(D, "bridge_changes.csv"))
        self.assertEqual(s["change_log"], [{"sku": "S5", "old": "Shorts RT", "new": "Temp Zone Issue", "reason": "CCTV shows chiller item left in ambient", "approved_by": "Ops Manager"}])
        self.assertEqual(len(s["changes_not_applied"]), 1)
        self.assertEqual(s["by_bridge"]["Temp Zone Issue"]["rows"], 2)
        self.assertEqual(s["challenges_to_existing"], [])
        self.assertEqual([x["sku"] for x in s["existing_not_checkable_by_rules"]], ["S5"])
        self.assertIn("changed (approved)", s["by_bridge"]["Temp Zone Issue"]["kind"])
