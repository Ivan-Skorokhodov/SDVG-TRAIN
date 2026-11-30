"""Offline integrity checks, not an authority or qualification verdict."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

GATES = {f"Q{i:02}" for i in range(1, 11)} | {f"H{i:02}" for i in range(1, 9)}
STATUSES = {"PASS", "FAIL", "UNKNOWN", "PENDING"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unique_object(items):
    result = {}
    for key, value in items:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def verify_manifest(packet):
    require(packet.is_dir() and not packet.is_symlink(), "Invalid packet root")
    files = set()
    for path in packet.rglob("*"):
        require(not path.is_symlink(), f"Symlink forbidden: {path}")
        require(path.is_file() or path.is_dir(), f"Nonregular entry: {path}")
        if path.is_file():
            files.add(path.relative_to(packet).as_posix())
    require("SHA256SUMS" in files, "Missing SHA256SUMS")
    entries = {}
    for line in (packet / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", line)
        require(match is not None, "Malformed or unsupported manifest entry")
        expected, raw = match.groups()
        if raw.startswith("./"):
            raw = raw[2:]
        path = PurePosixPath(raw)
        require(not path.is_absolute() and raw == path.as_posix() and
                ".." not in path.parts and "\\" not in raw and raw != "SHA256SUMS",
                f"Unsafe manifest path: {raw}")
        require(raw not in entries, f"Duplicate manifest entry: {raw}")
        entries[raw] = expected
    require(set(entries) == files - {"SHA256SUMS"},
            f"Manifest coverage mismatch: missing={sorted(files - {'SHA256SUMS'} - set(entries))}, "
            f"extra={sorted(set(entries) - files)}")
    require("owner-handoff.json" in entries, "Handoff is not covered")
    for name, expected in entries.items():
        require(digest(packet / name) == expected, f"Digest mismatch: {name}")
    return len(entries)


def verify_status(local, handoff, source):
    require(isinstance(local, dict) and isinstance(handoff, dict), "Expected JSON objects")
    fields = {k: v for k, v in handoff.items() if k != "gates"}
    require(json.dumps(local, sort_keys=True) == json.dumps(fields, sort_keys=True),
            "Qualification status differs from owner handoff")
    for field in ("commit", "tree"):
        require(handoff[f"upstream_{field}"] == source[field], f"Source {field} mismatch")
    rows = handoff["gates"]
    require(isinstance(rows, list) and len(rows) == len(GATES), "Expected 18 gate rows")
    gates = {}
    for row in rows:
        require(isinstance(row, dict), "Invalid gate record")
        key, status = row["gate_id"], row["status"]
        require(key in GATES and key not in gates, f"Unknown or duplicate gate: {key}")
        require(status in STATUSES, f"Invalid gate status: {key}: {status}")
        gates[key] = status
    require(set(gates) == GATES, "Missing gate")
    require(local["stage"] == "QUALIFICATION", "Not a qualification packet")
    for key in ("ready_for_ab", "main_ab_authorized", "production_trust"):
        require(local[key] is False, f"Qualification cannot grant {key}")
    return gates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("local", type=Path)
    parser.add_argument("packet", type=Path)
    parser.add_argument("source_pin")
    args = parser.parse_args()
    try:
        count = verify_manifest(args.packet)
        local = read_json(args.local)
        handoff = read_json(args.packet / "owner-handoff.json")
        source = dict(line.split("=", 1) for line in args.source_pin.splitlines())
        gates = verify_status(local, handoff, source)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Packet rejected: {error}\n")
    print(json.dumps({"packet_integrity": "PASS", "manifest_files": count,
                      "qualification": local["qualification"], "baseline_repro": local["baseline_repro"],
                      "reported_review_gates": {k: gates[k] for k in ("Q10", "H08")},
                      "ready_for_ab": False, "authority_verified": False,
                      "gate_evidence_independently_verified": False}, indent=2))


if __name__ == "__main__":
    main()
