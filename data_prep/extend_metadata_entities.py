import argparse
import csv
import json
from pathlib import Path


def labeled_folder_variants(data_dir: Path, part: str) -> tuple[Path, ...]:
    labeled_dir = data_dir / "labeled"
    return (
        labeled_dir / f"part{part}",
        labeled_dir / f"part_{part}",
    )


def find_labeled_file(data_dir: Path, part: str, file_name: str) -> Path | None:
    if not file_name:
        return None

    for folder in labeled_folder_variants(data_dir, part):
        path = folder / file_name
        if path.is_file():
            return path
    return None


def iter_entity_items(data: object):
    if isinstance(data, dict):
        if isinstance(data.get("annotations"), list):
            for annotation in data["annotations"]:
                if isinstance(annotation, dict):
                    yield from iter_entity_items(annotation)
        if isinstance(data.get("result"), list):
            yield from data["result"]
        return

    if isinstance(data, list):
        for task in data:
            if isinstance(task, dict):
                yield from iter_entity_items(task)


def count_entities(path: Path) -> int:
    with path.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    count = 0
    for item in iter_entity_items(data):
        if not isinstance(item, dict):
            continue
        if item.get("type") not in (None, "labels"):
            continue
        value = item.get("value")
        if isinstance(value, dict) and isinstance(value.get("labels"), list):
            count += 1
    return count


def read_count(path: Path | None) -> tuple[int, bool]:
    if path is None or not path.is_file():
        return 0, False
    return count_entities(path), True


ENTITY_LABEL_COLUMNS = (
    "ART_KEY",
    "ART_VAL",
    "PAR_KEY",
    "PAR_VAL",
    "UST_KEY",
    "UST_VAL",
    "PKT_KEY",
    "PKT_VAL",
    "LIT_KEY",
    "LIT_VAL",
    "TIR_KEY",
    "TIR_VAL",
    "PODW_TIR_KEY",
    "PODW_TIR_VAL",
    "ZDA_KEY",
    "ZDA_VAL",
    "PUB_KEY",
    "PUB_VAL",
)


def count_labels(path: Path) -> dict[str, int]:
    counts = {label: 0 for label in ENTITY_LABEL_COLUMNS}
    with path.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    for item in iter_entity_items(data):
        if not isinstance(item, dict):
            continue
        value = item.get("value")
        if not isinstance(value, dict):
            continue
        labels = value.get("labels")
        if not isinstance(labels, list):
            continue
        for label in labels:
            if label in counts:
                counts[label] += 1
    return counts


def parse_args() -> argparse.Namespace:
    project_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Add Label Studio entity counts to metadata_regex.csv."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=project_root / "data" / "processed" / "metadata_regex.csv",
        help="Source metadata CSV.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output CSV (default: update the input file in place).",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=project_root / "data",
        help="Data directory containing labeled/.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = args.input.resolve()
    output_path = (args.output or args.input).resolve()
    data_dir = args.data_dir.resolve()

    with input_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError(f"No columns found in {input_path}")

        fieldnames = list(reader.fieldnames)
        for column in ("entities_label_studio", "entities_verify"):
            if column not in fieldnames:
                fieldnames.append(column)
        for column in ENTITY_LABEL_COLUMNS:
            if column not in fieldnames:
                fieldnames.append(column)
        rows = list(reader)

    missing_label_studio = []
    missing_verified = []

    for row in rows:
        part = str(row.get("part", "")).strip()
        label_name = str(row.get("file_name_label_studio", "")).strip()

        if not label_name:
            row["entities_label_studio"] = ""
            row["entities_verify"] = ""
            for column in ENTITY_LABEL_COLUMNS:
                row[column] = ""
            continue

        label_path = find_labeled_file(data_dir, part, label_name)
        label_count, label_exists = read_count(label_path)
        row["entities_label_studio"] = label_count if label_exists else ""
        if not label_exists:
            missing_label_studio.append((part, label_name))

        verified_path = None
        for folder in labeled_folder_variants(data_dir, part):
            candidate = folder / "after_check" / label_name
            if candidate.is_file():
                verified_path = candidate
                break
        verified_count, verified_exists = read_count(verified_path)
        row["entities_verify"] = verified_count if verified_exists else ""
        if not verified_exists:
            missing_verified.append((part, label_name))

        label_source_path = verified_path if verified_exists else label_path
        if label_source_path is not None:
            label_counts = count_labels(label_source_path)
        else:
            label_counts = {label: 0 for label in ENTITY_LABEL_COLUMNS}
        for column, count in label_counts.items():
            row[column] = count

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    print(f"Updated: {output_path}")
    print(f"Rows processed: {len(rows)}")
    print(f"Missing Label Studio files: {len(missing_label_studio)}")
    print(f"Missing after_check files: {len(missing_verified)}")


if __name__ == "__main__":
    main()
