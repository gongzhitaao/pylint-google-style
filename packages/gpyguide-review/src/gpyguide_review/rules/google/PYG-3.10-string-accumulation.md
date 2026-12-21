---
id: PYG-3.10-string-accumulation
source: https://google.github.io/styleguide/pyguide.html#310-strings
kind: mechanical
check: C9043
scope: {nodes: [function]}
severity: should-fix
status: enabled
---
Statement: do not build a string with + or += in a loop; append the pieces
to a list and join it, or write them to an io.StringIO.

Bad:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def employee_table(employees: Iterable[tuple[str, str]]) -> str:
        """Returns employees as the rows of an HTML table."""
        table = "<table>"
        for last_name, first_name in employees:
            table += f"<tr><td>{last_name}, {first_name}</td></tr>"
        return table + "</table>"

Good:
    """Example code for one style rule."""

    from collections.abc import Iterable


    def employee_table(employees: Iterable[tuple[str, str]]) -> str:
        """Returns employees as the rows of an HTML table."""
        rows = ["<table>"]
        for last_name, first_name in employees:
            rows.append(f"<tr><td>{last_name}, {first_name}</td></tr>")
        rows.append("</table>")
        return "".join(rows)
