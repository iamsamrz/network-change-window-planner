"""Schedule a change from dependencies and calculate its rollback cutoff."""

import argparse
from datetime import datetime, timedelta, timezone
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import sys


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("window timestamps must include a UTC offset")
    value = value.removesuffix("Z") + "+00:00" if value.endswith("Z") else value
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("window timestamps must include a UTC offset")
    utc = parsed.astimezone(timezone.utc)
    if utc.microsecond:
        raise ValueError("window timestamps must use whole seconds")
    return utc


def minutes(value):
    if type(value) is not int or value <= 0:
        raise ValueError("durations must be positive whole minutes")
    return timedelta(minutes=value)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def plan_window(plan):
    start = timestamp(plan["window_start"])
    end = timestamp(plan["window_end"])
    if start >= end:
        raise ValueError("window_end must follow window_start")
    rollback = minutes(plan["rollback_minutes"]) + minutes(plan["verification_minutes"])
    deadline = end - rollback
    tasks = plan["tasks"]
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("tasks must be a nonempty list")

    graph, durations = {}, {}
    for task in tasks:
        name = task["id"]
        if not isinstance(name, str) or not name.strip() or name in graph:
            raise ValueError("task IDs must be unique nonblank strings")
        dependencies = task["depends_on"]
        if not isinstance(dependencies, list) or any(not isinstance(dep, str) for dep in dependencies):
            raise ValueError(f"depends_on must list task IDs for {name}")
        graph[name] = dependencies
        durations[name] = minutes(task["minutes"])

    unknown = sorted({dep for deps in graph.values() for dep in deps} - graph.keys())
    if unknown:
        raise ValueError("unknown dependencies: " + ", ".join(unknown))

    finishes, rows = {}, []
    for name in TopologicalSorter(graph).static_order():
        begins = max((finishes[dep] for dep in graph[name]), default=start)
        finishes[name] = begins + durations[name]
        rows.append({"id": name, "start": begins.isoformat(), "finish": finishes[name].isoformat()})
    completion = max(finishes.values())
    slack = int((deadline - completion).total_seconds())
    return {
        "status": "fits" if slack >= 0 else "insufficient_rollback_time",
        "rollback_deadline": deadline.isoformat(),
        "planned_finish": completion.isoformat(),
        "rollback_slack_seconds": slack,
        "timeline": sorted(rows, key=lambda row: (row["start"], row["id"])),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args(argv)
    try:
        report = plan_window(json.loads(args.plan.read_text(encoding="utf-8"), object_pairs_hook=unique_keys))
    except CycleError:
        print("Invalid plan: task dependencies contain a cycle", file=sys.stderr)
        return 2
    except (KeyError, TypeError, ValueError, OSError, OverflowError, RecursionError) as exc:
        print(f"Invalid plan: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(report["status"] != "fits")


if __name__ == "__main__":
    sys.exit(main())
