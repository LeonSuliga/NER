import argparse
import csv
import json
from pathlib import Path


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


def iter_entity_items(data: object):
    if isinstance(data, dict):
        predictions = data.get("predictions")
        if isinstance(predictions, list):
            for prediction in predictions:
                if isinstance(prediction, dict):
                    yield from iter_entity_items(prediction)

        result = data.get("result")
        if isinstance(result, list):
            for item in result:
                if isinstance(item, dict):
                    yield item

        annotations = data.get("annotations")
        if isinstance(annotations, list):
            for annotation in annotations:
                if isinstance(annotation, dict):
                    yield from iter_entity_items(annotation)
        return

    if isinstance(data, list):
        for item in data:
            yield from iter_entity_items(item)


def analyze_json(path: Path) -> tuple[int, dict[str, int]]:
    with path.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    label_counts = {label: 0 for label in ENTITY_LABEL_COLUMNS}
    entity_count = 0

    for item in iter_entity_items(data):
        if item.get("type") not in (None, "labels"):
            continue
        value = item.get("value")
        if not isinstance(value, dict):
            continue
        labels = value.get("labels")
        if not isinstance(labels, list):
            continue

        entity_count += 1
        for label in labels:
            if label in label_counts:
                label_counts[label] += 1

    return entity_count, label_counts


def parse_args() -> argparse.Namespace:
    project_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Export entity counts from processed JSON files."
    )
    parser.add_argument(
        "--metadata",
        type=Path,
        default=project_root / "data" / "processed" / "metadata_regex.csv",
        help="Metadata CSV used to keep the exported record set unique.",
    )
    parser.add_argument(
        "--json-dir",
        type=Path,
        default=project_root / "data" / "processed" / "json",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=project_root / "data" / "processed" / "metadata_regex_json.csv",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    json_dir = args.json_dir.resolve()
    output_path = args.output.resolve()
    metadata_path = args.metadata.resolve()

    with metadata_path.open("r", encoding="utf-8-sig", newline="") as file:
        metadata_rows = list(csv.DictReader(file))

    rows = []
    missing_json = []
    for metadata_row in metadata_rows:
        part = str(metadata_row["part"]).strip()
        file_name_txt = str(metadata_row["file_name"]).strip()
        if not file_name_txt:
            continue

        json_name = Path(file_name_txt).with_suffix(".json").name
        json_path = json_dir / f"part_{part}" / json_name
        if not json_path.is_file():
            json_path = json_dir / f"part{part}" / json_name

        if not json_path.is_file():
            missing_json.append((part, json_name))
            continue

        entity_count, label_counts = analyze_json(json_path)
        row = {
            "part": part,
            "file_name": file_name_txt,
            "number_of_entities": entity_count,
        }
        row.update(label_counts)
        rows.append(row)

    fieldnames = [
        "part",
        "file_name",
        "number_of_entities",
        *ENTITY_LABEL_COLUMNS,
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    print(f"Exported: {output_path}")
    print(f"Rows processed: {len(rows)}")
    print(f"Missing JSON files: {len(missing_json)}")


if __name__ == "__main__":
    main()
