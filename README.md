# Network Change Window Planner

[![Tests](https://github.com/iamsamrz/network-change-window-planner/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/iamsamrz/network-change-window-planner/actions/workflows/tests.yml)
[![Latest release](https://img.shields.io/github/v/release/iamsamrz/network-change-window-planner)](https://github.com/iamsamrz/network-change-window-planner/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](#quick-start)
[![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fiamsamrz%2Fnetwork-change-window-planner%2Fcoverage-badge%2Fcoverage-badge.json)](https://github.com/iamsamrz/network-change-window-planner/actions/workflows/tests.yml)

Schedule a network change from task dependencies and calculate the latest time to start rollback. The offline CLI uses the Python standard library.

## Quick start

From the repository root, run this with Python 3.9 or later.

```sh
python3 planner.py examples/two-site.json
```

The fictional switch uplink migration has a 10:00–11:00 p.m. window (UTC−05:00).

| Task | Start | Finish |
| --- | --- | --- |
| Prechecks | 10:00 p.m. | 10:05 p.m. |
| Site A uplink | 10:05 p.m. | 10:25 p.m. |
| Site B uplink | 10:05 p.m. | 10:30 p.m. |
| Joint validation | 10:30 p.m. | 10:45 p.m. |

Rollback takes 15 minutes and verification takes 10. The latest rollback start is **10:35 p.m.** The plan finishes **10 minutes late** relative to that cutoff, so it exits 1. On a copy of the sample, moving the window end to 11:10 p.m. gives an exact fit and exits 0.

## Input and output

- Use ISO 8601 timestamps with an explicit UTC offset and whole-second precision for `window_start` and `window_end`.
- Set `rollback_minutes` and `verification_minutes` to positive whole minutes.
- Each task needs a unique `id`, positive whole `minutes`, and an array of predecessor IDs in `depends_on`. Use an empty array for work that can start at the window opening.
- The planner starts each task as soon as its dependencies finish. Overlapping tasks assume independent resources. Add dependencies for any shared crews, equipment, or change freezes that require serialization.
- JSON output includes the UTC timeline, planned finish, rollback deadline, and signed slack in seconds. Zero slack fits exactly. A negative value is a shortfall.

| Exit code | Meaning |
| --- | --- |
| 0 | The change finishes by the rollback deadline |
| 1 | The change finishes after the rollback deadline |
| 2 | Invalid input or dependencies. The error goes to stderr. |

See the [changelog](CHANGELOG.md) and [contributing guide](CONTRIBUTING.md).
