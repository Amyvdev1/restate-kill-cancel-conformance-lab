"""Read-only conformance reconciler: compares an observed invocation tree after kill/cancel with the documented contract."""


def expected_after(tree, root, op):
    exp = {}
    def walk(iid, reached):
        n = tree.inv[iid]
        exp[iid] = (("killed" if op == "kill" else "cancelled") if reached else "unaffected")
        for c in tree.children(iid):
            walk(c.id, reached and c.edge == "call")
    walk(root, True)
    return exp


def reconcile(tree, root, op, before):
    exp = expected_after(tree, root, op)
    viol = []
    for iid, e in exp.items():
        after = tree.inv[iid].status
        if e == "unaffected" and after != before[iid]:
            viol.append({"id": iid, "edge": tree.inv[iid].edge, "expected": "unaffected", "observed": after})
        if e != "unaffected" and before[iid] in ("running", "scheduled") and after != e:
            viol.append({"id": iid, "edge": tree.inv[iid].edge, "expected": e, "observed": after})
    return viol
