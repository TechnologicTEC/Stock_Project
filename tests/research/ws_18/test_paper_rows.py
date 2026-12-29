"""Every place that quotes Hou, Xue and Zhang's (2020) rows for research spending (Rdm) and for operating cash flow to price (Ocp), held to the two rows as read at the authors' own site on 30 Dec 2026
(research/workstreams/ws_18/paper_rows.csv; the reading is in that folder's LOG.md, ruling F23). Table 3 prints a t without its sign, and both rows are above zero throughout."""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
COLUMNS = ("NYSE-VW", "NYSE-EW", "All-VW", "All-EW", "FM-WLS", "FM-OLS", "NYSE-VW-SS", "FM-WLS-SS")


def _rows() -> dict[tuple[str, str], tuple[str, str]]:
    with (ROOT / "research/workstreams/ws_18/paper_rows.csv").open(encoding="utf-8", newline="") as handle:
        return {(one["row"], one["column"]): (one["figure"], one["t"]) for one in csv.DictReader(handle)}


def _quotes(rows: dict) -> list[tuple[str, str]]:
    """Each file that quotes a figure, with the words it must then hold."""
    def of(row: str, column: str, how: str = "{} (t {})") -> str:
        return how.format(*rows[row, column])

    report, registry, design = "research/findings/ws_18.md", "research/registry/ws_18.yaml", "research/workstreams/ws_18/design.md"
    note, ideas = "research/plans/next-workstream.md", "research/workstreams/phase_2/next_workstream_ideas.csv"
    value, capital = "research/literature/ws-01-valuation.md", "research/literature/ws-07-capital.md"
    whole, first = "{}% a month, t {}, value weights, ", "{}, t {}, in the first paper's years"
    return [
        (report, f"carrying the weight, {of('Rdm', 'NYSE-VW')} in % a month, and in a regression that weights companies by size, a slope of {of('Rdm', 'FM-WLS')}."),
        (report, f"In the first paper's own years the same table has {of('Rdm', 'NYSE-VW-SS')}, which is not significant."),
        (report, f"{of('Rdm', 'NYSE-EW')} with every company counted equally, and in the first paper's years a size-weighted slope of {of('Rdm', 'FM-WLS-SS')}."),
        (report, f"carrying the weight, {of('Ocp', 'NYSE-VW')} in % a month, and {of('Ocp', 'NYSE-VW-SS')} in the first paper's own years. In a regression that weights companies by size the slope is "
                 f"{of('Ocp', 'FM-WLS')}."),
        *((where, words) for where in (registry, design) for words in (
            of("Rdm", "NYSE-VW", whole) + "1976 to 2016", of("Rdm", "NYSE-VW-SS", "Against: {}, t {}, in the first paper's years"),
            of("Ocp", "NYSE-VW", whole) + "1972 to 2016", of("Ocp", "NYSE-VW-SS", first))),
        (design, of("Rdm", "NYSE-VW", "Table 3, give {}% a month, t {}.")),
        (design, f"| Rdm, research spending to market | **{of('Rdm', 'NYSE-VW')}** | {of('Rdm', 'NYSE-VW-SS')} | {of('Rdm', 'All-VW')} | {of('Rdm', 'FM-WLS')} |"),
        (design, f"| Ocp, operating cash flow to price | {of('Ocp', 'NYSE-VW')} | {of('Ocp', 'NYSE-VW-SS')} | {of('Ocp', 'All-VW')} | {of('Ocp', 'FM-WLS')} |"),
        (design, "`Rdm " + " ".join(of("Rdm", column, "{} {}") for column in COLUMNS) + "`"),
        (note, f"| Research spending over market value | {of('Rdm', 'NYSE-VW')}, not confirmed |"),
        (note, f"| Operating cash flow to price | {of('Ocp', 'NYSE-VW')} |"),
        (ideas, f'07,RDM,"Research spending over market value",A,B,other,100,has,no,yes,{of("Rdm", "NYSE-VW", "{}")},10'),
        (ideas, of("Rdm", "NYSE-VW", '"Hou, Xue and Zhang 2020 as the note gives it (t {1}); not confirmed in the lookup"')),
        (ideas, f'01,CFP,"Operating cash flow to price",A,B,other,100,has,no,yes,{of("Ocp", "NYSE-VW", "{}")},10'),
        (value, of("Ocp", "NYSE-VW", "operating-cash-flow-to-price {}% (t = {})")),
        (value, of("Ocp", "NYSE-VW", "from 1972: {}%/month (t = {})")),
        (capital, f"R&D-to-market NYSE-VW {of('Rdm', 'NYSE-VW', '{}% (t = {})')}, NYSE-EW {of('Rdm', 'NYSE-EW', '{}% (t = {})')}, original sample {of('Rdm', 'NYSE-VW-SS', '{}% (t = {})')}, "
                  f"FM-WLS {of('Rdm', 'FM-WLS', '{} (t = {})')}."),
    ]


def _that_differ(rows: dict) -> list[tuple[str, str]]:
    return [(where, words) for where, words in _quotes(rows) if words not in " ".join((ROOT / where).read_text(encoding="utf-8").split())]


def test_the_two_rows_are_whole():
    assert list(_rows()) == [(row, column) for row in ("Rdm", "Ocp") for column in COLUMNS]


def test_every_quoted_figure_is_the_papers():
    assert _that_differ(_rows()) == []


@pytest.mark.parametrize("place", [("Rdm", column) for column in COLUMNS] + [("Ocp", column) for column in ("NYSE-VW", "All-VW", "FM-WLS", "NYSE-VW-SS")])
@pytest.mark.parametrize("which", [0, 1])
def test_and_one_that_differed_would_be_found(place, which):
    rows = _rows()
    changed = list(rows[place])
    changed[which] = "9.99"
    assert _that_differ({**rows, place: tuple(changed)}) != []
