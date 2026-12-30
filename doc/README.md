# Documentation

The site is built with [MkDocs](https://www.mkdocs.org/) from the Markdown
sources in `doc/src`. The `docs.yml` workflow builds it with `--strict`, so a
broken link or a page missing from the nav fails the build. Run the same build
locally before opening a pull request.

## Test readings

The Tests tab shows what each service fork's test suites prove. Its pages are
written during the build from `doc/tests/<fork>.json`, one reading per fork, and
`doc/src/tests/` is never committed. A fork with no reading gets a stub page.

A reading is an exported file. Don't edit one by hand: its stamp stops matching
and the check refuses it. A pull request that adds or changes a reading can
change nothing outside `doc/tests/`. `dev-ci.yml` checks it with the scripts on
`main`. To take a reading down, delete its file.

## How to locally test the documentation

Write the Tests pages first, from the root of the repository (Python 3.12 or
later). Without them the build reports pages missing from the nav.

``` bash
python3 .github/scripts/test-catalog/pages.py doc/tests doc/src/tests
```

You can test the site with Docker or with `mkdocs` installed directly. In both
cases run the commands inside the `doc` folder.

With Docker, you just need to execute the following command and point your
browser to `http://127.0.0.1:8000/`:

``` bash
docker run --rm -v "$(pwd):$(pwd)" -w "$(pwd)" -p 8000:8000 \
    minidocks/mkdocs \
    mkdocs serve -a 0.0.0.0:8000
```

If you have installed `mkdocs` directly in your workstation, you can simply run:

``` bash
mkdocs serve
```

Even in this case, point your browser to `http://127.0.0.1:8000/`.
