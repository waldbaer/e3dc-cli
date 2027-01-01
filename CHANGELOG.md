# Changelog

All notable changes to this project will be documented in this file.

## [1.0.6] - 2027-01-01

### Fixes & Improvements
- History queries without any available data no longer abort all queries. All measured values are `null` instead.
  Example: `history_year` executed exactly at new year 0:00. ([#51](https://github.com/waldbaer/e3dc-cli/pull/51))
- Fix `history_year` and `history_previous_year` in leap years. The 31st December was missing. ([#51](https://github.com/waldbaer/e3dc-cli/pull/51))

### Dependencies (Productive)
- Bump jsonargparse from 4.42.0 to 4.55.0 ([#49](https://github.com/waldbaer/e3dc-cli/pull/49))
- Bump pydantic from 2.12.5 to 2.13.4 ([#36](https://github.com/waldbaer/e3dc-cli/pull/36), [#40](https://github.com/waldbaer/e3dc-cli/pull/40))
- Bump rich-argparse from 1.7.2 to 1.8.0 ([#38](https://github.com/waldbaer/e3dc-cli/pull/38))
- Bump tzlocal from 5.3.1 to 5.4.5 ([#45](https://github.com/waldbaer/e3dc-cli/pull/45), [#46](https://github.com/waldbaer/e3dc-cli/pull/46))

### Dependencies (Dev)
- Bump pytest-cov from 7.0.0 to 7.1.0 ([#33](https://github.com/waldbaer/e3dc-cli/pull/33))
- Bump pytest-mock from 3.15.1 to 3.17.0 ([#47](https://github.com/waldbaer/e3dc-cli/pull/47))
- Bump ruff from 0.14.10 to 0.17.8 ([#28](https://github.com/waldbaer/e3dc-cli/pull/28), [#31](https://github.com/waldbaer/e3dc-cli/pull/31), [#34](https://github.com/waldbaer/e3dc-cli/pull/34), [#37](https://github.com/waldbaer/e3dc-cli/pull/37), [#42](https://github.com/waldbaer/e3dc-cli/pull/42), [#43](https://github.com/waldbaer/e3dc-cli/pull/43), [#44](https://github.com/waldbaer/e3dc-cli/pull/44), [#48](https://github.com/waldbaer/e3dc-cli/pull/48))
- Remove mkdocs and mkdocs-material ([#32](https://github.com/waldbaer/e3dc-cli/pull/32))

### Development
- Run tests without hardware dependency in CI ([#50](https://github.com/waldbaer/e3dc-cli/pull/50))

## [1.0.5] - 2026-01-09

### Breaking Changes
- Python minimum version increased from 3.9 to 3.10 ([#26](https://github.com/waldbaer/e3dc-cli/pull/26))

### Dependencies (Productive)
- Bump pye3dc from 0.9.3 to 0.10.0 ([#26](https://github.com/waldbaer/e3dc-cli/pull/26))

### Dependencies (Dev)
- Bump ruff from 0.14.3 to 0.14.10 ([#22](https://github.com/waldbaer/e3dc-cli/pull/22))
- Bump mkdocs-material from 9.6.22 to 9.7.1 ([#23](https://github.com/waldbaer/e3dc-cli/pull/23))
- Bump pydantic from 2.12.3 to 2.12.5 ([#24](https://github.com/waldbaer/e3dc-cli/pull/24))

## [1.0.4] - 2025-11-01

### Dependencies (only productive)
- Bump pye3dc from 0.9.2 to 0.9.3

## [1.0.3] - 2025-04-02

### Dependencies (only productive)
- Bump tzlocal from 5.2 to 5.3.1
- Bump jsonargparse from 4.36.0 to 4.38.0
- Bump rich-argparse from 1.6.0 to 1.7.0

## [1.0.2] - 2025-01-26

### Fixes & Improvements
- Rework error handling

## [1.0.1] - 2025-01-25

### Fixes & Improvements
- Typos & Project meta-data

### Dependencies
- Bump jsonargparse from 4.35.0 to 4.36.0 ([#3](https://github.com/waldbaer/e3dc-cli/pull/3))
- Bump pydantic from 2.10.4 to 2.10.5 ([#2](https://github.com/waldbaer/e3dc-cli/pull/2))

## [1.0.0] - 2025-01-03

Rework to [hyper-modern structure](https://cjolowicz.github.io/posts/hypermodern-python-01-setup/)

### Improvements
- Use [python-pdm](https://pdm-project.org/)
- Use src layout
- Use ruff linter and formatter
- Implement tests (100% coverage)
- Publish to [PyPI](https://pypi.org/) index

## [0.9.0] - 2024-12-16

Setter and several new queries.

### Features
- New Queries:
  - live_wallbox
  - live_powermeter
  - static_system
- Setter:
  - power_limits
  - powersave
  - weather_regulated_charge

## [0.1.0] - 2024-11-26

Initial version.

### Features
- Query live status (system, batteries, inverter, ...)
- Query historical data (day, month, ...)
- Multiple queries
- Machine-readable JSON output
