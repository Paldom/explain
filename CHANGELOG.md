# Changelog

All notable changes to this repository's skills are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning: [SemVer](https://semver.org) on the plugin manifest
(breaking skill-interface change → major, new skill → minor, fix → patch).

## [Unreleased]

## [0.1.0] - 2026-12-05

### Added
- `explain` — user-invoked `/explain`: turns sprawling material into one layered brief, project
  overview, domain overview or tutorial. Briefs and overviews quote each source by file and line.
  A bundled checker verifies layers, word budgets, quote locations, links, a tutorial's shown
  output against a saved run, and that a click-through tutorial opens offline.
- `make check` and CI now run the `--self-test` of every script a skill ships.
- Repository scaffolded from the skills template.
