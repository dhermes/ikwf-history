# Static (Hugo) website for `ikwf-history.org`

## Publishing (to Google Cloud Storage)

To sync with the `gs://ikwf-history-website/` bucket, do the following:

```
git status --ignored .  # Ensure nothing extra is lingering
rm -fr ./public/
hugo  # Re-build
cd ./public/

gcloud storage rsync \
  --cache-control 'public, max-age=21600' \
  --recursive \
  --delete-unmatched-destination-objects \
  ./ \
  gs://ikwf-history-website/
```

After doing this, we can invalidate the CDN cache and then reset the cache
header on the invalidated URLs:

```bash
gcloud beta compute url-maps --project ikwf-history-website \
  invalidate-cdn-cache \
  ikwf-history-website \
  --host www.ikwf-history.org \
  --path '/2027/*' \
  --content-type 'text/html'

gcloud storage objects update \
  'gs://ikwf-history-website/2027/**/*.html' \
  --cache-control 'public,max-age=21600,immutable'
```

## Development

```
$ hugo serve --bind '0.0.0.0'
```

## Bracket JS / CSS / HTML

The bracket template is intended to be fully static, but benefits greatly by
borrowing from:

- [`brackets-manager.js`][1]
- [`brackets-viewer.js`][2]

The goal of that project is to "hydrate" and allow editing of a bracket in
JavaScript. The goal of this project is to pre-compute all brackets when
generating the pages and then just render static content. In addition, there are
a few other assumptions that the `brackets-*` make that we need to relax:

- a winner will be determined by score (in wrestling we also have pins and there
  are rare UTB, forfeits, disqualifications, etc.)
- bracket entries have seeds
- bracket slots are teams (instead we have an athlete name **AND** a team name)
- there are no bout numbers

## Current season

To generate the `/2027/{DIVISION}/` summary pages and the
`/2027/{DIVISION}/{WEIGHT}/` detail pages, run the following scripts from the
root of the repository. (Note these rely on the data from
`raw-data/2027/classes-for-site.json` which will be updated weekly.)

```
uv run python -m entrypoints.current_year_summaries
uv run python -m entrypoints.current_year_weight_classes
```

[1]: https://github.com/Drarig29/brackets-manager.js
[2]: https://github.com/Drarig29/brackets-viewer.js
