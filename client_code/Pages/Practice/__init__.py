from anvil import *

from ._anvil_designer import PracticeTemplate
from ... import px, state


class Practice(PracticeTemplate):
    """#practice: everything you can do instead of read (practice_hub): the machines, the alert desk, today's log drill, the story of
    the month, the office, the inbox, the labs, the interview route, the clinic, Engagement Day and the staff kit."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d = state.call("practice_hub")
        if not d:
            return
        n = px.nodes(self)
        nx = d["summary"]["next"]
        n["next_link"].setAttribute("href", nx["href"])
        px.set_text(n["next_title"], nx["title"])
        px.set_text(n["next_text"], nx["text"])
        px.set_text(n["machines_note"], "Eight systems with settings, logs and access rules. Some lines are wrong, some only look wrong." if d["permission"]
                    else "They open after the permission lesson. It takes ten minutes.")
        self.machines_panel.items = d["machines"]
        self.shift_panel.items = d["shift"]
        self.logs_panel.items = d["logs"]
        n["log_link"].setAttribute("href", "#logs/" + d["today_log"]["id"])
        px.set_text(n["log_title"], d["today_log"]["title"] + (" (done)" if d["today_log"].get("best") is not None else ""))
        px.set_text(n["story_title"], "%s: %s" % (d["story"]["org"], d["story"]["title"]))
        px.set_text(n["story_line"], d["story"]["line"])
        n["story_link"].setAttribute("href", "#stories/" + d["story"]["id"])
        px.set_text(n["kit_tag"], "" if d["kit_open"] else "Lifetime")
        best = [c["best"] for c in d["inbox"] if c["best"] is not None]
        for name, v in (("office_best", d["office"]), ("inbox_best", max(best) if best else None), ("route_best", d["route"])):
            px.set_text(n[name], "" if v is None else "Done" if name == "route_best" else "Best %d" % v)
