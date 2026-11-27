# Kill/cancel conformance lab for Restate invocation trees

Independent engineering lab by Amy Villa. **Not affiliated with or endorsed by Restate.** It cites public issues and status updates by link; the reporters and maintainers did that work, and this repository does not claim to have discovered any of it. The goal is the fix side: reconciliation, safe repair and regression tests.

> **This is a model, not Restate's product.** The code here re-creates the failure path *as it is described in the public sources below*, plus a read-only reconciler and a guarded alternative. Nothing in this repository was run against Restate's code, service, API or infrastructure. Numbers below are measurements of this model, not of Restate.

## The problem (public sources, checked 27 Nov 2026)

| What the source describes | Source | Date (UTC) | Status on 27 Nov 2026 |
|---|---|---|---|
| #5804 Admin kill also kills invocations started with a one-way send, and drops a delayed send, contrary to the docs (public 3-command repro linked) | [link](https://github.com/restatedev/restate/issues/5804) | 2026-11-10 | OPEN |
| #6061 Invoker panics (unimplemented!) on a custom/unassigned frame type; the partition crash-loops and kill returns 503 'not leader' | [link](https://github.com/restatedev/restate/issues/6061) | 2026-11-26 | OPEN |
| TechCrunch: Restate serves Fortune 500 customers 'including in the financial space' | [link](https://techcrunch.com/2026/09/30/restate-lands-20m-as-the-need-for-durable-infrastructure-increases-with-ai-agents/) | 2026-09-30 | Published |

The documented semantics of kill and the real behavior have diverged. Kill reaches detached one-way and delayed sends (#5804). One unknown frame type can take a partition's leadership away, at which point kill itself stops working (#6061).

## What this lab models
An executable model of the contract quoted from docs.restate.dev in #5804. It has a kill mode that follows the docs and one that follows the reported behavior, a read-only reconciler that derives the expected post-kill/cancel state for every node in an invocation tree, and an invoker/partition-loop model for #6061.

Approach, in three parts (the same pattern as the [Inngest Run Integrity Auditor](https://github.com/Amyvdev1/inngest-run-integrity-audit)):
1. **Reproduce** the described failure deterministically (seeded, no network beyond 127.0.0.1).
2. **Reconcile** read-only: compare what was accepted or promised with what actually happened, and sort every item into named buckets.
3. **Repair safely** where it applies: a deduplicated plan pinned to a SHA-256 digest, approved by someone other than the proposer, with an expiry, and idempotent when applied again.

## Run it
Requirements: Python 3.10 or newer. Standard library only; nothing to install. No credentials, accounts or containers.

```bash
python3 -m unittest -v && python3 run_lab.py
```
Outputs land in `results/` (`test-output.txt`, `run-output.txt`, `measurements.json`). The committed copies are from the run on 27 Nov 2026.

## Measured results (this model, 27 Nov 2026)
- 13/13 tests pass (3 negative: documented kill passes all trees, cancel passes, request-response child killed is not a violation; plus 5 approval negative tests).
- Kill/cancel conformance over 4 trees: the reported kill behavior produces 1 violation for a running one-way child, 1 for a not-yet-due delayed send, 0 for request-response only, and 2 in a mixed tree. The documented kill and cancel produce 0 in every tree.
- Unknown frame 0xFC07 in a 41-invocation workload: reported behavior gives 5 restarts, ~84 s without a leader (2 s backoff x2.2), and 20 invocations completed before it stuck; the guarded path (opaque journal entry for the SDK-reserved range) completes 41 of 41 with 0 restarts.

## Tests, including negative tests
13 tests in total. Negative tests (things that must **not** be flagged, or must be refused):
- `test_approval.py`: test_self_approval_refused
- `test_approval.py`: test_tampered_plan_refused
- `test_approval.py`: test_expired_approval_refused
- `test_approval.py`: test_reapply_is_noop
- `test_lab.py`: test_negative_documented_kill_passes
- `test_lab.py`: test_negative_cancel_passes
- `test_lab.py`: test_negative_request_response_child_killed_is_not_a_violation
- `test_lab.py`: test_negative_known_frames_unaffected

## NOT TESTED
- Not run against restate-server; the public repro in #5804 (github.com/aient-ai/restate-kill-cascade-repro) is a third party's and was not executed here.
- Backoff numbers in the #6061 model are taken from the issue text (2 s, 4.5 s, 9.7 s ...), not measured.
- Not run against Restate's product, staging or production in any form.

## Related work
- [Inngest Run Integrity Auditor](https://github.com/Amyvdev1/inngest-run-integrity-audit): the same reconcile-and-safe-replay pattern, measured against a real self-hosted Inngest server ([case study](https://amy-villa-signal-gallery.vercel.app/projects/inngest-run-integrity-audit)).

## License
MIT. See `LICENSE`.
