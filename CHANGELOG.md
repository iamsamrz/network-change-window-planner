# Changelog

## Unreleased

## [v1.0.0](https://github.com/iamsamrz/network-change-window-planner/releases/tag/v1.0.0)

- Calculate earliest task start and finish times from a dependency graph.
- Report the latest rollback start and any shortfall after reserving rollback and verification time.
- Reject invalid inputs, unknown dependencies, and dependency cycles.
- Include a fictional two-site switch uplink migration.

### Quick example

```sh
python3 planner.py examples/two-site.json
```

The two site migrations run in parallel. Joint validation finishes at 10:45 p.m. local time, 10 minutes after the 10:35 p.m. rollback cutoff, so the CLI exits 1.
