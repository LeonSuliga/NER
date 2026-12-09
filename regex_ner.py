import csv
import re
import json
from pathlib import Path

metadata_regex_file = Path("data/processed/metadata_regex.csv")

# Article references
ART_PATTERN = re.compile(
    r'art\.\s*'
    r'\d+(?:\.\d+)*[a-z]*'
    r'(?:\s*(?:,|i|oraz|-|–)\s*'
    r'\d+(?:\.\d+)*[a-z]*)*',
    re.IGNORECASE
)

# Paragraph references
PAR_PATTERN = re.compile(
    r'§\s*\d+[a-z]*'
    r'(?:\s*(?:,|i|oraz|-|–)\s*\d+[a-z]*)*',
    re.IGNORECASE
)

# Subsection references
UST_PATTERN = re.compile(
    r'\bust\.\s*'
    r'\d+[a-z]*'
    r'(?:\s*(?:,|i|oraz|lub|albo|-|–)\s*\d+[a-z]*)*',
    re.IGNORECASE
)

# Point references
PKT_PATTERN = re.compile(
    r'\bpkt\.?\s*\d+[a-z]*'
    r'(?:\s*(?:,|i|oraz|-|–)\s*\d+[a-z]*)*',
    re.IGNORECASE
)

# Letter references
LIT_PATTERN = re.compile(
    r'\blit\.\s*[a-z]+'
    r'(?:\s*(?:,|i|oraz|-|–)\s*[a-z]+)*',
    re.IGNORECASE
)

ORDINALS = (
    r'pierwszym|pierwszego|pierwsze|pierwszy|'
    r'drugiego|drugie|drugim|drugi|'
    r'trzeciego|trzecim|trzecie|trzeci|'
    r'czwartym|czwartego|czwarte|czwarty|'
    r'piątym|piątego|piąte|piąty|'
    r'szóstym|szóstego|szóste|szósty|'
    r'siódmym|siódmego|siódme|siódmy|'
    r'ósmym|ósmego|ósme|ósmy|'
    r'dziewiątym|dziewiątego|dziewiąte|dziewiąty|'
    r'dziesiątym|dziesiątego|dziesiąte|dziesiąty'
)

# TIRET
TIR_PATTERN = re.compile(
    rf'\btiret\s+(?:{ORDINALS})'
    rf'(?:\s*(?:,|i|oraz)\s*(?:{ORDINALS}))*',   
    re.IGNORECASE
)

# PODWÓJNY TIRET
PODW_TIR_PATTERN = re.compile(
    rf'\bpodwójne\s+tiret\s+(?:{ORDINALS})'
    rf'(?:\s*(?:,|i|oraz)\s*(?:{ORDINALS}))*',
    re.IGNORECASE
)

# ZDANIE
ZDA_PATTERN = re.compile(
    rf'\b(?:zdanie|zdania|zdaniu|zdaniem)\s+'
    rf'(?:{ORDINALS})'
    rf'(?:\s*(?:,|i|oraz)\s*(?:{ORDINALS}))*',
    re.IGNORECASE
)

# PUBLIKATORY 

# DZIENNIK USTAW 
DU_PATTERN = re.compile(
    r'\bDz\.\s*U\.'
    r'(?:\s+z\s+\d{4}\s+r\.)?'
    r'\s+poz\.\s*\d+'
    r'(?:\s*(?:,|i|oraz)\s*\d+)*'
    r'(?:'
        r'\s*(?:,|i|oraz)?\s*'
        r'z\s+\d{4}\s+r\.'
        r'\s+poz\.\s*\d+'
        r'(?:\s*(?:,|i|oraz)\s*\d+)*'
    r')*',
    re.IGNORECASE
)

# MONITOR POLSKI
MP_PATTERN = re.compile(
    r'\bM\.\s*P\.'
    r'(?:\s+z\s+\d{4}\s+r\.)?'
    r'\s+poz\.\s*\d+'
    r'(?:\s*(?:,|i|oraz)\s*\d+)*'
    r'(?:'
        r'\s*(?:,|i|oraz)?\s*'
        r'z\s+\d{4}\s+r\.'
        r'\s+poz\.\s*\d+'
        r'(?:\s*(?:,|i|oraz)\s*\d+)*'
    r')*',
    re.IGNORECASE
)

SERIES_PATTERN = r'(?:C|L|S|CI|CA|CE|LI)'

# DZIENNIK URZĘDOWY UE
DUE_PATTERN = re.compile(
    rf'\bDz\.\s*Urz\.\s*UE\s+'
    rf'{SERIES_PATTERN}\s+\d+'
    rf'\s+z\s+\d{2}\.\d{2}\.\d{4}'
    rf',\s*str\.\s*\d+',
    re.IGNORECASE
)

# DZIENNIK URZĘDOWY WE
DWE_PATTERN = re.compile(
    rf'\bDz\.\s*Urz\.\s*WE\s+'
    rf'{SERIES_PATTERN}\s+\d+'
    rf'\s+z\s+\d{2}\.\d{2}\.\d{4}'
    rf',\s*str\.\s*\d+',
    re.IGNORECASE
)

# DZIENNIK URZĘDOWY UE Polskie wydanie specjalne
DUE_PL_PATTERN = re.compile(
    r'\bDz\.\s*Urz\.\s*UE\s+'
    r'Polskie\s+wydanie\s+specjalne\b',
    re.IGNORECASE
)

# MONITOR SĄDOWY GOSPODARCZY
MSG_PATTERN = re.compile(
    r'\bM\.\s*S\.\s*G\.',
    re.IGNORECASE
)

# DZIENNIK URZĘDOWY MINISTRA
MIN_PATTERN = re.compile(
    r'\bDz\.\s*Urz\.\s*Min\.',
    re.IGNORECASE
)

#DZIENNIK URZĘDOWY URZĘDÓw CENTRALNYCH
DUC_PATTERN = re.compile(
    r'\bDz\.\s*Urz\.(?!\s*(?:UE\b|WE\b|Min\.|Woj\.))',
    re.IGNORECASE
)

WOJEWODZTWO_PATTERN = (
    r'Dol\.?|Dolnośląskiego|'
    r'Kuj\.?|Kujawsko-Pomorskiego|'
    r'Lubel\.?|Lubelskiego|'
    r'Lubus\.?|Lubuskiego|'
    r'Łódz\.?|Łódzkiego|'
    r'Mał\.?|Małopolskiego|'
    r'Maz\.?|Mazowieckiego|'
    r'Opol\.?|Opolskiego|'
    r'Podk\.?|Podkarpackiego|'
    r'Podl\.?|Podlaskiego|'
    r'Pom\.?|Pomorskiego|'
    r'Śląsk\.?|Śląskiego|'
    r'Święt\.?|Świętokrzyskiego|'
    r'War\.?|Warmińsko-Mazurskiego|'
    r'Wiel\.?|Wielkopolskiego|'
    r'Zach\.?|Zachodniopomorskiego|'
)

# WOJEWÓDZKI DZIENNIK URZĘDOWY
WDU_PATTERN = re.compile(
    rf'\bDz\.\s*Urz\.\s*Woj\.\s+(?:{WOJEWODZTWO_PATTERN})',
    re.IGNORECASE
)

def add_entity(entities, start, end, text, label):
    """Append one Label Studio-compatible entity annotation."""
    entities.append(
        {
            "from_name": "label",
            "to_name": "text",
            "type": "labels",
            "value": {
                "start": start,
                "end": end,
                "text": text,
                "labels": [label]
            }
        }
    )


def process_reference(
    text,
    match,
    reference_type,
    key_pattern,
    value_pattern
):
    """Create separate annotations for a reference key and its values."""
    entities = []

    reference_text = match.group()
    reference_start = match.start()

    key_match = key_pattern.search(reference_text)

    if not key_match:
        return entities

    key_start = reference_start + key_match.start()
    key_end = reference_start + key_match.end()

    add_entity(
        entities,
        key_start,
        key_end,
        text[key_start:key_end],
        f"{reference_type}_KEY"
    )

    value_start = key_match.end()

    for value_match in value_pattern.finditer(
        reference_text,
        value_start
    ):
        start = reference_start + value_match.start()
        end = reference_start + value_match.end()

        add_entity(
            entities,
            start,
            end,
            text[start:end],
            f"{reference_type}_VAL"
        )

    return entities


def process_du_mp_publication(text, match):
    """Annotate the publication key and every position number it contains."""
    entities = []

    publication_text = match.group()
    publication_start = match.start()

    part_pattern = re.compile(
        r'(?:'
            r'\bDz\.\s*U\.'
            r'(?:\s+z\s+\d{4}\s+r\.)?'
            r'\s+poz\.'
        r'|'
            r'\bM\.\s*P\.'
            r'(?:\s+z\s+\d{4}\s+r\.)?'
            r'\s+poz\.'
        r'|'
            r'\bz\s+\d{4}\s+r\.'
            r'\s+poz\.'
        r')'
        r'\s*\d+'
        r'(?:\s*(?:,|i|oraz)\s*\d+)*',
        re.IGNORECASE
    )

    for part_match in part_pattern.finditer(
        publication_text
    ):

        part_text = part_match.group()

        part_start = (
            publication_start +
            part_match.start()
        )

        key_pattern = re.compile(
            r'(?:'
                r'\bDz\.\s*U\.'
                r'(?:\s+z\s+\d{4}\s+r\.)?'
                r'\s+poz\.'
            r'|'
                r'\bM\.\s*P\.'
                r'(?:\s+z\s+\d{4}\s+r\.)?'
                r'\s+poz\.'
            r'|'
                r'\bz\s+\d{4}\s+r\.'
                r'\s+poz\.'
            r')',
            re.IGNORECASE
        )

        key_match = key_pattern.search(part_text)

        if not key_match:
            continue

        key_start = part_start + key_match.start()
        key_end = part_start + key_match.end()

        add_entity(
            entities,
            key_start,
            key_end,
            text[key_start:key_end],
            "PUB_KEY"
        )

        value_pattern = re.compile(r'\d+')

        value_start = key_match.end()

        for value_match in value_pattern.finditer(
            part_text,
            value_start
        ):
            start = part_start + value_match.start()
            end = part_start + value_match.end()

            add_entity(
                entities,
                start,
                end,
                text[start:end],
                "PUB_VAL"
            )

    return entities

def process_eu_publication(text, match):

    entities = []

    publication_text = match.group()
    publication_start = match.start()

    key_pattern = re.compile(
        r'\bDz\.\s*Urz\.\s*(?:UE|WE)\s+[LCA]',
        re.IGNORECASE
    )

    key_match = key_pattern.search(
        publication_text
    )

    if not key_match:
        return entities

    key_start = (
        publication_start +
        key_match.start()
    )

    key_end = (
        publication_start +
        key_match.end()
    )

    add_entity(
        entities,
        key_start,
        key_end,
        text[key_start:key_end],
        "PUB_KEY"
    )

    value_pattern = re.compile(
        r'(?<=[LCA]\s)\d+'
    )


    for value_match in value_pattern.finditer(
        publication_text
    ):

        start = (
            publication_start +
            value_match.start()
        )

        end = (
            publication_start +
            value_match.end()
        )

        add_entity(
            entities,
            start,
            end,
            text[start:end],
            "PUB_VAL"
        )

    return entities

def process_due_pl_publication(text, match):
    
    entities = []

    publication_text = match.group()
    publication_start = match.start()

    key_pattern = re.compile(
        r'\bDz\.\s*Urz\.\s*UE\s+Polskie\s+wydanie\s+specjalne\b',
        re.IGNORECASE
    )

    key_match = key_pattern.search(
        publication_text
    )

    if not key_match:
        return entities

    key_start = (
        publication_start +
        key_match.start()
    )

    key_end = (
        publication_start +
        key_match.end()
    )

    add_entity(
        entities,
        key_start,
        key_end,
        text[key_start:key_end],
        "PUB_KEY"
    )

    return entities

def process_msg_publication(text, match):
    entities = []

    publication_text = match.group()
    publication_start = match.start()

    key_pattern = re.compile(
        r'\bM\.\s*S\.\s*G\.',
        re.IGNORECASE
    )

    key_match = key_pattern.search(
        publication_text
    )

    if not key_match:
        return entities

    key_start = (
        publication_start +
        key_match.start()
    )

    key_end = (
        publication_start +
        key_match.end()
    )

    add_entity(
        entities,
        key_start,
        key_end,
        text[key_start:key_end],
        "PUB_KEY"
    )

    return entities

def process_min_publication(text, match):
    entities = []

    publication_text = match.group()
    publication_start = match.start()

    key_pattern = re.compile(
        r'\bDz\.\s*Urz\.\s*Min\.',
        re.IGNORECASE
    )

    key_match = key_pattern.search(
        publication_text
    )

    if not key_match:
        return entities

    key_start = (
        publication_start +
        key_match.start()
    )

    key_end = (
        publication_start +
        key_match.end()
    )

    add_entity(
        entities,
        key_start,
        key_end,
        text[key_start:key_end],
        "PUB_KEY"
    )

    return entities

def process_duc_publication(text, match):
    entities = []

    publication_text = match.group()
    publication_start = match.start()

    key_pattern = re.compile(
        r'\bDz\.\s*Urz\.',
        re.IGNORECASE
    )

    key_match = key_pattern.search(
        publication_text
    )

    if not key_match:
        return entities

    key_start = (
        publication_start +
        key_match.start()
    )

    key_end = (
        publication_start +
        key_match.end()
    )

    add_entity(
        entities,
        key_start,
        key_end,
        text[key_start:key_end],
        "PUB_KEY"
    )

    return entities

def process_wdu_publication(text, match):
    entities = []

    publication_text = match.group()
    publication_start = match.start()

    key_pattern = re.compile(
        rf'\bDz\.\s*Urz\.\s*Woj\.\s+(?:{WOJEWODZTWO_PATTERN})',
        re.IGNORECASE
    )

    key_match = key_pattern.search(
        publication_text
    )

    if not key_match:
        return entities

    key_start = (
        publication_start +
        key_match.start()
    )

    key_end = (
        publication_start +
        key_match.end()
    )

    add_entity(
        entities,
        key_start,
        key_end,
        text[key_start:key_end],
        "PUB_KEY"
    )

    return entities


def find_references(text):
    """Find all supported legal references and return sorted annotations."""

    entities = []

    for match in DU_PATTERN.finditer(text):

        entities.extend(
            process_du_mp_publication(
                text,
                match
            )
        )

    for match in MP_PATTERN.finditer(text):
    
        entities.extend(
            process_du_mp_publication(
                text,
                match
            )
        )

    for match in DUE_PATTERN.finditer(text):
    
        entities.extend(
            process_eu_publication(
                text,
                match
            )
        )

    for match in DWE_PATTERN.finditer(text):
    
        entities.extend(
            process_eu_publication(
                text,
                match
            )
        )

    for match in DUE_PL_PATTERN.finditer(text):
        entities.extend(
            process_due_pl_publication(
                text,
                match
            )
        )

    for match in MSG_PATTERN.finditer(text):
        entities.extend(
            process_msg_publication(
                text,
                match
            )
        )

    for match in MIN_PATTERN.finditer(text):
        entities.extend(
            process_min_publication(
                text,
                match
            )
        )

    for match in DUC_PATTERN.finditer(text):
        entities.extend(
            process_duc_publication(
                text,
                match
            )
        )

    for match in WDU_PATTERN.finditer(text):
        entities.extend(
            process_wdu_publication(
                text,
                match
            )
        )

    # Process each reference family with its corresponding key and value pattern.
    # ART
    for match in ART_PATTERN.finditer(text):

        entities.extend(
            process_reference(
                text,
                match,
                "ART",
                re.compile(
                    r'\bart\.',
                    re.IGNORECASE
                ),
                re.compile(
                    r'\d+(?:\.\d+)*[a-z]*',
                    re.IGNORECASE
                )
            )
        )

    # PAR
    for match in PAR_PATTERN.finditer(text):

        entities.extend(
            process_reference(
                text,
                match,
                "PAR",
                re.compile(r'§'),
                re.compile(
                    r'\d+[a-z]*',
                    re.IGNORECASE
                )
            )
        )

    # UST
    for match in UST_PATTERN.finditer(text):

        entities.extend(
            process_reference(
                text,
                match,
                "UST",
                re.compile(
                    r'\bust\.',
                    re.IGNORECASE
                ),
                re.compile(
                    r'\d+[a-z]*',
                    re.IGNORECASE
                )
            )
        )

    # PKT
    for match in PKT_PATTERN.finditer(text):

        entities.extend(
            process_reference(
                text,
                match,
                "PKT",
                re.compile(
                    r'\bpkt\.?',
                    re.IGNORECASE
                ),
                re.compile(
                    r'\d+[a-z]*',
                    re.IGNORECASE
                )
            )
        )

    # LIT
    for match in LIT_PATTERN.finditer(text):

        entities.extend(
            process_reference(
                text,
                match,
                "LIT",
                re.compile(
                    r'\blit\.',
                    re.IGNORECASE
                ),
                re.compile(
                    r'[a-z]+',
                    re.IGNORECASE
                )
            )
        )

    # TIRET
    for match in TIR_PATTERN.finditer(text):

        entities.extend(
            process_reference(
                text,
                match,
                "TIR",
                re.compile(
                    r'\btiret',
                    re.IGNORECASE
                ),
                re.compile(
                    rf'(?:{ORDINALS})',
                    re.IGNORECASE
                )
            )
        )

    # PODWÓJNY TIRET
    for match in PODW_TIR_PATTERN.finditer(text):

        entities.extend(
            process_reference(
                text,
                match,
                "PODW_TIR",
                re.compile(
                    r'\bpodwójne\s+tiret',
                    re.IGNORECASE
                ),
                re.compile(
                    rf'(?:{ORDINALS})',
                    re.IGNORECASE
                )
            )
        )

    # ZDANIE
    for match in ZDA_PATTERN.finditer(text):

        entities.extend(
            process_reference(
                text,
                match,
                "ZDA",
                re.compile(
                    r'\b(?:zdanie|zdania|zdaniu|zdaniem)',
                    re.IGNORECASE
                ),
                re.compile(
                    rf'(?:{ORDINALS})',
                    re.IGNORECASE
                )
            )
        )

    entities.sort(
        key=lambda x: (
            x["value"]["start"],
            x["value"]["end"]
        )
    )

    return entities


def save_to_json(text, entities, output_path):
    """Write source text and annotations in the expected JSON format."""

    data = {
        "data": {
            "text": text
        },
        "predictions": [
            {
                "model_version": "regex-1.0",
                "result": entities
            }
        ]
    }

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )


def main():
    """Annotate every processed TXT file and save one JSON file per document."""
    part = 10
    input_dir = Path(f"data/processed/txt/part_{part}")
    output_dir = Path(f"data/processed/json/part_{part}")

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    files = list(
        input_dir.glob("*.txt")
    )
    if not files:
        print("Nie znaleziono plików TXT.")
        return

    for file_path in files:

        print(
            f"\nPrzetwarzanie: {file_path.name}"
        )

        text = file_path.read_text(
            encoding="utf-8"
        )

        entities = find_references(text)

        output_path = (
            output_dir /
            f"{file_path.stem}.json"
        )

        save_to_json(
            text,
            entities,
            output_path
        )

        file_exists = metadata_regex_file.exists()
        with open(
            metadata_regex_file,
            "a",
            newline="",
            encoding="utf-8"
        ) as f:
            fieldnames = [
                "part",
                "file_name",
                "number_of_entities"
            ]

            writer = csv.DictWriter(
                f,
                fieldnames=fieldnames
            )

            if not file_exists:
                writer.writeheader()
                file_exists = True

            writer.writerow({
                "part": part,
                "file_name": file_path.name,
                "number_of_entities": len(entities)
            })

        print(
            f"  znaleziono: {len(entities)} encji"
        )

        print(
            f"  zapisano: {output_path}"
        )

if __name__ == "__main__":
    main()