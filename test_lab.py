import unittest
from scenarios import build
from reconcile import reconcile
from model import partition_loop, invoker_step


def run(s, op, documented=True):
    t = build(s); before = {k: v.status for k, v in t.inv.items()}
    t.kill("p", documented) if op == "kill" else t.cancel("p")
    return reconcile(t, "p", op, before)


class Restate5804(unittest.TestCase):
    def test_reported_kill_violates_docs_for_one_way(self):
        v = run("A_one_way_running", "kill", documented=False)
        self.assertEqual([(x["id"], x["observed"]) for x in v], [("c", "killed")])

    def test_reported_kill_drops_delayed_send(self):
        self.assertEqual(len(run("C_delayed_not_due", "kill", documented=False)), 1)

    def test_negative_documented_kill_passes(self):
        for s in ("A_one_way_running", "C_delayed_not_due", "D_request_response", "E_mixed_tree"):
            self.assertEqual(run(s, "kill", True), [], s)

    def test_negative_cancel_passes(self):
        self.assertEqual(run("E_mixed_tree", "cancel"), [])

    def test_negative_request_response_child_killed_is_not_a_violation(self):
        self.assertEqual(run("D_request_response", "kill", documented=False), [])


class Restate6061(unittest.TestCase):
    def test_reported_mode_crash_loops_and_blocks_later_invocations(self):
        r = partition_loop([[0xFC07], [0x0000]], "reported")
        self.assertEqual(r["stuck_on"], 0); self.assertEqual(r["completed"], [])

    def test_guarded_mode_treats_custom_range_as_opaque(self):
        self.assertEqual(invoker_step(0xFC07, "guarded"), "opaque_journal_entry")
        self.assertEqual(partition_loop([[0xFC07], [0x0000]], "guarded")["completed"], [0, 1])

    def test_negative_known_frames_unaffected(self):
        self.assertEqual(invoker_step(0x0400, "reported"), "ok")


if __name__ == "__main__":
    unittest.main()
