"""No-install, offline command line interface: python3 -m vcsi."""
import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .core import ValidationError, assess, template
from .report import as_json, as_markdown

MAX_INPUT_BYTES = 4 * 1024 * 1024


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValidationError("Duplicate JSON field: " + key)
        result[key] = value
    return result


def invalid_constant(value):
    raise ValidationError("Non-finite JSON number is not allowed: " + value)


def load_input(path):
    if path == "-":
        raw = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
    else:
        with Path(path).open("rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
    if len(raw) > MAX_INPUT_BYTES:
        raise ValidationError("Input exceeds the 4 MiB limit")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object, parse_constant=invalid_constant)


def emit(content, output):
    if output is None or output == "-":
        sys.stdout.write(content)
    else:
        # Deliberately never overwrite an input, prior assessment or existing report.
        with Path(output).open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(content)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="vcsi", description="Offline arithmetic and reporting for supplied VCSI/EPI assessments.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("template", help="Create an unassessed, held input template")
    create.add_argument("--candidate-sha", required=True)
    create.add_argument("--scope-id", default="assessment")
    create.add_argument("--scope-kind", choices=["whole_repository", "change_slice", "calibration_packet"], default="change_slice")
    create.add_argument("--output", "-o")
    report = commands.add_parser("report", help="Validate input and render bounds plus a separate gate recommendation")
    report.add_argument("input", help="UTF-8 JSON file, or - for stdin")
    report.add_argument("--format", choices=["json", "markdown"], default="json")
    report.add_argument("--output", "-o")
    args = parser.parse_args(argv)
    try:
        if args.command == "template":
            content = as_json(template(args.candidate_sha, args.scope_id, args.scope_kind))
        else:
            result = assess(load_input(args.input))
            content = as_json(result) if args.format == "json" else as_markdown(result)
        emit(content, args.output)
        return 0
    except (ValueError, UnicodeError, OSError, RecursionError) as exc:
        print("vcsi: error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
