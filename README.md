# ls4-website

Static redesign of [ls4.org](https://ls4.org) — the La Silla Schmidt Southern Survey.

No dependencies beyond Python 3 (standard library only).

```sh
python3 build.py                  # builds every page into ./site
python3 -m http.server -d site    # preview at http://localhost:8000
```

URLs match the old WordPress site, so existing links keep working.

## Deploying to GitHub Pages

`.github/workflows/deploy.yml` builds the site and publishes it on every push to `main`
(it can also be run by hand from the Actions tab).

One-time setup: in the repo go to **Settings → Pages → Build and deployment → Source** and
choose **GitHub Actions**.

- Without a custom domain the site is served at `https://<user>.github.io/ls4-website/`.
  The workflow passes that subfolder to the build as `BASE_PATH`, so all links still work.
- To serve it at `ls4.org`, add the domain under **Settings → Pages → Custom domain** and
  point DNS at GitHub Pages. The base path then becomes empty automatically.

`site/` is build output and is git-ignored. To test a subfolder build locally:
`BASE_PATH=/ls4-website python3 build.py`.

## Layout

| Path | What it is |
| --- | --- |
| `src/layout.html` | Shared page shell: header, navigation, footer |
| `src/pages/*.html` | One fragment per page. The first line is a `<!--meta {...} -->` JSON header (`title`, `path`, `section`, `description`) |
| `src/partials/*.html` | Shared snippets, pulled in with `<!--#include name-->` (sidebar subnavs, focal-plane diagram) |
| `build.py` | Assembles the pages; the top-nav menu is defined in `NAV` |
| `assets/css/style.css` | All styles; colours and fonts are CSS variables at the top |
| `assets/js/main.js` | Mobile menu, focal-plane legend, copy button, scroll reveal |

To edit content, change the page fragment in `src/pages/` and rerun `python3 build.py`.
