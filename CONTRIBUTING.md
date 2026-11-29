<p align="center">
  <img src="assets/logo.png" width="300" alt="The Intiface Game Haptics Controller (TIGHC)">
</p>

# Contributing to the TIGHC Website

Issues and pull requests are welcome at
[github.com/TIGHC/Website](https://github.com/TIGHC/Website).

## Getting set up

No build tooling required - plain HTML/CSS/JS. See the [README](README.md)
for the file structure and the
[Developer Guide](https://tighc.stuxie.dev/guides/developer) to preview
locally.

## Making a change

- Keep pages consistent with `style.css` - avoid inline styles or one-off
  CSS unless there's a good reason.
- If you add a page, link it from the nav and footer on every existing page
  (see how `index.html` and the others do it), including the
  `/legal` "Boring Legal Stuff" footer link.
- `profiles.js`, `changelogs.js`, and `versions.js` fetch live content from
  the [TIGHC/Profiles](https://github.com/TIGHC/Profiles) and
  [TIGHC/Engine](https://github.com/TIGHC/Engine) repos at runtime - test
  changes to them with `./dev-server.sh`/`dev-server.bat` (not `file://`),
  since `fetch` needs an HTTP origin.
- Check a narrow viewport if you touch layout (the site is responsive down
  to mobile widths). There's no light theme to check - the site is dark-only.
- Any new page needs OpenGraph/Twitter meta tags and a `<link rel="canonical">`
  in its `<head>` - copy the pattern from an existing page.

## Branches and going live

- **`main` is what's live.** Nothing is pushed to it directly: it only changes when a pull request from `staging` is merged, and every push to `main` deploys https://tighc.stuxie.dev (`.github/workflows/pages.yml`).
- **`staging` is the last check before live.** It only changes when a pull request from `test` is merged. It has no hosted copy of its own (GitHub Pages publishes one branch per repo, and that's `main`), so checking staging means CI on the pull request plus a local run of `./dev-server.sh` on the `staging` branch.
- **Work happens on `test`**, or on a feature branch off `test` that's merged back into it. Releases are made on `test` too; `commit.sh` / `commit.bat` refuse to run on `staging` or `main`.
- **Going live:** push `test` with its tag (`git push origin test --tags`), open a pull request into staging (`gh pr create --base staging --head test`), check staging once it's merged, then open one from staging into main (`gh pr create --base main --head staging`). Merging that last one is what publishes the site.
- **Environments:** the live site is the committed site files as they are (`scripts/build-site.py` collects them into `_site` for Pages, leaving the scripts, tests and docs out): `robots.txt` advertises the sitemap and no page carries noindex. The only other copy is a local one from `dev-server.sh`/`.bat`, which sends `noindex, nofollow` on every response (an `X-Robots-Tag` header and a `<meta name="robots">`) and serves its own `robots.txt` without the Sitemap line.

## Versioning

This project uses [Date Versioning](https://datevers.ing). To release (on `test`):

1. Add a `## vYY.MM.DD` entry at the top of `CHANGELOG.md`, with its sections in this order: Added, Changed, Fixed, Removed, Security, Deprecated.
2. Set `VERSION.md` to the same bare version (no `v`): today's **UTC** date as `YY.MM.DD`, or `YY.MM.DD-1`, `-2`… for later releases the same UTC day. Never a future date. Use UTC, not local time: just after midnight in the UK it is still the previous day in UTC.
3. Bump the `?v=` stamps on the pages' own assets to the new version, then run `python scripts/build-head-icons.py` (the icon tags carry `?v=<version>`) and `python scripts/build-sitemap.py`.
4. Run the tests: `node --test`, `python -m unittest discover -s tests -p "test_*.py"`, `python scripts/build-site.py --check` and `bash tests/version.sh`.
5. Run `./commit.sh` (or `commit.bat` on Windows). It checks the branch and the version, commits and tags `vYY.MM.DD`, and never pushes; then follow "Going live" above.

## Discord preview and icons

Each page's `<head>` carries a Discord component embed. After adding a page or changing a page's title or description, run `python scripts/build-embeds.py` (the tests fail if it is out of date). A new page also needs the icon tags: run `python scripts/build-head-icons.py`, which writes the five of them (`/favicon.ico`, the 32 and 192px PNGs, `/apple-touch-icon.png`, `/site.webmanifest`, each with `?v=<version>`) into every page's `<head>`, 404 and redirect pages included. If the icon itself changes, replace `assets/icon-512.png` and run `php scripts/make-icons.php` (needs PHP's GD extension) to rebuild `favicon.ico`, `apple-touch-icon.png` and the 32, 192 and maskable 512px PNGs.

## Sitemap

`sitemap.xml`, `sitemap/index.html` and `robots.txt` are generated from one list, `PAGES` in `scripts/build-sitemap.py`, so the XML and the page can't drift apart. A new public page goes in that list (with its group) as well as in the nav/footer: then run `python scripts/build-sitemap.py` and commit the result. `python -m unittest discover -s tests` checks them, and that every listed page answers locally with noindex.

## Deploying

Merges to `main` publish automatically via GitHub Pages - no separate deploy
step (see "Branches and going live"). Don't remove the `CNAME` file unless the custom domain setup is
changing too. See the
[Install Guide](https://tighc.stuxie.dev/guides/install) for self-hosting
elsewhere.

## Reporting a bug

Open an issue with the page, browser, and what looked wrong (a screenshot
helps).
