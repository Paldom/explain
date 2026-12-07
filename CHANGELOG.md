# Changelog

All notable changes to this repository's skills are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning: [SemVer](https://semver.org) on the plugin manifest
(breaking skill-interface change → major, new skill → minor, fix → patch).

## [Unreleased]

## [0.1.2] - 2026-12-07

### Added
- `assets/social-preview.png`, the repository's link preview, compiled from a spec in the same
  theme as the README's illustrations. Uploading it is a manual step in the repository settings.

### Fixed
- The listing descriptions (plugin manifest, marketplace entry, skills.sh grouping) said every
  claim is quoted and checked. They now say what the skill does: briefs and overviews quote each
  source by file and line, and a script locates every quote.
- README wording made exact in four places: the pitch, one benefit line, what the word limit
  counts, and how close to its line a quote must be.

## [0.1.1] - 2026-12-07

### Changed
- README restructured as a landing page: hook, navigation row, an overview picture, a benefits
  list, then the quick start with the demo after the first command; feature, comparison,
  measurement and workflow tables; a limits list. `docs/measurements.md` adds the side run's
  requests and where each number comes from.
- The demo is now a mocked session compiled from `assets/demo/demo.json`, in place of the VHS
  tape. Two illustrations (the whole flow, the page's layers) are compiled from specs in
  `assets/`. All three share one theme; `assets/README.md` says how to render them.

## [0.1.0] - 2026-12-05

### Added
- `explain` — user-invoked `/explain`: turns sprawling material into one layered brief, project
  overview, domain overview or tutorial. Briefs and overviews quote each source by file and line.
  A bundled checker verifies layers, word budgets, quote locations, links, a tutorial's shown
  output against a saved run, and that a click-through tutorial opens offline.
- `make check` and CI now run the `--self-test` of every script a skill ships.
- Repository scaffolded from the skills template.
