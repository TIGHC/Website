<p align="center">
  <img src="assets/logo.png" width="300" alt="The Intiface Game Haptics Controller (TIGHC)">
</p>

# TIGHC Website

> **18+ only.** This is the website for TIGHC, software that connects to and
> controls adult haptic/sex toy devices. Intended for use only by adults aged
> 18 or older.

**Version 1.13.4** — see [CHANGELOG.md](CHANGELOG.md) for release history.

Source for [tighc.stuxie.dev](https://tighc.stuxie.dev), the landing site
for [TIGHC](https://github.com/TIGHC/Engine) (The Intiface Game Haptics
Controller). Plain HTML/CSS/JS, served directly from this repo via GitHub
Pages - no build step.

Website: https://tighc.stuxie.dev  
Repository: https://github.com/TIGHC/Website

## Structure

```
index.html                 # landing page - what TIGHC is, features, how it works, get started
404.html                    # custom error page, served automatically by GitHub Pages
favicon.ico                 # site-root copy browsers fall back to regardless of <link rel="icon">
engine.html                 # install/usage docs for the Engine (GUI, profiles, devices, settings)
profiles.html                # game profiles, fetched live from TIGHC Profiles via the GitHub API
profiles.js                  # fetches profiles.html's content from github.com/TIGHC/Profiles
changelogs.html               # tabbed changelog viewer (Engine / Profiles / Website)
changelogs.js                 # fetches and renders CHANGELOG.md from each repo for changelogs.html
changelog.html                # redirect alias for /changelogs (singular -> plural)
releases.html                  # TIGHC Engine releases, fetched live from the GitHub Releases API
releases.js                    # fetches and renders TIGHC/Engine's GitHub releases for releases.html
style.css                      # shared styles across all pages
script.js                      # 18+ notice, mobile nav toggle, and the light/dark theme toggle
versions.js                    # fetches VERSION.md from each repo on load and populates version badges site-wide

legal/index.html               # "Boring Legal Stuff" hub, linking to legal/*.html
legal/privacy.html, terms.html, cookies.html, imprint.html, disclaimer.html, opt-out.html

guides/index.html               # setup guides hub, linking to guides/*.html
guides/windows.html, macos.html, linux.html   # platform-specific setup guides
guides/install.html            # deploying a copy of this site (see Deploying below)
guides/developer.html          # running this site locally (see Local preview below)
guides/steam.html               # adding TIGHC to Steam + applying the library artwork

steam.html                      # Steam library artwork landing page
assets/steam.html               # redirects to the latest TIGHC_Steam_Assets.zip

assets/icon.png, logo.png, author.png, favicon.ico   # copied from the main TIGHC repo's assets/
assets/fontawesome/             # Font Awesome Free (vendored, self-hosted - see its own LICENSE.txt)

sitemap/index.html              # /sitemap: every public page in groups, as cards (generated)
sitemap.xml                     # sitemaps.org sitemap with absolute URLs (generated)
robots.txt                      # the live site's: allow all + Sitemap line (generated)
site.webmanifest                # web app manifest: name, colours, 192/512/maskable icons
apple-touch-icon.png            # 180px home-screen icon on the dark background (generated)
assets/icon-512.png             # source of the icon set; icon-32/192/maskable-512.png are generated

scripts/build-embeds.py           # writes the Discord link-preview embed into each page's <head>
scripts/build-sitemap.py          # PAGES list -> sitemap.xml, sitemap/index.html, robots.txt
scripts/build-site.py             # copies only the live site's files into _site for pages.yml; --check in CI
scripts/build-head-icons.py       # writes the five icon tags (with ?v=<version>) into every page's <head>
scripts/make-icons.php            # builds favicon.ico, apple-touch-icon.png and the PNG icons from icon-512.png
tests/                          # node:test unit tests for the JS, Python tests for the head tags,
                                # sitemap, per-environment robots/noindex and the dev server
.github/workflows/ci.yml        # runs the tests, the generated-file checks and html-validate on every push/PR
.github/workflows/pages.yml     # deploys main to GitHub Pages (only what scripts/build-site.py collects)
.htmlvalidate.json              # html-validate config (allows the Discord embed id)

dev-config.js                   # written by dev-server.py at startup - gitignored, never deployed
dev-server.py                   # local dev server shared by dev-server.sh/.bat (see Local preview below)
dev-server.sh                   # Unix wrapper for dev-server.py
dev-server.bat                  # Windows wrapper for dev-server.py

CHANGELOG.md / VERSION.md       # release history + current version (Date Versioning)
CONTRIBUTING.md                 # how to contribute a change
LICENSE.md                      # license text
commit.sh / commit.bat          # commit + tag a release, reading the version from VERSION.md
.gitignore
CNAME                           # custom domain (tighc.stuxie.dev) for GitHub Pages
```

## Theming

Every page defaults to a dark theme, respects the visitor's OS-level
`prefers-color-scheme: light` setting automatically, and has a light/dark
toggle button in the header (the sun/moon icon) that overrides either one -
the choice is stored in `localStorage` (`tighc-theme`) and re-applied by a
small inline script at the very top of each page's `<head>`, before
`style.css` loads, so there's no flash of the wrong theme on repeat visits.
All themeable colors are CSS custom properties defined once in `style.css`'s
`:root` block (dark values) with light overrides under both a
`prefers-color-scheme: light` media query and `:root[data-theme="light"]` -
adding a new color anywhere on the site should go through one of these
variables rather than a hardcoded hex/rgba value, so both themes stay in
sync automatically.

Icons site-wide are [Font Awesome Free](https://fontawesome.com), vendored
locally under `assets/fontawesome/` (solid + brands styles only) rather than
loaded from a CDN - this site's [privacy policy](legal/privacy.html) commits
to only ever contacting `api.github.com`/`raw.githubusercontent.com`, and a
third-party font CDN would be a new, undisclosed request. See
`assets/fontawesome/LICENSE.txt` for Font Awesome's own license terms.

`profiles.html` doesn't hardcode the game list - it calls the GitHub
Contents API to list folders in
[TIGHC Profiles](https://github.com/TIGHC/Profiles), then fetches
each folder's `profile.json` from `raw.githubusercontent.com` to render its
bindings. Adding a profile there shows up here automatically, no edits
needed on this side.

## Local preview

See [/guides/developer](https://tighc.stuxie.dev/guides/developer) to run
the site locally: `./dev-server.sh` (or `dev-server.bat`), with `--no-dev-mode`
to fetch content from GitHub like production and `--lan` to open it from a
phone or another device on your network. A local copy is never indexed: it
sends `noindex, nofollow` on every response and its `robots.txt` has no
sitemap.

## Deploying

GitHub Pages deploys `main` (`.github/workflows/pages.yml`), which only
changes through pull requests: work and releases happen on `test`, which goes
to `staging` and then `main` (see
[CONTRIBUTING.md](CONTRIBUTING.md#branches-and-going-live)). `staging` has no
hosted copy of its own. The `CNAME` file points the custom domain at GitHub Pages; don't
remove it unless the domain setup is changing too. See
[/guides/install](https://tighc.stuxie.dev/guides/install) for
self-hosting elsewhere.

Only the site itself is published: `scripts/build-site.py` copies the pages, their scripts, styles and
assets, and the root files Pages and browsers ask for (`CNAME`, `robots.txt`, `sitemap.xml`, the icons,
`site.webmanifest`) into `_site`, and the workflow uploads that folder. The commit and dev scripts,
`scripts/`, `tests/`, the Markdown docs and the rest of the tooling stay in the repo. CI runs
`python3 scripts/build-site.py --check`, which fails if a page in the sitemap's list or any file a
page links to is missing from the build, or if a tooling file got in.

## Testing

The parsing/formatting logic in `changelogs.js`, `profiles.js`, `releases.js`,
and `versions.js` (changelog Markdown parsing, profile binding/label
formatting and sorting, release-notes formatting and asset labeling/sorting,
version-string handling) has unit tests under `tests/`, using Node's
built-in test runner - no extra dependencies required:

```
node --test
python -m unittest discover -s tests -p "test_*.py"
bash tests/version.sh
```

The Python tests check every page's Discord embed and icon tags, the icon
files, the sitemap (page and XML, from the one `PAGES` list), and each
environment: the committed (live) `robots.txt` advertises the sitemap with no
noindex anywhere, while a local copy served by `dev-server.py` answers every
page with `noindex, nofollow` and a `robots.txt` without a sitemap.

CI (`.github/workflows/ci.yml`) runs these tests and validates the
top-level HTML pages with [html-validate](https://html-validate.org/) on
every push and pull request.

## Versioning

This project is past its first stable release and uses [Date Versioning](https://datevers.ing): each release is numbered by its UTC release date as `YY.MM.DD` (for example `26.10.23`), with `-1`, `-2`… for later releases the same day. See [CHANGELOG.md](CHANGELOG.md) for what changed in each release.

## License

See [LICENSE.md](LICENSE.md).

---

*Written & Maintained by <img src="https://global.media.stuxie.dev/icon.png" height="14" alt="StuxieDev" valign="middle"> [StuxieDev](https://stuxie.dev).*

*[A StuxieDev Project](https://projects.stuxie.dev)*
