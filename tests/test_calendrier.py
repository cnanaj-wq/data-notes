import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "calendrier", Path(__file__).parent.parent / "scripts" / "calendrier.py"
)
calendrier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(calendrier)

PAGE = """
<h2 tabindex="-1" id="js-contribution-activity-description" class="f4">
  1,234
  contributions
    in the last year
</h2>
<td data-date="2026-01-04" id="contribution-day-component-0-0" data-level="0"></td>
<td data-date="2026-01-05" id="contribution-day-component-1-0" data-level="2"></td>
<td data-date="2026-02-01" id="contribution-day-component-0-4" data-level="4"></td>
<tool-tip for="contribution-day-component-0-0">No contributions on January 4th.</tool-tip>
<tool-tip for="contribution-day-component-1-0">3 contributions on January 5th.</tool-tip>
<tool-tip for="contribution-day-component-0-4">1 contribution on February 1st.</tool-tip>
"""


def test_lit_les_vrais_chiffres():
    d = calendrier.lire(PAGE)
    assert d["total"] == 1234
    assert [(j["d"], j["n"], j["l"]) for j in d["jours"]] == [
        ("2026-01-04", 0, 0),
        ("2026-01-05", 3, 2),
        ("2026-02-01", 1, 4),
    ]
    assert d["decalage"] == 0  # le 4 janvier 2026 est un dimanche


def test_page_sans_calendrier_refusee():
    try:
        calendrier.lire("<html></html>")
    except ValueError:
        return
    raise AssertionError("une page sans calendrier doit être refusée")
