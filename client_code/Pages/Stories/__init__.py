from anvil import *

from ._anvil_designer import StoriesTemplate
from ... import px, state


class Stories(StoriesTemplate):
    """#stories: the twelve breach stories (list_stories); the calendar chooses the one on top. One story: Pages/Range."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d = state.call("list_stories")
        if not d:
            return
        n = self.dom_nodes
        now = [s for s in d["stories"] if s["id"] == d["now"]][0]
        n["now_link"].setAttribute("href", now["href"])
        px.set_text(n["now_title"], "%s: %s" % (now["org"], now["title"]))
        px.set_text(n["now_line"], now["line"])
        self.stories_panel.items = [dict(s, month_name=state.MONTHS_LONG[s["month"] - 1]) for s in d["stories"] if s["id"] != d["now"]]
