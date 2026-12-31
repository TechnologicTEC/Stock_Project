"""
What the site says about its score, and the figures behind it, in one place.

The research program tested the score on corrected data (the companies really in
each index at each date, and market values without later share splits in them) in
two periods and two indexes. It is not shown to predict returns in any of the
four. Every page that speaks of it takes its words from here, so no page can say
more than another, or more than the evidence.

The figures do not follow the stored monthly run. That run still carries two
known errors, so clearing its bar would prove nothing. They are the research
result files' own, and tests/test_score_words.py holds them to those files.
(The site itself never reads research/.)

engine/ cannot import app/, so its few sentences are held to these by the same test.
"""
from __future__ import annotations

import streamlit as st

TESTED = "The score has been tested, and it is not shown to predict returns."
NOT_SHOWN = "not shown to predict returns"
HEADLINE = f"Tested: {NOT_SHOWN}"
LUCK = ("In two corrected tests, 2016 to 2021 and 2021 to 2026, "
        "the score's ranking could not be told from luck")
COVERED = ("The tests covered four of the score's six parts: "
           "news sentiment and analyst view were not tested.")
NO_FACTOR = "On corrected data neither the score nor any of its four measured factors clears its bar"
COUNTS = "a result counts at a t of about 2, up or down"
BOTS = "The bots' returns cannot say whether the score works."

PERIODS = ("2016 to 2021", "2021 to 2026")
LABELS = {"sp500": "S&P 500", "sp400": "S&P 400"}
# Average monthly rank correlation between the score and the next month's return,
# with its t, for each of PERIODS.
CORRECTED = {
    "sp500": ((-0.0066, -0.44), (0.0275, 1.81)),
    "sp400": ((-0.0192, -1.34), (0.0205, 1.51)),
}


def figures(index: str) -> tuple[str, str]:
    """('-0.0066 (t -0.44)', '+0.0275 (t 1.81)'): one index, both periods."""
    return tuple(f"{ic:+.4f} (t {t:.2f})" for ic, t in CORRECTED[index])


def table_html() -> str:
    """The four figures as a panel table."""
    # Tighter than a page table: the panel it sits in is a third of the page wide.
    tight = 'style="padding-left:0;padding-right:6px;white-space:nowrap;font-size:11.5px"'
    head = "".join(f'<th class="num" {tight}>{period}</th>' for period in PERIODS)
    body = "".join(
        f"<tr><td {tight}>{LABELS[index]}</td>" + "".join(f'<td class="num" {tight}>{one}</td>' for one in figures(index)) + "</tr>"
        for index in CORRECTED)
    return f'<table class="cp-table"><thead><tr><th></th>{head}</tr></thead><tbody>{body}</tbody></table>'


def table_markdown() -> str:
    """The same four figures, for a note written in markdown. Non-breaking spaces keep
    '(t -0.44)' and 'S&P 500' in one piece on a phone."""
    rows = "\n".join(
        f"| {LABELS[index]} | {' | '.join(figures(index))} |".replace("(t ", "(t\u00a0").replace("S&P ", "S&P\u00a0")
        for index in CORRECTED)
    return f"| | {' | '.join(PERIODS)} |\n|---|---|---|\n{rows}"


def validation_link() -> None:
    """A link to the page that says how the score was tested."""
    try:
        st.page_link("pages/6_validation.py", label="How this was tested: the Validation page", icon="🔎")
    except Exception:
        # A path that can't resolve shouldn't cost the reader the note above it.
        st.caption("How this was tested: see the **Validation** page.")
