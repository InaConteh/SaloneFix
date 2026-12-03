"""Category codes and zero-shot prompts for the SaloneFix category spike.

The live category codes are *seed data*, not an enum: they are defined in
``backend/app/db/init_db.py`` as ``categories_data``. ``app/models/enums.py``
holds the lifecycle enums (roles, report/incident status, decisions) and
deliberately contains no category enum, because an administrator can add a
service category without a code change.

This module therefore reads the four codes out of the backend source with
``ast`` -- parsing only, no import -- so the spike cannot silently drift from
the application, and cannot pull the application dependencies into its own
environment. If the seed changes, :func:`load_live_categories` raises rather
than guessing.

Prompts are versioned. Every result record carries ``PROMPT_VERSION`` so a
reported number can be traced back to the exact wording that produced it
(``docs/specs/06-ai/ai-strategy-and-build-rules.md`` section 5: record
provider/model version, configuration version, time and failure).
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

# Bump this whenever any prompt string below changes. Results recorded under a
# previous version are NOT comparable with results recorded under this one.
PROMPT_VERSION = "zsc-prompts-v1"

# Resolve the repository root from this file location:
# <repo>/research/zero-shot-category/categories.py
REPO_ROOT = Path(__file__).resolve().parents[2]
SEED_SOURCE = REPO_ROOT / "backend" / "app" / "db" / "init_db.py"

EXPECTED_CODES = (
    "ROAD_POTHOLE",
    "DRAINAGE_FLOODING",
    "WASTE_MANAGEMENT",
    "PUBLIC_FACILITIES",
)


@dataclass(frozen=True)
class Category:
    """One SaloneFix service category and the prompts that describe it."""

    code: str
    name: str
    seed_description: str
    prompts: tuple[str, ...]
    signal: str
    """Short snake_case token naming the scene evidence this category rests on.

    Mirrors the ``"signals": ["visible_road_damage"]`` field of the adapter
    contract. It describes what is visible in the photograph, never anything
    about the person who submitted it.
    """


def load_live_categories() -> dict[str, dict[str, str]]:
    """Return the seeded service categories, read from the backend source.

    Parses ``categories_data`` out of ``init_db.py`` with :mod:`ast`. Nothing is
    imported and nothing is executed, so this stays safe and dependency-free.

    Raises:
        FileNotFoundError: the backend seed module is not where it is expected.
        ValueError: ``categories_data`` is missing, is not a literal, or the set
            of codes no longer matches :data:`EXPECTED_CODES`.
    """
    if not SEED_SOURCE.is_file():
        raise FileNotFoundError(
            f"Cannot find the backend category seed at {SEED_SOURCE}. "
            "This spike reads the live category codes from the application "
            "source and refuses to guess them."
        )

    tree = ast.parse(SEED_SOURCE.read_text(encoding="utf-8"), filename=str(SEED_SOURCE))

    literal = None
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        targets = [t.id for t in node.targets if isinstance(t, ast.Name)]
        if "categories_data" not in targets:
            continue
        try:
            literal = ast.literal_eval(node.value)
        except ValueError as exc:  # pragma: no cover - defensive
            raise ValueError(
                f"categories_data in {SEED_SOURCE} is no longer a plain literal "
                f"and cannot be read without importing the backend: {exc}"
            ) from exc
        break

    if literal is None:
        raise ValueError(
            f"No categories_data assignment found in {SEED_SOURCE}. The backend "
            "category seed has moved; update categories.py to match rather than "
            "hardcoding category codes here."
        )

    live = {entry["code"]: entry for entry in literal}

    missing = set(EXPECTED_CODES) - live.keys()
    added = live.keys() - set(EXPECTED_CODES)
    if missing or added:
        raise ValueError(
            "The seeded service categories have drifted from this prompt set. "
            f"Missing from seed: {sorted(missing) or 'none'}; "
            f"new in seed: {sorted(added) or 'none'}. Write prompts for any new "
            "category and bump PROMPT_VERSION before reporting further results."
        )

    return live


# Natural-language prompts, one tuple per category.
#
# Each tuple is a small prompt ensemble: the per-category score is the strongest
# matching prompt (see classify.py), and the prompt that fired is recorded as a
# supporting signal so a reviewer can see *why* a category was suggested.
#
# The wording is written for a Freetown street scene on purpose -- unpaved and
# partly paved roads, open roadside gutters, informal dump sites, and municipal
# structures such as standpipes and market stalls -- because the open datasets
# available for potholes and waste depict none of these settings. Prompts
# describe the *scene*, never the person who submitted it.
_PROMPTS: dict[str, tuple[str, ...]] = {
    "ROAD_POTHOLE": (
        "a photo of a pothole in a road surface",
        "a photo of a damaged tarred road with broken asphalt and potholes",
        "a photo of an eroded dirt street in Freetown with deep holes and ruts",
        "a photo of a road surface hazard with crumbling edges and exposed stones",
    ),
    "DRAINAGE_FLOODING": (
        "a photo of a blocked roadside drainage gutter",
        "a photo of a street flooded with standing water after heavy rain",
        "a photo of an open concrete drain in Freetown clogged with silt and debris",
        "a photo of stagnant water overflowing from a culvert beside a street",
    ),
    "WASTE_MANAGEMENT": (
        "a photo of a pile of uncollected rubbish on a street",
        "a photo of an informal dump site with scattered plastic waste and refuse",
        "a photo of an overflowing public bin surrounded by litter",
        "a photo of household and market waste heaped at a roadside in Freetown",
    ),
    "PUBLIC_FACILITIES": (
        "a photo of a broken street light or damaged lamp post",
        "a photo of a damaged public toilet or municipal building",
        "a photo of a vandalised public water standpipe or market stall in Freetown",
        "a photo of a damaged municipal structure such as a bench, railing or kiosk",
    ),
}


# Scene-evidence signal tokens, in the style of the adapter contract example
# ("signals": ["visible_road_damage"]). Each names what is visible in the
# photograph. None of them describes or characterises a person.
_SIGNALS: dict[str, str] = {
    "ROAD_POTHOLE": "visible_road_surface_damage",
    "DRAINAGE_FLOODING": "standing_water_or_blocked_drain",
    "WASTE_MANAGEMENT": "accumulated_uncollected_refuse",
    "PUBLIC_FACILITIES": "damaged_municipal_structure",
}


def build_categories() -> tuple[Category, ...]:
    """Return the four live categories with their prompt ensembles attached.

    The code, name and seed description come from the application; only the
    prompt wording belongs to this spike.
    """
    live = load_live_categories()
    return tuple(
        Category(
            code=code,
            name=live[code]["name"],
            seed_description=live[code]["description"],
            prompts=_PROMPTS[code],
            signal=_SIGNALS[code],
        )
        for code in EXPECTED_CODES
    )


def flatten_prompts(categories: tuple[Category, ...]) -> tuple[list[str], list[str]]:
    """Flatten a category tuple into parallel prompt and owning-code lists."""
    prompts: list[str] = []
    owners: list[str] = []
    for category in categories:
        for prompt in category.prompts:
            prompts.append(prompt)
            owners.append(category.code)
    return prompts, owners


if __name__ == "__main__":  # pragma: no cover - manual check
    print(f"prompt_version: {PROMPT_VERSION}")
    print(f"read from:      {SEED_SOURCE}")
    for item in build_categories():
        print(f"\n{item.code}  ({item.name})")
        print(f"  seed: {item.seed_description}")
        for text in item.prompts:
            print(f"  - {text}")
