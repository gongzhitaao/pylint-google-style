---
id: PYG-2.13-property-cost
source: https://google.github.io/styleguide/pyguide.html#2134-decision
kind: soft
check: llm
scope: {nodes: [function, class]}
severity: should-fix
status: experimental
---
Statement: a property is cheap and unsurprising like plain attribute access;
do not hide I/O, slow computation or logic subclasses may want to override
behind one.

Question: does a property do I/O, slow work or other things a reader of
plain attribute access would not expect?

Bad:
    """Example code for one style rule."""

    class Report:
        """A sales report for one quarter.

        Attributes:
            quarter: The quarter covered, such as "2024Q1".
        """

        def __init__(self, quarter: str) -> None:
            """Creates the report for quarter."""
            self.quarter = quarter

        @property
        def rows(self) -> list[Row]:
            """The report rows, queried from the sales database."""
            return query_sales_database(self.quarter)

Good:
    """Example code for one style rule."""

    class Report:
        """A sales report for one quarter.

        Attributes:
            quarter: The quarter covered, such as "2024Q1".
        """

        def __init__(self, quarter: str) -> None:
            """Creates the report for quarter."""
            self.quarter = quarter

        def fetch_rows(self) -> list[Row]:
            """Queries the sales database for the report rows."""
            return query_sales_database(self.quarter)
