import anvil.server
from anvil import *

from ._anvil_designer import RangeTemplate
from ... import lifetime, px, state

# kind: (exercise when the address names none, title or "" = the exercise's own, line under it or "" = its own)
KINDS = {
    "machines": ("shares", "", ""),
    "permission": ("lesson", "Permission first", "The difference between a tester and a criminal is a signed paper. Ten minutes, before you touch a practice machine."),
    "shift": ("a1", "", "Alerts arrive while the clock runs. Look things up, close what is harmless, escalate what is real. The answers come at the end."),
    "inbox": ("morning", "", "Spot the parts that decide it. Letting ordinary mail through counts as much as catching the bad ones."),
    "logs": ("", "", "One log, one question."),
    "stories": ("", "", ""),
    "route": ("admin", "From administrator to security", "You may already do half of the job. Tick what you do, see its security name, make a proof and practise the answer."),
}


class Range(RangeTemplate):
    """#machines/<id>, #permission, #shift/<id>, #inbox/<id>, #logs/<id>, #stories/<id>, #route: one practice exercise.
    range_open says whether it is open (the permission lesson or lifetime access may come first) and what the page may show."""

    def __init__(self, args=(), kind="machines", **properties):
        super().__init__(**properties)
        self.kind = kind
        default, title, lead = KINDS[kind]
        ref = args[0] if args else (default or anvil.server.call_s("practice_hub")["today_log"]["id"])
        n = self.dom_nodes
        r = anvil.server.call("range_open", kind, ref)
        for box in (self.permission_box, self.lifetime_box, self.missing_box, self.join_line, self.stage):
            box.visible = False
        if not r.get("ok"):
            self.missing_box.visible = True
            px.set_text(n["h1"], "Not found")
            return
        meta = r.get("meta") or r["view"]
        px.set_text(n["h1"], title or meta.get("title"))
        px.title(title or meta.get("title"))
        px.set_text(n["lead"], lead or meta.get("line"))
        bits = [meta.get("org"), meta.get("when"), "About %s minutes" % meta["minutes"] if meta.get("minutes") else ""]
        px.set_text(n["meta"], " · ".join([b for b in bits if b]))
        if kind == "stories":
            n["back"].setAttribute("href", "#stories")
            px.set_text(n["back_text"], "Breach stories")
        self.feature = r.get("feature") or ""
        if r["lock"]:
            self.permission_box.visible = r["lock"] == "permission"
            self.lifetime_box.visible = r["lock"] == "lifetime"
            px.set_text(n["gate_h"], meta.get("title"))
            return
        self.stage.visible = True
        self.stage.view = r["view"]
        self.join_line.visible = not r["view"]["signed_in"] and bool(r["view"].get("done"))

    @handle("stage", "changed")
    def stage_changed(self, view, finished, **event_args):
        if finished and not view["signed_in"]:
            self.join_line.visible = True
        if finished and view["signed_in"]:
            px.confetti()

    @handle("offer_button", "click")
    def offer_button_click(self, **event_args):
        lifetime.offer(self.feature)
