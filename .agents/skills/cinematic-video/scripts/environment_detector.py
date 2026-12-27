#!/usr/bin/env python3
"""Detect primary, secondary, weather, and time-of-day environments from text.

Stdlib-only. Supports mixed environments (e.g. 'futuristic city during heavy rain at night').
"""

from __future__ import annotations

import argparse
import json
import re
from typing import Dict, List

# Ordered by domain. Each value maps to keyword patterns matched on word boundaries.
ENVIRONMENT_KEYWORDS: Dict[str, List[str]] = {
    # Water & Coast
    "ocean": [r"\bocean\b", r"\bsea\b", r"\bopen water\b", r"\bdeep sea\b", r"\bwaves?\b", r"\bswell\b"],
    "underwater": [r"\bunderwater\b", r"\bsubmerged\b", r"\breef\b", r"\bseabed\b", r"\babyss\b", r"\bcoral\b"],
    "river_waterfall_lake": [r"\briver\b", r"\bwaterfall\b", r"\blake\b", r"\bstream\b", r"\bpond\b", r"\bcascade\b"],
    "beach_coastal": [r"\bbeach\b", r"\bcoast(?:al|line)?\b", r"\bshore(?:line)?\b", r"\bcove\b", r"\btide\b", r"\bsandbar\b"],
    # Vegetation & Biomes
    "tropical_rainforest": [r"\brainforest\b", r"\btropical forest\b", r"\bamazon\b", r"\bmangrove\b"],
    "forest_jungle": [r"\bforest\b", r"\bjungle\b", r"\bwoods?\b", r"\bwoodland\b", r"\bpine\b", r"\btrees?\b", r"\bcanopy\b"],
    "grassland_plains": [r"\bgrassland\b", r"\bplains?\b", r"\bmeadow\b", r"\bsavanna\b", r"\bsteppe\b", r"\bprairie\b", r"\bfield\b"],
    "desert_dunes": [r"\bdesert\b", r"\bdunes?\b", r"\bsahara\b", r"\barid\b", r"\bsandstorm\b", r"\boasis\b"],
    # Cold & Elevation
    "snow_landscape": [r"\bsnow\b", r"\bsnowy\b", r"\bwinter\b", r"\bblizzard\b", r"\btundra\b", r"\bsnow-covered\b"],
    "ice_glacier": [r"\bice cave\b", r"\bglacier\b", r"\biceberg\b", r"\bfrozen\b", r"\bicicles?\b", r"\bantarctic\b"],
    "mountain_cliff": [r"\bmountains?\b", r"\bcliffs?\b", r"\bpeak\b", r"\balpine\b", r"\bcanyon\b", r"\bride?ge\b", r"\bvalley\b"],
    "volcano_lava": [r"\bvolcan(?:o|ic)\b", r"\blava\b", r"\bmagma\b", r"\bcaldera\b", r"\beruption\b", r"\bobsidian\b"],
    "cave_underground": [r"\bcaves?\b", r"\bunderground\b", r"\bcavern\b", r"\bsubterranean\b", r"\btunnel\b", r"\bmine\b"],
    # Historical & Fantasy
    "ancient_civilization": [r"\bancient\b", r"\bruins?\b", r"\btemple\b", r"\bpyramids?\b", r"\broman\b", r"\begypt\b", r"\bmayan\b"],
    "historical_village": [r"\bhistorical\b", r"\bvillage\b", r"\bold town\b", r"\bvictorian\b", r"\bcolonial\b"],
    "medieval_kingdom": [r"\bmedieval\b", r"\bcastle\b", r"\bkingdom\b", r"\bknight\b", r"\bfortress\b", r"\bcitadel\b"],
    # Urban & Sci-Fi
    "modern_city": [r"\bcity\b", r"\bmetropolis\b", r"\bskyscraper\b", r"\bdowntown\b", r"\bmodern urban\b", r"\bstreet\b"],
    "futuristic_city": [r"\bfuturistic\b", r"\bsci-fi city\b", r"\bmegacity\b", r"\bhologram\b", r"\bflying car\b", r"\bneo-\w+"],
    "cyberpunk": [r"\bcyberpunk\b", r"\bneon\b", r"\bdystopian city\b", r"\bsynthwave\b", r"\balley\b.*\bneon\b"],
    "industrial_factory": [r"\bfactory\b", r"\bindustrial\b", r"\bwarehouse\b", r"\brefinery\b", r"\bsmokestack\b", r"\bmachinery\b"],
    "abandoned_building": [r"\babandoned\b", r"\bderelict\b", r"\bovergrown building\b", r"\bdecay(?:ed|ing)\b", r"\bruined building\b"],
    "interior": [r"\binterior\b", r"\broom\b", r"\boffice\b", r"\bliving room\b", r"\bkitchen\b", r"\bhallway\b", r"\bcabin\b", r"\blobby\b"],
    "architecture_urban": [r"\barchitecture\b", r"\bbuilding\b", r"\bplaza\b", r"\bcourtyard\b", r"\bfacade\b", r"\burban\b"],
    "roads_highways_bridges": [r"\broad\b", r"\bhighway\b", r"\bbridge\b", r"\bfreeway\b", r"\boverpass\b", r"\basphalt\b"],
    # Cosmic & Genre
    "space_planetary": [r"\bspace\b", r"\bplanet\b", r"\borbit\b", r"\basteroid\b", r"\bnebula\b", r"\bgalaxy\b", r"\bmoon\b", r"\bstars?\b"],
    "alien_world": [r"\balien\b", r"\bexoplanet\b", r"\bextraterrestrial\b", r"\bbiomes?\b.*\balien\b", r"\bxeno\b"],
    "fantasy_magical": [r"\bfantasy\b", r"\bmagic(?:al)?\b", r"\bfloating island\b", r"\bwizard\b", r"\bdragon\b", r"\benchanted\b", r"\bglowing\b"],
    "horror": [r"\bhorror\b", r"\bhaunted\b", r"\bcreepy\b", r"\beerie\b", r"\bnightmare\b", r"\bghost\b", r"\bgraveyard\b"],
    "post_apocalyptic": [r"\bpost-apocalyptic\b", r"\bapocalypse\b", r"\bwasteland\b", r"\bfallout\b", r"\bcollapse\b"],
    "battlefield": [r"\bbattlefield\b", r"\bwarzone\b", r"\btrench\b", r"\bbattle\b", r"\bexplosions?\b", r"\bcombat\b"],
    "rural_farm": [r"\bfarm\b", r"\bagricultural\b", r"\bbarn\b", r"\bcrop\b", r"\bwheat\b", r"\bpasture\b", r"\brural\b"],
}

WEATHER_KEYWORDS: Dict[str, List[str]] = {
    "storm_rain": [r"\brain(?:ing|y|storm)?\b", r"\bheavy rain\b", r"\bstorm(?:y)?\b", r"\bthunder(?:storm)?\b", r"\blightning\b", r"\bdownpour\b"],
    "fog_mist": [r"\bfog(?:gy)?\b", r"\bmist(?:y)?\b", r"\bhaze\b", r"\bhazy\b", r"\bovercast\b"],
    "wind_dust": [r"\bwind(?:y)?\b", r"\bsandstorm\b", r"\bdust storm\b", r"\bgale\b", r"\bblizzard\b"],
    "snowfall": [r"\bsnowfall\b", r"\bsnowing\b", r"\bflurries\b"],
    "clear": [r"\bclear sky\b", r"\bsunny\b", r"\bbright day\b"],
}

TIME_KEYWORDS: Dict[str, List[str]] = {
    "sunrise": [r"\bsunrise\b", r"\bdawn\b", r"\bearly morning\b"],
    "sunset": [r"\bsunset\b", r"\bdusk\b", r"\bgolden hour\b"],
    "twilight": [r"\btwilight\b", r"\bblue hour\b", r"\bevening\b"],
    "night": [r"\bnight(?:time)?\b", r"\bmidnight\b", r"\bmoonlight\b", r"\bdark sky\b"],
    "day": [r"\bday(?:time|light)?\b", r"\bnoon\b", r"\bmidday\b", r"\bafternoon\b"],
}


def _score_categories(text: str, table: Dict[str, List[str]]) -> Dict[str, List[str]]:
    hits: Dict[str, List[str]] = {}
    for category, patterns in table.items():
        matched = [p for p in patterns if re.search(p, text, flags=re.IGNORECASE)]
        if matched:
            hits[category] = matched
    return hits


def detect_environments(text: str) -> Dict[str, object]:
    """Classify text into environments, weather, time of day, and mixed flag."""
    if not text or not text.strip():
        return {
            "input": text,
            "environments": [],
            "primary": None,
            "secondary": [],
            "weather": [],
            "time_of_day": [],
            "is_mixed": False,
            "confidence": {},
        }

    env_hits = _score_categories(text, ENVIRONMENT_KEYWORDS)
    weather_hits = _score_categories(text, WEATHER_KEYWORDS)
    time_hits = _score_categories(text, TIME_KEYWORDS)

    # Sort environments by number of distinct pattern hits, then alphabetically for determinism.
    ranked = sorted(env_hits.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    environments = [k for k, _ in ranked]
    confidence = {k: round(min(1.0, 0.45 + 0.2 * len(v)), 2) for k, v in ranked}

    # Avoid double-counting snow_landscape as both if only "snow" appears; keep explicit signals.
    weather = sorted(weather_hits.keys())
    time_of_day = sorted(time_hits.keys())

    # Sensible implicit default for cyberpunk/neon if no time specified.
    if "cyberpunk" in environments and not time_of_day:
        time_of_day = ["night"]

    return {
        "input": text,
        "environments": environments,
        "primary": environments[0] if environments else None,
        "secondary": environments[1:] if len(environments) > 1 else [],
        "weather": weather,
        "time_of_day": time_of_day,
        "is_mixed": len(environments) > 1,
        "confidence": confidence,
    }


def _self_test() -> None:
    r1 = detect_environments("A futuristic city during heavy rain at night with neon lights")
    assert "futuristic_city" in r1["environments"]
    assert "cyberpunk" in r1["environments"]
    assert "storm_rain" in r1["weather"]
    assert "night" in r1["time_of_day"]
    assert r1["is_mixed"] is True

    r2 = detect_environments("A calm ocean at sunset with rolling waves")
    assert r2["primary"] == "ocean"
    assert r2["time_of_day"] == ["sunset"]
    assert r2["is_mixed"] is False

    r3 = detect_environments("An ancient temple buried in a desert dune field")
    assert set(["ancient_civilization", "desert_dunes"]).issubset(set(r3["environments"]))

    r4 = detect_environments("")
    assert r4["primary"] is None and r4["environments"] == []
    print("self-test passed (4/4)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect scene environments from a prompt.")
    parser.add_argument("prompt", nargs="?", default="", help="Scene description text.")
    parser.add_argument("--json", action="store_true", help="Output JSON.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in assertions.")
    args = parser.parse_args()

    if args.self_test:
        _self_test()
        return 0

    result = detect_environments(args.prompt)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Primary:      {result['primary'] or 'unknown'}")
        print(f"Secondary:    {', '.join(result['secondary']) or 'none'}")
        print(f"Weather:      {', '.join(result['weather']) or 'unspecified'}")
        print(f"Time of day:  {', '.join(result['time_of_day']) or 'unspecified'}")
        print(f"Mixed scene:  {result['is_mixed']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
