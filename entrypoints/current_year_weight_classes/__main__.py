import html
import json
import pathlib

import bs4
import pydantic

import current_year

_HERE = pathlib.Path(__file__).resolve().parent
_ROOT = _HERE.parent.parent
_HTML_BEFORE = """\
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />

    <title>{division} {weight} &mdash; 2026-27 IKWF Season</title>

    <link rel="stylesheet" href="/css/weight-class-current.816bf4a6.css" />
    <link rel="stylesheet" href="/css/footer.cb84bd19.min.css" />
    <script src="/js/weight-class-current.2fe39855.min.js" defer></script>
  </head>
  <body>
    <main class="weight-page">
      <header class="weight-header">
        <a class="back-link" href="/2027/{division_slug}/"> &larr; {division}</a>

        <div class="header-main">
          <div>
            <span class="eyebrow">2026-27 SEASON</span>
            <h1>{weight} lbs</h1>
            <p class="header-description">
              Explore athletes, records, and state results at {division} {weight}.
            </p>
          </div>

          <img
            class="header-logo"
            src="/images/ikwf-logo-300x300.png"
            alt="Illinois Kids Wrestling Federation"
          />
        </div>
      </header>

      <section class="athlete-section">
        <div class="section-heading">
          <div>
            <span class="eyebrow">ATHLETE TRACKER</span>
            <h2>{division} {weight}</h2>
          </div>
          <p id="result-count" aria-live="polite"></p>
        </div>

        <div class="filters" aria-label="Athlete filters">
          <label class="filter-control">
            <span>Sectional</span>
            <select id="sectional-filter">
              <option value="all">All sectionals</option>
              <option value="Central">Central</option>
              <option value="Central Chicago">Central Chicago</option>
              <option value="North">North</option>
              <option value="North Chicago">North Chicago</option>
              <option value="South">South</option>
              <option value="South Chicago">South Chicago</option>
              <option value="West">West</option>
              <option value="West Chicago">West Chicago</option>
            </select>
          </label>

          <label class="primary-filter">
            <input id="primary-filter" type="checkbox" checked />
            <span>Primary weight only</span>
          </label>

          <label class="filter-control page-size-control">
            <span>Rows per page</span>
            <select id="page-size-filter">
              <option value="10">10</option>
              <option value="20">20</option>
              <option value="50">50</option>
              <option value="100">100</option>
              <option value="200">200</option>
            </select>
          </label>
        </div>

        <div class="table-wrap">
          <table class="athlete-table">
            <thead>
              <tr>
                <th scope="col">Name</th>
                <th scope="col">Club</th>
                <th scope="col">Sectional</th>
                <th scope="col">W</th>
                <th scope="col">L</th>
                <th scope="col">IKWF age</th>
                <th scope="col">Projected weight</th>
                <th scope="col">State result (2026)</th>
              </tr>
            </thead>
            <tbody id="athlete-rows">
"""
_HTML_TR = """\
<tr
  data-primary="{primary}"
  data-sectional="{sectional}"
  data-win-loss-by-division="{winloss_by_division}"
  data-weigh-ins="{weigh_ins}"
>
  <td>{name}</td>
  <td>{club_name}</td>
  <td>{sectional}</td>
  <td>{win}</td>
  <td>{loss}</td>
  <td{ikwf_age_css_class}>{ikwf_age}</td>
  <td{projected_weight_css_class}>{projected_weight}</td>
  <td>{previous_year_result}</td>
</tr>
"""
_HTML_AFTER = """\
            </tbody>
          </table>
        </div>

        <nav class="pagination" aria-label="Athlete table pages">
          <button id="previous-page" type="button">&larr; Previous</button>
          <span id="page-status" aria-live="polite"></span>
          <button id="next-page" type="button">Next &rarr;</button>
        </nav>
      </section>

      <footer class="footer">
        <p>
          An independent project preserving and exploring the history of
          Illinois youth wrestling.
        </p>
        <p>
          Created by Coach
          <a href="/bios/danny-hermes/">Danny Hermes</a>
        </p>
      </footer>
    </main>
  </body>
</html>
"""


class _WinlossByDivision(pydantic.RootModel[list[current_year.DivisionWinLoss]]):
    pass


class _WeighIns(pydantic.RootModel[list[current_year.WeighIn]]):
    pass


def _write_html(
    division: str, division_slug: str, weight_class: current_year.WeightClass
) -> None:
    current_year_root = _ROOT / "static" / "static" / "2027"
    weight = weight_class.weight

    html_parts = [
        _HTML_BEFORE.format(
            division=division, division_slug=division_slug, weight=weight
        )
    ]

    for entry in weight_class.athletes:
        primary_str = "true" if entry.primary else "false"

        as_root = _WinlossByDivision(root=entry.winloss_by_division)
        as_python = as_root.model_dump(mode="json")
        winloss_by_division_str = json.dumps(as_python, separators=(",", ":"))

        as_root = _WeighIns(root=entry.weigh_ins)
        as_python = as_root.model_dump(mode="json")
        weigh_ins_str = json.dumps(as_python, separators=(",", ":"))

        ikwf_age_css_class = (
            ' class="below-division"' if entry.age_below_division else ""
        )

        if entry.weight_threshold > 0:
            projected_weight_css_class = ' class="above-weight"'
        elif entry.weight_threshold < 0:
            projected_weight_css_class = ' class="below-weight"'
        else:
            projected_weight_css_class = ""

        previous_year_result = entry.previous_year_result or ""
        html_parts.append(
            _HTML_TR.format(
                primary=primary_str,
                sectional=entry.sectional,
                winloss_by_division=html.escape(winloss_by_division_str),
                weigh_ins=html.escape(weigh_ins_str),
                name=html.escape(entry.name),
                club_name=html.escape(entry.club_name),
                win=entry.win,
                loss=entry.loss,
                ikwf_age=entry.ikwf_age,
                ikwf_age_css_class=ikwf_age_css_class,
                projected_weight=str(entry.projected_weight),
                projected_weight_css_class=projected_weight_css_class,
                previous_year_result=previous_year_result,
            )
        )

    html_parts.append(_HTML_AFTER)

    soup = bs4.BeautifulSoup("\n".join(html_parts), features="html.parser")
    as_html = soup.prettify(formatter="html")

    filename = current_year_root / division_slug / str(weight) / "index.html"
    with open(filename, "w") as file_obj:
        file_obj.write(as_html)

    print(f"Done: {division_slug}/{weight}")


def main() -> None:
    weight_classes_for_site = current_year.load_weight_classes_for_site()
    for weight_class_summary in weight_classes_for_site:
        for weight_class in weight_class_summary.weight_classes:
            _write_html(
                weight_class_summary.division,
                weight_class_summary.division_slug,
                weight_class,
            )


if __name__ == "__main__":
    main()
