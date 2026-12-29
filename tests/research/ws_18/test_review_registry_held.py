"""The checking session's reading of WS-18's registry entries beside the design's drafts and the result files
(research/reviews/ws_18/registry_held.py), on made-up words."""
from research.reviews.ws_18 import registry_held as held

DESIGN = """## 5. Something else

```yaml
not: this
```

## 6. The draft registry entries

Words before.

```yaml
registered_on: <the day>
questions:
  - id: WS18-ONE
    prior_evidence: >
      For it. Likeness: <from the measure; each under
      0.50 in size>. Coverage: <by index and year>.
    noise_seed: 18000002
```

### After
"""
REGISTRY = """registered_on: 2026-12-29
questions:
  - id: WS18-ONE
    prior_evidence: >
      For it. Likeness: growth 0.1 and
      0.2. Coverage: S&P 500 30.2%.
    noise_seed: 18000002
"""


def test_the_draft_is_the_yaml_of_section_6():
    assert held.draft_of(DESIGN).startswith("registered_on: <the day>") and "not: this" not in held.draft_of(DESIGN)


def test_the_same_words_but_for_the_marked_places_gives_what_fills_each():
    filled, apart = held.held_to_the_draft(REGISTRY, held.draft_of(DESIGN))
    assert apart is None
    assert filled == [("<the day>", "2026-12-29"), ("<from the measure; each under 0.50 in size>", "growth 0.1 and 0.2"), ("<by index and year>", "S&P 500 30.2%")]


def test_a_word_changed_outside_a_marked_place_is_shown():
    filled, apart = held.held_to_the_draft(REGISTRY.replace("For it.", "Against it."), held.draft_of(DESIGN))
    assert filled is None and "Against" in apart and "For" in apart
    filled, apart = held.held_to_the_draft(REGISTRY.replace("18000002", "18000003"), held.draft_of(DESIGN))
    assert filled is None and "18000003" in apart


ALIKE = {"valuation": 0.51036,"growth": -0.02048, "EARNINGS_TO_PRICE": 0.2142, "WS02-GPA": 0.0316}
OTHER = {"valuation": 0.45611, "growth": -0.1151, "EARNINGS_TO_PRICE": 0.0391, "WS02-GPA": 0.0802}
SAID = "the site's valuation factor 0.5104 and 0.4561; the other three controls, growth -0.020 and -0.115; the valuation factor's parts, earnings to price 0.214 and 0.039; WS02-GPA 0.032 and 0.080."


def test_every_likeness_written_is_the_result_files_rounded():
    assert held.likeness_problems(SAID, ALIKE, OTHER) == (8, [])


def test_a_likeness_that_is_wrong_or_left_out_is_named():
    count, problems = held.likeness_problems(SAID.replace("-0.115", "-0.116"), ALIKE, OTHER)
    assert count == 8 and len(problems) == 1 and "growth" in problems[0] and "-0.116" in problems[0]
    count, problems = held.likeness_problems(SAID.replace("; WS02-GPA 0.032 and 0.080", ""), ALIKE, OTHER)
    assert count == 6 and problems == ["WS02-GPA: in the result file and not in the entry"]


COVERAGE = "Coverage: of all member months. S&P 500 30.2%: 2016 25.3, 2017 27.6. S&P 400 26.2%: 2016 22.5, 2017 25.9."


def test_every_coverage_written_is_the_result_files():
    one, other = {"of_all_members": 30.2, "by_year": {"2016": 25.3, "2017": 27.6}}, {"of_all_members": 26.2, "by_year": {"2016": 22.5, "2017": 25.9}}
    assert held.coverage_problems(COVERAGE, one, other) == (6, [])
    count, problems = held.coverage_problems(COVERAGE.replace("2017 25.9", "2017 25.8"), one, other)
    assert count == 6 and len(problems) == 1 and "2017" in problems[0] and "S&P 400" in problems[0]
    count, problems = held.coverage_problems(COVERAGE, {**one, "by_year": {**one["by_year"], "2018": 28.2}}, other)
    assert problems == ["S&P 500 2018: in the result file and not in the entry"]


def test_a_ruling_is_read_from_the_log_and_held_to_the_entry_word_for_word():
    log = "- F17. Something.\n- F18. It may be registered. It is 0.5104 alike.\n- F19. It stays dropped.\n"
    assert held.ruling_in(log, "F18") == "It may be registered. It is 0.5104 alike."
    assert held.quotes(held.ruling_in(log, "F18"), 'allowed by a ruling: "It may be registered. It is\n      0.5104 alike." The rows')
    assert not held.quotes(held.ruling_in(log, "F18"), 'allowed by a ruling: "It may be registered. It is 0.51 alike."')
