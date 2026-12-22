from __future__ import annotations
import json
from pathlib import Path
from .text import normalize_persian, sha256_text, word_count, PERSIAN_LETTERS, DIGITS
from .storage import insert_rows

def read_json(path: Path):
    with path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)

def safe_list(obj, key):
    value = obj.get(key, [])
    return value if isinstance(value, list) else []

def is_filled(value) -> bool:
    return value is not None and bool(str(value).strip())

def value_level(poem_value, section_values) -> str:
    """Say where a value such as metre is recorded: on the poem, only on a section, or nowhere."""
    if is_filled(poem_value):
        return "poem"
    return "section" if any(is_filled(v) for v in section_values) else "none"

def classify_text(verse_words: int, prose_words: int) -> str:
    """Prose is text in Paragraph records. Comment records are editorial and do not count."""
    if verse_words and prose_words:
        return "mixed"
    if prose_words:
        return "prose"
    return "verse" if verse_words else "empty"

def load_manifest(root: Path):
    manifest = read_json(root / "manifest.json")
    poet_by_slug = {}
    for poet in manifest.get("Poets", []) if isinstance(manifest, dict) else []:
        if not isinstance(poet, dict):
            continue
        slug = str(poet.get("FullUrl", "")).strip("/").split("/")[0]
        if slug:
            poet_by_slug[slug] = poet
    return manifest, poet_by_slug

def load_reference_files(root: Path, conn, logger):
    names = ["people.json", "locations.json", "person-relations.json", "person-affiliations.json",
             "geotags.json", "literary-devices.json", "literary-concepts.json",
             "literary-sources.json", "metres.json", "languages.json"]
    profiles, errors = [], []
    for name in names:
        path = root / name
        if not path.is_file():
            profiles.append({"file": name, "exists": False, "records": None})
            continue
        try:
            obj = read_json(path)
            count = len(obj) if isinstance(obj, (list, dict)) else 1
            profiles.append({"file": name, "exists": True, "records": count})
            if isinstance(obj, list):
                ids = [(name, str(x["Id"])) for x in obj if isinstance(x, dict) and x.get("Id") is not None]
                conn.executemany("INSERT OR IGNORE INTO references_ids(reference_name, ref_id) VALUES (?, ?)", ids)
            logger.info("Reference file %-27s · %s records", name, f"{count:,}")
        except Exception as exc:
            errors.append({"file": name, "error": str(exc)})
            profiles.append({"file": name, "exists": True, "records": None})
            logger.warning("Could not parse reference file %s: %s", name, exc)
    conn.commit()
    return profiles, errors

def extract_poem(path: Path, root: Path, poet_by_slug: dict):
    obj = read_json(path)
    if not (isinstance(obj, dict) and "Id" in obj and isinstance(obj.get("Verses"), list)):
        return None
    relative = path.relative_to(root).as_posix()
    parts = Path(relative).parts
    slug = parts[1] if len(parts) > 2 else ""
    poet_meta = poet_by_slug.get(slug, {})
    poet_name = poet_meta.get("Nickname", slug)
    verses = safe_list(obj, "Verses")
    sections = safe_list(obj, "Sections")
    literary = safe_list(obj, "LiteraryTags")
    tags = safe_list(obj, "Tags")
    verse_texts = [str(v.get("Text") or "") for v in verses if isinstance(v, dict)]
    raw_text = "\n".join(verse_texts)
    normalized = normalize_persian(raw_text)
    metre_obj = obj.get("Metre") if isinstance(obj.get("Metre"), dict) else {}
    poem_id = obj.get("Id")
    section_dicts = [s for s in sections if isinstance(s, dict)]
    language_tags = {str(x["Language"]) for x in [obj, *section_dicts] if is_filled(x.get("Language"))}
    poem = {
        "poem_id": str(poem_id) if poem_id is not None else None,
        "category_id": str(obj.get("CatId")) if obj.get("CatId") is not None else None,
        "poet_id": str(poet_meta.get("Id")) if poet_meta.get("Id") is not None else None,
        "poet": poet_name, "poet_slug": slug, "title": obj.get("Title"),
        "full_title": obj.get("FullTitle"), "full_url": obj.get("FullUrl"),
        "source_name": obj.get("SourceName"),
        "metre_id": str(metre_obj.get("Id")) if metre_obj.get("Id") is not None else None,
        "metre": metre_obj.get("Rhythm"), "rhyme_letters": obj.get("RhymeLetters"),
        "metre_level": value_level(metre_obj.get("Rhythm"), [s.get("MetreId") for s in section_dicts]),
        "rhyme_level": value_level(obj.get("RhymeLetters"), [s.get("RhymeLetters") for s in section_dicts]),
        "language": obj.get("Language"), "language_tags": ",".join(sorted(language_tags)) or None,
        "verse_count": len(verses),
        "couplet_count_observed": len({v.get("CoupletIndex") for v in verses
            if isinstance(v, dict) and v.get("CoupletIndex") is not None}),
        "section_count": len(sections), "literary_tag_count": len(literary), "other_tag_count": len(tags),
        "char_count": len(raw_text), "word_count_whitespace": word_count(normalized),
        "persian_char_count": len(PERSIAN_LETTERS.findall(raw_text)),
        "digit_count": len(DIGITS.findall(raw_text)), "has_text": int(bool(normalized)),
        "has_title": int(bool(str(obj.get("Title") or "").strip())),
        "text_sha256": sha256_text(normalized), "relative_path": relative,
        "text_raw": raw_text, "text_normalized": normalized,
        "text_model": normalize_persian(raw_text, remove_diacritics=True),
        "summary": json.dumps(obj.get("PoemSummary"), ensure_ascii=False) if isinstance(obj.get("PoemSummary"), (dict, list)) else obj.get("PoemSummary")
    }
    verse_rows = []
    words = {"verse": 0, "prose": 0, "comment": 0}
    for verse in verses:
        if not isinstance(verse, dict):
            continue
        raw = str(verse.get("Text") or "")
        norm = normalize_persian(raw)
        verse_rows.append({
            "poem_id": poem["poem_id"], "poet": poet_name, "poet_id": poem["poet_id"],
            "verse_order": str(verse.get("VOrder")) if verse.get("VOrder") is not None else None,
            "position": verse.get("Position"),
            "couplet_index": str(verse.get("CoupletIndex")) if verse.get("CoupletIndex") is not None else None,
            "section_index": str(verse.get("SectionIndex1")) if verse.get("SectionIndex1") is not None else None,
            "text_raw": raw, "text_normalized": norm,
            "text_model": normalize_persian(raw, remove_diacritics=True),
            "char_count": len(raw), "word_count": word_count(norm),
            "has_summary": int(bool(str(verse.get("CoupletSummary") or "").strip())),
            "is_empty": int(not bool(norm))
        })
        kind = {"Paragraph": "prose", "Comment": "comment"}.get(verse.get("Position"), "verse")
        words[kind] += verse_rows[-1]["word_count"]
    poem.update({"text_kind": classify_text(words["verse"], words["prose"]), "verse_words": words["verse"],
        "prose_words": words["prose"], "comment_words": words["comment"]})
    section_rows = []
    for section in sections:
        if isinstance(section, dict):
            section_rows.append({"poem_id": poem["poem_id"], "poet": poet_name,
                "section_index": str(section.get("Index")) if section.get("Index") is not None else None,
                "section_type": section.get("SectionType"), "verse_type": section.get("VerseType"),
                "poem_format": section.get("PoemFormat"),
                "rhyme_letters": section.get("RhymeLetters"), "language": section.get("Language"),
                "couplets_count_declared": str(section.get("CoupletsCount")) if section.get("CoupletsCount") is not None else None,
                "metre_id": str(section.get("MetreId")) if section.get("MetreId") is not None else None,
                "plain_text_chars": len(str(section.get("PlainText") or ""))})
    literary_rows = []
    for tag in literary:
        if isinstance(tag, dict):
            literary_rows.append({"poem_id": poem["poem_id"], "poet": poet_name,
                "device_id": str(tag.get("DeviceId")) if tag.get("DeviceId") is not None else None,
                "couplet_index": str(tag.get("CoupletIndex")) if tag.get("CoupletIndex") is not None else None,
                "uncertain": str(tag.get("Uncertain")) if tag.get("Uncertain") is not None else None,
                "origin": tag.get("Origin"),
                "machine_generated": str(tag.get("MachineGenerated")) if tag.get("MachineGenerated") is not None else None,
                "parts_count": len(safe_list(tag, "Parts"))})
    tag_rows = []
    for tag in tags:
        if isinstance(tag, dict):
            tag_rows.append({"poem_id": poem["poem_id"], "poet": poet_name,
                "couplet_index": str(tag.get("CoupletIndex")) if tag.get("CoupletIndex") is not None else None,
                "person_id": str(tag.get("PersonId")) if tag.get("PersonId") is not None else None,
                "location_id": str(tag.get("LocationId")) if tag.get("LocationId") is not None else None,
                "date": str(tag.get("Date")) if tag.get("Date") is not None else None,
                "machine_generated": str(tag.get("MachineGenerated")) if tag.get("MachineGenerated") is not None else None})
    return poem, verse_rows, section_rows, literary_rows, tag_rows
