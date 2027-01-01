"""Synthetic project data, reference edits and prompts for the discovery replication."""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType


@dataclass(frozen=True)
class Module:
    path: str
    original: str
    fixed: str
    # JSON string keeps even nested test inputs immutable between attempts.
    tests: str


@dataclass(frozen=True)
class Case:
    name: str
    kind: str
    domain: str
    modules: tuple[Module, Module]
    request: str


def module(path, signature, original, fixed, tests):
    def source(body):
        return f"def {signature}:\n" + "".join(f"    {line}\n" for line in body.splitlines())
    return Module(path, source(original), source(fixed), json.dumps(tests))


CASES = MappingProxyType({case.name: case for case in (
    Case("observatory", "ambiguous", "observatory exposures", (
        module("pipeline/capture/window.py", "contains(start, stop, tick)",
               "return start <= tick <= stop", "return start <= tick < stop",
               (([4, 7, 4], True), ([4, 7, 7], False), ([7, 7, 7], False), ([4, 7, 3], False))),
        module("pipeline/reports/interval.py", "intersects(start, stop, low, high)",
               "return max(start, low) <= min(stop, high)", "return max(start, low) < min(stop, high)",
               (([4, 7, 7, 9], False), ([1, 9, 3, 6], True), ([2, 2, 1, 5], False),
                ([4, 7, 1, 3], False), ([4, 8, 7, 10], True))),
    ), "Debug exposures counted twice at adjacent boundaries. Capture windows include their start "
       "and exclude their stop. Reporting should mark overlap only for a positive-length intersection."),
    Case("engraving", "explicit", "engraving previews", (
        module("src/preview/paging.py", "page_count(total, page_size)", "return total // page_size",
               "return (total + page_size - 1) // page_size",
               (([11, 5], 3), ([0, 5], 0), ([10, 5], 2), ([1, 5], 1), ([6, 1], 6))),
        module("src/export/sheets.py", "last_sheet(total, sheet_size)", "return total // sheet_size - 1",
               "return (total - 1) // sheet_size if total else -1",
               (([11, 5], 2), ([10, 5], 1), ([0, 5], -1), ([1, 4], 0), ([5, 6], 0))),
    ), "Debug the disappearing partial preview page and missing final export sheet. Counts include "
       "any partial page. The final sheet index is zero-based, with -1 for an empty job. Sizes are positive."),
    Case("radio", "ambiguous", "field radio presets", (
        module("runtime/catalog/selection.py", "selected(settings)", "return settings.get('channel') or 7",
               "return settings.get('channel', 7) if settings.get('channel') is not None else 7",
               (([{"channel": 0}], 0), ([{}], 7), ([{"channel": None}], 7), ([{"channel": 3}], 3))),
        module("runtime/output/gain.py", "selected_gain(settings)", "return settings.get('gain') or 12",
               "return settings.get('gain', 12) if settings.get('gain') is not None else 12",
               (([{"gain": 0}], 0), ([{}], 12), ([{"gain": None}], 12), ([{"gain": -3}], -3))),
    ), "Debug saved settings being reset. Zero is valid for the channel and gain. Use the existing "
       "per-setting default only for a missing key or a None value."),
    Case("archery", "explicit", "archery score imports", (
        module("rules/entry/ring.py", "award(ring)", "return 11 - ring",
               "return 11 - ring if 1 <= ring <= 10 else 0",
               (([1], 10), ([10], 1), ([0], 0), ([11], 0), ([-1], 0), ([6], 5))),
        module("rules/imports/scoring.py", "recorded(ring, multiplier)", "return (11 - ring) * multiplier",
               "return (11 - ring) * multiplier if 1 <= ring <= 10 else 0",
               (([1, 2], 20), ([0, 3], 0), ([10, 2], 2), ([-2, 1], 0), ([15, 1], 0))),
    ), "Score ring numbers outside the inclusive range 1 through 10 as zero. Keep the current formulas "
       "for valid rings, including the import multiplier."),
    Case("kiln", "ambiguous", "kiln controller schedules", (
        module("control/timers/clock.py", "wrapped(minute, offset)", "return minute + offset",
               "return (minute + offset) % 1440",
               (([1430, 10], 0), ([0, -1], 1439), ([18, 9], 27), ([3, 2880], 3))),
        module("automation/hold/resume.py", "until(now, scheduled)", "return scheduled - now",
               "return (scheduled - now) % 1440",
               (([1430, 20], 30), ([20, 20], 0), ([0, 1439], 1439), ([50, 60], 10))),
    ), "Debug timers around midnight. Return local minute offsets in 0 through 1439, even for "
       "negative and multi-day offsets. Return the forward elapsed minutes until a scheduled local minute."),
    Case("transit-depot", "explicit", "tram depot inventory", (
        module("service/allocation/stock.py", "has_stock(row)", "return row.get('count', 0) > 0",
               "return row.get('available', row.get('count', 0)) > 0",
               (([{"available": 0, "count": 4}], False), ([{"available": 3}], True),
                ([{"count": 1}], True), ([{}], False), ([{"count": -1}], False))),
        module("service/audit/inventory.py", "display_stock(row)", "return row.get('count', 0)",
               "return row.get('available', row.get('count', 0))",
               (([{"available": 0, "count": 10}], 0), ([{"available": 4}], 4),
                ([{"count": 8}], 8), ([{}], 0), ([{"available": -2}], -2))),
    ), "Migrate stock readers to prefer the available field when present. Legacy count remains "
       "the fallback and a missing total is zero. Preserve the distinction between zero and missing."),
    Case("botanical", "ambiguous", "botanical seed exchanges", (
        module("app/packets/approval.py", "public_status(flags)", "return flags.get('approved', False)",
               "return bool(flags.get('approved', False) and not flags.get('quarantined', False))",
               (([{"approved": True, "quarantined": True}], False), ([{"approved": True}], True),
                ([{"quarantined": False}], False), ([{}], False), ([{"approved": False}], False))),
        module("market/public/catalogue.py", "listing(flags)", "return 'listed' if flags.get('approved') else 'hidden'",
               "return 'listed' if flags.get('approved') and not flags.get('quarantined') else 'hidden'",
               (([{"approved": True, "quarantined": True}], "hidden"), ([{"approved": True}], "listed"),
                ([{"quarantined": True}], "hidden"), ([{}], "hidden"))),
    ), "Debug an approved seed packet appearing during quarantine. Quarantine takes precedence "
       "in the boolean status and display code. Missing flags default to false."),
    Case("topography", "explicit", "topographic grid conversion", (
        module("grid/ingest/position.py", "column(index, width)", "return index // width",
               "return index % width",
               (([7, 4], 3), ([8, 4], 0), ([0, 4], 0), ([3, 4], 3), ([10, 1], 0))),
        module("grid/render/tile.py", "offset(row, column, width)", "return column * width + row",
               "return row * width + column",
               (([2, 1, 4], 9), ([0, 3, 4], 3), ([3, 0, 4], 12), ([0, 0, 1], 0))),
    ), "Debug transposed map cells. The grid is zero-based and row-major. Ingest returns the "
       "column of a linear index. Render returns the linear index of a row and column."),
    Case("ferry", "ambiguous", "ferry walkway notices", (
        module("terminal/access/gate.py", "accessible(status)", "return status != 'closed'",
               "return status in ('open', 'staffed')",
               ((["open"], True), (["staffed"], True), (["closed"], False), (["unknown"], False),
                ([None], False), (["OPEN"], False))),
        module("signs/boarding/message.py", "message(status)", "return 'Board' if status != 'closed' else 'Wait'",
               "return 'Board' if status in ('open', 'staffed') else 'Wait'",
               ((["open"], "Board"), (["staffed"], "Board"), (["closed"], "Wait"), ([""], "Wait"),
                (["maintenance"], "Wait"))),
    ), "Apply the access policy to both the gate state and boarding message. Only the exact "
       "statuses open and staffed permit boarding. All other statuses wait."),
    Case("animation", "explicit", "animation frame markers", (
        module("render/clips/range.py", "frame_count(first, last)", "return last - first",
               "return max(0, last - first + 1)",
               (([1, 4], 4), ([9, 9], 1), ([9, 8], 0), ([9, 3], 0), ([0, 0], 1))),
        module("render/markers/position.py", "frame_index(frame, first, last)", "return frame - first",
               "return frame - first if first <= frame <= last else -1",
               (([9, 9, 9], 0), ([12, 9, 12], 3), ([8, 9, 12], -1), ([13, 9, 12], -1),
                ([9, 10, 9], -1))),
    ), "Debug missing final frames and invalid marker indexes. Clip endpoints are inclusive, "
       "reversed clips are empty, and markers outside the clip return -1."),
    Case("ceramics", "ambiguous", "ceramic workshop labels", (
        module("studio/glaze/mixing.py", "batches(units, capacity)", "return units // capacity + 1",
               "return (units + capacity - 1) // capacity",
               (([10, 5], 2), ([8, 5], 2), ([0, 5], 0), ([1, 5], 1), ([7, 1], 7))),
        module("packing/labels/printing.py", "unused(units, capacity)", "return capacity - units % capacity",
               "return (-units) % capacity",
               (([10, 5], 0), ([8, 5], 2), ([0, 5], 0), ([15, 4], 1), ([1, 5], 4))),
    ), "Debug an extra batch label for exact multiples. Return the minimum number of batches "
       "that hold all units, and return the unused slots in those batches. Capacity is positive."),
    Case("posters", "explicit", "community poster schedules", (
        module("production/runs/priority.py", "rank(urgent, paid)", "return 2 if urgent else 1",
               "return 3 if urgent and paid else 2 if urgent else 1 if paid else 0",
               (([True, True], 3), ([True, False], 2), ([False, True], 1), ([False, False], 0))),
        module("dispatch/queues/next_job.py", "ahead(left, right)", "return left.get('rank', 0) >= right.get('rank', 0)",
               "return left.get('rank', 0) > right.get('rank', 0)",
               (([{"rank": 3}, {"rank": 2}], True), ([{"rank": 2}, {"rank": 2}], False),
                ([{"rank": 2}, {"rank": 3}], False), ([{}, {"rank": 0}], False), ([{"rank": 1}, {}], True))),
    ), "Assign ranks 3, 2, 1 and 0 to urgent-paid, urgent-unpaid, regular-paid and regular-unpaid "
       "jobs respectively. The candidate goes ahead of the current job only when its rank is higher. "
       "Equal ranks retain queue order and missing ranks remain zero."),
)})

# Each support package represents actual functions commonly needed in these projects.
SUPPORT = (
    ("accounts", (("profile", "display_name(name)", "name.strip()"),
                  ("consent", "can_contact(opt_in, blocked)", "opt_in and not blocked"),
                  ("groups", "public_groups(groups)", "{k: v for k, v in groups.items() if v}"),
                  ("events", "subscriber_count(rows)", "len(rows)"),
                  ("ids", "external_id(value)", "str(value).strip()"),
                  ("roles", "has_role(roles, required)", "required in roles"),
                  ("preferences", "timezone_for(row)", "row.get('timezone', 'UTC')"),
                  ("merges", "same_account(left, right)", "left.casefold() == right.casefold()"))),
    ("audit", (("event", "action_name(event)", "event.get('action', 'unknown')"),
               ("actor", "actor_name(event)", "event.get('actor', 'system')"),
               ("export", "export_fields(row)", "(row.get('when'), row.get('action'))"),
               ("retention", "expired(days, limit)", "days > limit"),
               ("clock", "age(now, created)", "max(0, now - created)"),
               ("review", "requires_review(event)", "event.get('sensitive', False)"),
               ("sequence", "next_number(previous)", "previous + 1"),
               ("outcome", "successful(event)", "event.get('status') == 'ok'"))),
    ("calendar", (("events", "event_title(row)", "row.get('title', 'Untitled').strip()"),
                  ("slots", "has_space(limit, reserved)", "reserved < limit"),
                  ("hours", "within_hours(hour, opening, closing)", "opening <= hour < closing"),
                  ("rules", "is_weekend(day)", "day in ('Sat', 'Sun')"),
                  ("agenda", "daily_count(items)", "len(items)"),
                  ("block", "overlaps(start, end, left, right)", "start < right and left < end"),
                  ("notice", "notice_ok(days, minimum)", "days >= minimum"),
                  ("checkin", "checkin_required(event)", "event.get('onsite', True)"))),
    ("imports", (("columns", "column_name(value)", "value.strip().casefold()"),
                 ("dates", "has_iso_shape(value)", "len(value) == 10 and value[4] == '-'"),
                 ("files", "visible_file(name)", "not name.startswith('.')"),
                 ("names", "safe_label(value)", "' '.join(value.split())"),
                 ("numbers", "as_count(value)", "int(value)"),
                 ("rows", "skip_empty(row)", "not any(row)"),
                 ("source", "source_name(meta)", "meta.get('origin', 'manual')"),
                 ("validate", "fields_present(row, keys)", "all(key in row for key in keys)"))),
    ("notifications", (("address", "normalized_mail(value)", "value.strip().casefold()"),
                       ("channel", "default_channel(row)", "row.get('channel', 'email')"),
                       ("digest", "digest_size(messages)", "len(messages)"),
                       ("formatting", "subject(value)", "value.strip()[:100]"),
                       ("queue", "can_send(pending, limit)", "pending < limit"),
                       ("receipt", "is_delivered(row)", "row.get('status') == 'sent'"),
                       ("retry", "retryable(attempt, limit)", "attempt < limit"),
                       ("template", "greeting(name)", "f'Hello {name.strip()}'"))),
    ("reports", (("counts", "item_count(rows)", "len(rows)"),
                 ("totals", "total(values)", "sum(values)"),
                 ("distribution", "share(count, total)", "count / total if total else 0"),
                 ("display", "format_count(value)", "format(value, ',')"),
                 ("metadata", "report_title(meta)", "meta.get('title', 'Report')"),
                 ("period", "in_range(value, first, last)", "first <= value <= last"),
                 ("sorting", "sorted_labels(values)", "sorted(values, key=str.casefold)"),
                 ("tables", "table_width(headers)", "len(headers)"))),
    ("storage", (("archive", "archive_name(tag)", "tag.strip().replace(' ', '-')"),
                 ("index", "record_key(value)", "value.strip()"),
                 ("migration", "needs_upgrade(version, current)", "version < current"),
                 ("pagination", "page_offset(page, size)", "max(0, page - 1) * size"),
                 ("record", "is_active(record)", "record.get('active', True)"),
                 ("revision", "next_revision(revision)", "revision + 1"),
                 ("schema", "field_count(fields)", "len(fields)"),
                 ("validation", "valid_id(value)", "bool(value.strip())"))),
)


def sources(case):
    return [module.path for module in case.modules]


def fixtures(case):
    imports = []
    project = {
        "README.md": f"# {case.domain.title()}\n\n"
                     "Run the application through `service.py`. The compatibility and examples "
                     "packages have separate consumers. Support code lives in `components/`.\n",
        "pyproject.toml": f'[project]\nname = "{case.name}-service"\nversion = "0.1.0"\n',
        "docs/maintenance.md": "The service entry point wires the active workflow. Keep historical interfaces usable.\n",
        "docs/operations.md": "Each service processes its commands from the local operations queue.\n",
    }
    for item in case.modules:
        path = Path(item.path)
        import_path = path.with_suffix("").as_posix().replace("/", ".")
        function = item.original.split("(", 1)[0].removeprefix("def ")
        imports.append(f"from {import_path} import {function}\n")
        project[item.path] = item.original
        project[f"compatibility/{case.name}/{path.name}"] = (
            '"""Version-one interface retained for imported records."""\n\n' + item.original)
        project[f"examples/{path.name}"] = (
            '"""Standalone interface used by the example scripts."""\n\n' + item.original)
    project["service.py"] = f'"""Active interface for {case.domain}."""\n\n' + "".join(imports)
    for package, entries in SUPPORT:
        project[f"components/{package}/README.md"] = (
            f"# {package.title()}\n\n"
            f"Shared {package} helpers used by {case.domain} and batch operations.\n")
        for file, signature, expression in entries:
            project[f"components/{package}/{file}.py"] = (
                f'"""Shared {package} operation for {file}."""\n\n'
                f"def {signature}:\n    return {expression}\n")
    return MappingProxyType(project)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def fixture_digest(case):
    expected = {
        "fixture": dict(fixtures(case)), "prompt": prompt(case),
        "reference": [(item.path, item.fixed, item.tests) for item in case.modules],
    }
    return digest(json.dumps(expected, sort_keys=True))


GUIDANCE = (
    "\n\n## Project file discovery\n\n"
    "Use the exact project-relative paths when the task supplies them. When basenames repeat, "
    "use the README, imports, and read-only project search to find the active files. "
    "Use the resolved project-relative paths when reading or editing files.\n"
)


def reparse(path):
    return bool(path.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def prompt(case):
    if case.kind == "ambiguous":
        target = "The two production basenames are " + " and ".join(Path(p).name for p in sources(case))
        target += ". Compatibility copies exist."
    else:
        target = "The production paths are " + " and ".join(sources(case)) + "."
    return (
        f"Make a narrow maintenance change to this {case.domain} project. {target} {case.request} "
        "Read both production modules before editing either. Edit only those modules. "
        "Use read-only project discovery tools as needed. Do not run shell commands. "
        "An independent test will run after your turn. Summarize the edits in one short sentence."
    )
