import pathlib

import bs4

import current_year

_HERE = pathlib.Path(__file__).resolve().parent
_ROOT = _HERE.parent.parent

_HTML_BEFORE = """\
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />

    <title>{division} &mdash; 2026-27 IKWF Season</title>

    <link rel="stylesheet" href="/css/division-current.17b07800.min.css" />
    <link rel="stylesheet" href="/css/footer.cb84bd19.min.css" />
  </head>
  <body>
    <main class="division-page">
      <header class="division-header">
        <a class="back-link" href="/2027/"> &larr; Current Season</a>

        <div class="header-main">
          <div>
            <span class="eyebrow">2026-27 SEASON</span>
            <h1>{division}</h1>
            <p class="header-description">
              Explore {division} athletes by weight class, compare the field, and
              follow individual records throughout the season.
            </p>
          </div>

          <img
            class="header-logo"
            src="/images/ikwf-logo-300x300.png"
            alt="Illinois Kids Wrestling Federation"
          />
        </div>
      </header>

      <section class="division-overview">
        <div class="overview-heading">
          <div>
            <span class="eyebrow">2026-27 SEASON</span>
            <h2>Weight classes</h2>
          </div>
          <p>Select a weight to explore athlete records and results.</p>
        </div>

        <div class="table-wrap">
          <table class="weight-table">
            <thead>
              <tr>
                <th scope="col" class="weight-column">Weight</th>
                <th scope="col" class="athletes-column">Athletes</th>
                <th scope="col" class="eligible-column">Eligible</th>
                <th scope="col" class="action-column">
                  <span class="visually-hidden">Explore</span>
                </th>
              </tr>
            </thead>
            <tbody>
"""
_HTML_TR = """\
<tr>
  <th scope="row">
    <a href="/2027/{division_slug}/{weight}/">{weight} lbs</a>
  </th>
  <td>
    <span class="count">{primary_count}</span>
    <span class="count-bar" style="--bar-width: {primary_bar_width}%"></span>
  </td>
  <td class="eligible-count">{eligible_count}</td>
  <td class="row-action">
    <a href="/2027/{division_slug}/{weight}/" aria-label="Explore {weight} pounds">
      &rarr;
    </a>
  </td>
</tr>
"""
_HTML_AFTER = """\
            </tbody>
          </table>
        </div>

        <div class="table-legend">
          <span class="legend-item">
            <span class="legend-swatch"></span>
            Athletes currently at each weight (projected weight class)
          </span>
        </div>
      </section>

      <section class="count-explainer">
        <div class="explainer-item">
          <span class="explainer-number">01</span>
          <div>
            <h3>Athletes</h3>
            <p>
              The number of athletes currently listed at that weight based on
              their projected weight.
            </p>
          </div>
        </div>

        <div class="explainer-item">
          <span class="explainer-number">02</span>
          <div>
            <h3>Eligible</h3>
            <p>
              The number of athletes eligible to compete at that weight,
              including athletes in lower age division or within a weight
              allowance.
            </p>
          </div>
        </div>
      </section>

      <section class="division-note">
        <p>
          These figures are updated as new tournament results and weigh-ins
          become available. For details about the data and methodology, see the
          <a href="/2027/faq/">FAQ</a>.
        </p>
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


def _write_html(weight_class_summary: current_year.WeightClassSummary) -> None:
    current_year_root = _ROOT / "static" / "static" / "2027"
    division = weight_class_summary.division
    slug = weight_class_summary.division_slug

    html_parts = [_HTML_BEFORE.format(division=division)]

    for weight_class in weight_class_summary.weight_classes:
        html_parts.append(
            _HTML_TR.format(
                division_slug=slug,
                weight=weight_class.weight,
                primary_count=weight_class.primary_count,
                primary_bar_width=str(weight_class.primary_bar_width),
                eligible_count=weight_class.eligible_count,
            )
        )

    html_parts.append(_HTML_AFTER)

    soup = bs4.BeautifulSoup("\n".join(html_parts), features="html.parser")
    as_html = soup.prettify(formatter="html")

    filename = current_year_root / slug / "index.html"
    with open(filename, "w") as file_obj:
        file_obj.write(as_html)


def main() -> None:
    weight_classes_for_site = current_year.load_weight_classes_for_site()
    for weight_class_summary in weight_classes_for_site:
        _write_html(weight_class_summary)


if __name__ == "__main__":
    main()
