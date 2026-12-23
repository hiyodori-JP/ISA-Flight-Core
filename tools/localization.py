"""Build Enfusion runtime catalogs from the editable language tables."""

import argparse
from functools import lru_cache
import json
from pathlib import Path
import re

CORE = Path(__file__).resolve().parents[1]
PROJECTS = (CORE, *(CORE.parent / name for name in ("F-14B", "F-15E", "F-16C")))
LANGUAGES = ("en_us", "ja_jp")
QUOTED = r'"(?:[^"\\]|\\.)*"'
ITEM = re.compile(r'^  CustomStringTableItem "[^"]+" \{\n(.*?)^  \}', re.M | re.S)
FIELD = re.compile(rf'^([ \t]+)(Name|Description|m_sName|m_sLabel|m_sPlaces|m_sCaption|m_sDescription|m_sGameMode) ({QUOTED})$', re.M)


def table_path(project):
    return next((project / "Language").glob("ISA_*_Strings.st"), None)


def read_table(path):
    rows = {}
    for item in ITEM.findall(path.read_text(encoding="utf-8-sig")):
        values = {name: json.loads(value) for name, value in re.findall(rf'^   (\w+) ({QUOTED})$', item, re.M)}
        key = values["Id"]
        if key in rows:
            raise ValueError(f"Duplicate string ID: {key}")
        rows[key] = tuple(values[f"Target_{language}"] for language in LANGUAGES)
    if not rows:
        raise ValueError(f"No strings in {path}")
    return rows


@lru_cache
def export_labels(project):
    path = table_path(project)
    if not path:
        return {}
    return {en: "#" + key for key, (en, _) in read_table(path).items() if "_Config_" in key}


def localize_config(text, project):
    """Replace display fields in exported text while keeping aircraft identifiers."""
    labels = export_labels(project)

    def replace(match):
        whitespace, field, value = match.groups()
        if field == "m_sName" and len(whitespace) == 1 and text.startswith("ISA_FC_AircraftData {"):
            return match[0]  # used for aircraft type selection
        key = labels.get(json.loads(value))
        return f'{whitespace}{field} "{key}"' if key else match[0]

    return FIELD.sub(replace, text)


def runtime(rows, language):
    index = LANGUAGES.index(language)
    quote = lambda value: "  " + json.dumps(value, ensure_ascii=False)
    return "\n".join((
        "StringTableRuntime {", " Ids {", *(quote(key) for key in rows),
        " }", " Texts {", *(quote(values[index]) for values in rows.values()), " }", "}", "",
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated runtime tables.")
    args = parser.parse_args()
    for project in PROJECTS:
        path = table_path(project)
        if not path:
            parser.error(f"No string table in {project}")
        rows = read_table(path)
        for language in LANGUAGES:
            output = path.with_name(f"{path.stem}.{language}.conf")
            text = runtime(rows, language)
            if args.check:
                if output.read_text(encoding="utf-8-sig") != text:
                    parser.error(f"Stale runtime table: {output}")
            else:
                output.write_text(text, encoding="utf-8", newline="\n")
        print(f"{project.name}: {len(rows)}")


if __name__ == "__main__":
    main()

