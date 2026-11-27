"""Executable model of the kill/cancel contract quoted in restatedev/restate#5804 and the
unknown-frame behaviour in #6061. Not Restate code.

Documented (docs.restate.dev 'Managing invocations', as quoted in #5804):
  "Killing immediately stops all calls in the invocation tree ... one-way calls and delayed
   calls are not killed because they're detached from the originating call tree."
"""
from dataclasses import dataclass, field


@dataclass
class Inv:
    id: str
    parent: str | None = None
    edge: str = "root"          # root | call | send | delayed_send
    status: str = "running"     # running | scheduled | killed | cancelled | completed


class Tree:
    def __init__(self):
        self.inv: dict[str, Inv] = {}

    def add(self, i: Inv):
        self.inv[i.id] = i; return i

    def children(self, pid):
        return [c for c in self.inv.values() if c.parent == pid]

    def kill(self, iid, documented=True):
        """documented=True follows the docs; documented=False reproduces the behaviour reported in #5804
        (kill also follows one-way and delayed sends)."""
        node = self.inv[iid]
        if node.status in ("running", "scheduled"):
            node.status = "killed"
        for c in self.children(iid):
            if c.edge == "call" or not documented:
                self.kill(c.id, documented)

    def cancel(self, iid):
        node = self.inv[iid]
        if node.status in ("running", "scheduled"):
            node.status = "cancelled"
        for c in self.children(iid):
            if c.edge == "call":
                self.cancel(c.id)


# ---- #6061: unknown frame type ----
KNOWN = {0x0000, 0x0001, 0x0400, 0x0401, 0x0402}


def invoker_step(frame_type: int, mode: str):
    """mode 'reported' panics on an unknown type with top bits set; 'guarded' persists frames in the SDK-reserved
    custom range (0xFC00-0xFFFF) as opaque journal entries and fails only the one invocation for other unknowns."""
    if frame_type in KNOWN:
        return "ok"
    if mode == "reported" and frame_type & 0xFC00:
        raise RuntimeError("panicked: not implemented")
    if 0xFC00 <= frame_type <= 0xFFFF:
        return "opaque_journal_entry"
    return "invocation_failed_terminal"


def partition_loop(frames_per_invocation: list[list[int]], mode: str, max_restarts=5):
    """Replays all invocations; a panic restarts the partition and retries the same frame (as reported)."""
    restarts, completed, leaderless_s, backoff = 0, [], 0.0, 2.0
    for idx, frames in enumerate(frames_per_invocation):
        while True:
            try:
                for f in frames:
                    invoker_step(f, mode)
                completed.append(idx); break
            except RuntimeError:
                restarts += 1; leaderless_s += backoff; backoff *= 2.2
                if restarts >= max_restarts:
                    return {"completed": completed, "restarts": restarts, "leaderless_s": round(leaderless_s, 1), "stuck_on": idx}
    return {"completed": completed, "restarts": restarts, "leaderless_s": round(leaderless_s, 1), "stuck_on": None}
