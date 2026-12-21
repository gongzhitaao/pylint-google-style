---
id: PYG-2.2-import-aliases
source: https://google.github.io/styleguide/pyguide.html#224-decision
kind: soft
check: llm
scope: {nodes: [import]}
severity: nit
status: experimental
---
Statement: use "import y as z" only when z is a standard abbreviation (np,
pd, tf), and "from x import y as z" only when y clashes with another name,
is inconveniently long, or is too generic in context.

Question: does an import alias rename a module for no reason the guide
allows (standard abbreviation, name clash, long or generic name)?

Bad:
    """Example code for one style rule."""

    import datetime as dtm


    def tomorrow(today: dtm.date) -> dtm.date:
        """Returns the day after today."""
        return today + dtm.timedelta(days=1)

Good:
    """Example code for one style rule."""

    import datetime


    def tomorrow(today: datetime.date) -> datetime.date:
        """Returns the day after today."""
        return today + datetime.timedelta(days=1)
