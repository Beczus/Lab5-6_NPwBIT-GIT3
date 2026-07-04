import argparse
import json
import sys
from pathlib import Path

import yaml
import xmltodict


SUPPORTED_EXTENSIONS = {".json", ".yml", ".yaml", ".xml"}


def get_format(path: Path) -> str:
    extension = path.suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        allowed = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Nieobsługiwany format pliku: {extension}. Dozwolone formaty: {allowed}")
    return extension


def read_json(path: Path):
    try:
        with path.open("r", encoding="utf-8-sig") as file:
            return json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Błąd składni JSON w pliku {path}: {error}") from error


def write_json(data, path: Path) -> None:
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def read_yaml(path: Path):
    try:
        with path.open("r", encoding="utf-8-sig") as file:
            data = yaml.safe_load(file)
            return {} if data is None else data
    except yaml.YAMLError as error:
        raise ValueError(f"Błąd składni YAML w pliku {path}: {error}") from error


def write_yaml(data, path: Path) -> None:
    with path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(data, file, allow_unicode=True, sort_keys=False)


def read_xml(path: Path):
    try:
        with path.open("r", encoding="utf-8-sig") as file:
            return xmltodict.parse(file.read())
    except Exception as error:
        raise ValueError(f"Błąd składni XML w pliku {path}: {error}") from error


def prepare_xml_root(data):
    if isinstance(data, dict) and len(data) == 1:
        return data
    return {"root": data}


def write_xml(data, path: Path) -> None:
    xml_data = prepare_xml_root(data)
    text = xmltodict.unparse(xml_data, pretty=True)
    with path.open("w", encoding="utf-8") as file:
        file.write(text)


def read_data(path: Path):
    file_format = get_format(path)

    if file_format == ".json":
        return read_json(path)
    if file_format in {".yml", ".yaml"}:
        return read_yaml(path)
    if file_format == ".xml":
        return read_xml(path)

    raise ValueError("Nieznany format wejściowy.")


def write_data(data, path: Path) -> None:
    file_format = get_format(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if file_format == ".json":
        write_json(data, path)
        return
    if file_format in {".yml", ".yaml"}:
        write_yaml(data, path)
        return
    if file_format == ".xml":
        write_xml(data, path)
        return

    raise ValueError("Nieznany format wyjściowy.")


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Konwerter danych między formatami JSON, YAML i XML."
    )
    parser.add_argument("input_file", help="Ścieżka do pliku wejściowego: .json, .yml, .yaml albo .xml")
    parser.add_argument("output_file", help="Ścieżka do pliku wyjściowego: .json, .yml, .yaml albo .xml")
    return parser.parse_args()


def convert(input_file: str, output_file: str) -> None:
    input_path = Path(input_file)
    output_path = Path(output_file)

    if not input_path.exists():
        raise FileNotFoundError(f"Plik wejściowy nie istnieje: {input_path}")

    if not input_path.is_file():
        raise ValueError(f"Ścieżka wejściowa nie jest plikiem: {input_path}")

    if input_path.resolve() == output_path.resolve():
        raise ValueError("Plik wejściowy i wyjściowy nie mogą być tym samym plikiem.")

    get_format(input_path)
    get_format(output_path)

    data = read_data(input_path)
    write_data(data, output_path)


def main() -> int:
    try:
        args = parse_arguments()
        convert(args.input_file, args.output_file)
        print(f"Konwersja zakończona: {args.input_file} -> {args.output_file}")
        return 0
    except Exception as error:
        print(f"BŁĄD: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

