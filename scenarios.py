from model import Tree, Inv


def build(kind):
    t = Tree(); t.add(Inv("p"))
    if kind == "A_one_way_running":
        t.add(Inv("c", "p", "send"))
    elif kind == "C_delayed_not_due":
        t.add(Inv("c", "p", "delayed_send", "scheduled"))
    elif kind == "D_request_response":
        t.add(Inv("c", "p", "call"))
    elif kind == "E_mixed_tree":
        t.add(Inv("c1", "p", "call")); t.add(Inv("c2", "p", "send")); t.add(Inv("g1", "c1", "send")); t.add(Inv("g2", "c1", "call"))
    return t

SCENARIOS = ["A_one_way_running", "C_delayed_not_due", "D_request_response", "E_mixed_tree"]
