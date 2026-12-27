#!/usr/bin/env python3
"""Intelligent keyword/technique selector for cinematic 3D scenes.

Merges profiles for mixed environments and classifies techniques into:
REQUIRED, USEFUL, OPTIONAL, and EXCLUDED with brief rationales.
Stdlib-only.
"""

from __future__ import annotations

import argparse
import json
from typing import Dict, List, Set

from environment_detector import detect_environments

# Compact profile table: required, useful, optional, and typical exclusions per environment.
ENV_PROFILES: Dict[str, Dict[str, Dict[str, str]]] = {
    "ocean": {
        "required": {
            "ocean_surface": "Primary water geometry",
            "water_shader": "Realistic reflection/refraction/Fresnel response",
            "wave_displacement": "Large- and micro-scale ocean swell silhouette",
            "sky_reflections": "Physical sky/HDRI needed for convincing specular water",
        },
        "useful": {
            "foam_whitewater": "Breaks up wave crests and scale",
            "atmospheric_haze": "Separates horizon and ocean depth",
            "camera_tracking": "Subtle motion sells drifting/naval viewpoint",
        },
        "optional": {
            "underwater_caustics": "Only needed if camera dips below or near surface",
            "flip_fluid_sim": "High cost; only for hero splashes or ship wakes",
        },
    },
    "underwater": {
        "required": {
            "underwater_volumetrics": "Core turbidity, absorption, and depth falloff",
            "god_rays": "Downward light shafts define underwater scale",
            "caustics": "Refracted sunlight patterns on seabed/subjects",
        },
        "useful": {
            "floating_particulates": "Marine snow particles enhance depth cues",
            "subsurface_scattering": "Translucent aquatic flora and creatures",
        },
        "optional": {
            "fluid_bubbles": "Hero motion accents near divers/vents",
        },
    },
    "river_waterfall_lake": {
        "required": {
            "water_shader": "Transparent/reflective surface with flow normals",
            "terrain_channel": "Carved banks/basin grounding the water",
        },
        "useful": {
            "animated_flow_noise": "Directional ripples without full fluid sim cost",
            "shoreline_foam": "Transition cue where water meets rocks/banks",
            "ground_mist": "Spray veil for waterfalls and cool mornings",
        },
        "optional": {
            "flip_fluid_sim": "Only for hero waterfall drop or close splash",
        },
    },
    "beach_coastal": {
        "required": {
            "terrain_displacement": "Sloping beach, wet/dry sand bands, cliffs",
            "water_shader": "Shallow-to-deep transition and reflections",
            "wet_sand_roughness": "Darkened glossy shoreline band",
        },
        "useful": {
            "shoreline_foam": "Wave run-up edge detail",
            "atmospheric_perspective": "Coastal salt haze",
        },
        "optional": {
            "vegetation_scattering": "Only if palms/dune grass are in frame",
        },
    },
    "forest_jungle": {
        "required": {
            "procedural_terrain": "Natural rolling ground plane and trails",
            "vegetation_instancing": "High-count trees/ferns without RAM explosion",
            "layered_pbr_bark_foliage": "Rough bark + translucent leaf shading",
        },
        "useful": {
            "wind_animation": "Gentle canopy sway avoids frozen look",
            "volumetric_fog": "Catches canopy light shafts and depth layers",
            "dust_pollen_particles": "Airborne micro-scale detail in sunbeams",
            "subsurface_scattering": "Backlit leaf translucency",
        },
        "optional": {
            "falling_leaves": "Hero foreground motion accents",
        },
    },
    "tropical_rainforest": {
        "required": {
            "vegetation_instancing": "Dense multi-tier canopy and understory",
            "wet_surfaces": "High humidity glossy foliage and bark",
            "volumetric_fog": "Heavy tropical mist between tree layers",
        },
        "useful": {
            "rain_particles": "Visible shafts/drops in canopy openings",
            "subsurface_scattering": "Backlit broad tropical leaves",
            "puddles": "Reflective ground breaks up forest floor",
        },
        "optional": {
            "ground_steam": "Warm post-rain atmospheric detail",
        },
    },
    "grassland_plains": {
        "required": {
            "procedural_terrain": "Broad rolling horizon geometry",
            "vegetation_instancing": "Grass/wildflower clusters via Geometry Nodes",
        },
        "useful": {
            "wind_animation": "Travelling wave motion across grass field",
            "atmospheric_perspective": "Long-distance depth layering",
        },
        "optional": {
            "dust_pollen_particles": "Subtle warm backlight detail",
        },
    },
    "desert_dunes": {
        "required": {
            "procedural_dunes": "Sweeping wind-carved ridge geometry",
            "sand_ripple_shader": "Micro-normal wave ripples + sparkle specular",
            "golden_hour_lighting": "Low-angle raking light defines dune ridges",
        },
        "useful": {
            "dust_particles": "Wind-blown sand streaks across crests",
            "atmospheric_perspective": "Dry warm horizon haze",
            "heat_haze": "Subtle distortion over hot sand (compositor)",
        },
        "optional": {
            "sandstorm_volumetrics": "Only for storm beats",
        },
    },
    "snow_landscape": {
        "required": {
            "snow_displacement": "Soft drifted accumulation contours",
            "snow_shader_sss": "Subsurface scattering + subtle micro-glint",
            "cold_lighting": "Cool shadow fill against crisp sun highlights",
        },
        "useful": {
            "snowfall_particles": "Foreground/midground drifting flakes",
            "atmospheric_fog": "Whiteout or crisp alpine depth",
            "wind_animation": "Blowing spindrift across ridges",
        },
        "optional": {
            "footprints_deformation": "Only for close-up character tracking shots",
        },
    },
    "ice_glacier": {
        "required": {
            "ice_shader": "High transmission, IOR 1.31, blue absorption, roughness maps",
            "fractured_geometry": "Crisp faceted cliffs and crevasses",
        },
        "useful": {
            "volumetric_fog": "Cold air scattering in cavities",
            "frost_edge_mask": "White crystalline edges over clear ice",
        },
        "optional": {
            "snowfall_particles": "Exterior wind-blown flakes",
        },
    },
    "mountain_cliff": {
        "required": {
            "procedural_terrain": "Multi-scale ridge/erosion height displacement",
            "triplanar_rock_shader": "Prevents UV stretching on vertical cliff faces",
        },
        "useful": {
            "height_slope_masks": "Auto-blend rock, scree, grass, and snow by altitude/normal",
            "atmospheric_perspective": "Strong scale cues between distant ridges",
            "volumetric_clouds": "Low drifting cloud banks around peaks",
        },
        "optional": {
            "vegetation_instancing": "Tree line scattering below altitude threshold",
        },
    },
    "volcano_lava": {
        "required": {
            "volcanic_terrain": "Jagged basalt ridges and caldera",
            "lava_emissive_shader": "Dark crust vs glowing molten cracks driven by noise",
            "smoke_ash_plume": "Large-scale volcanic atmosphere",
        },
        "useful": {
            "embers_sparks": "Rising incandescent particles",
            "heat_haze": "Compositor shimmer over hot lava channels",
            "ash_particles": "Drifting grey ash for scale",
        },
        "optional": {
            "pyro_explosion_sim": "High cost; only for active eruption beats",
        },
    },
    "cave_underground": {
        "required": {
            "rock_cavern_geometry": "Enclosed organic displacement + stalactites",
            "practical_lighting": "Torches, crystals, or skylight shafts drive contrast",
            "triplanar_rock_shader": "Seamless rock shading on steep surfaces",
        },
        "useful": {
            "volumetric_fog": "Catches light shafts entering openings",
            "wet_surfaces": "Subtle specular highlights from moisture",
            "dust_particles": "Airborne scale cues in beams",
        },
        "optional": {
            "dripping_water_particles": "Close-up atmosphere detail",
        },
    },
    "ancient_civilization": {
        "required": {
            "modular_architecture": "Columns, arches, blocks, stepped terraces",
            "weathered_stone_pbr": "Edge wear, AO dirt, moss/sand accumulation",
        },
        "useful": {
            "displacement_detail": "Carved reliefs and chipped masonry",
            "decals_imperfections": "Cracks, stains, and historical patina",
            "dust_particles": "Sunbeam motes in interiors/courtyards",
        },
        "optional": {
            "cloth_banners": "Subtle wind secondary motion",
        },
    },
    "historical_village": {
        "required": {
            "modular_architecture": "Period-consistent roofs, facades, and streets",
            "weathered_pbr_materials": "Wood, plaster, tile, cobblestone aging",
        },
        "useful": {
            "chimney_smoke": "Subtle life and wind direction cue",
            "practical_lighting": "Warm lanterns/windows for twilight/night",
        },
        "optional": {
            "crowd_instancing": "Only if distant population is needed",
        },
    },
    "medieval_kingdom": {
        "required": {
            "modular_architecture": "Keep, curtain walls, towers, village clusters",
            "stone_wood_metal_pbr": "Heavy weathering and roughness variation",
        },
        "useful": {
            "cloth_simulation": "Flags, banners, and cloaks",
            "volumetric_fog": "Morning valley mist for monumental scale",
            "torch_fire_lighting": "Warm practical flicker against cool stone",
        },
        "optional": {
            "crowd_instancing": "Background soldiers/villagers",
        },
    },
    "modern_city": {
        "required": {
            "modular_architecture": "Procedural towers, street grid, facades",
            "glass_metal_concrete_pbr": "Reflective curtain walls and asphalt",
        },
        "useful": {
            "asset_variation": "Randomized building heights, windows, rooftops",
            "practical_lighting": "Streetlamps, headlights, interior window maps",
            "atmospheric_haze": "Aerial depth across skyline",
        },
        "optional": {
            "traffic_animation": "Simple glowing spline vehicles for motion",
        },
    },
    "futuristic_city": {
        "required": {
            "modular_architecture": "Layered sci-fi towers, skybridges, megastructures",
            "glass_metal_pbr": "High-contrast brushed metals and architectural glass",
            "emissive_materials": "Controlled signage, transit lanes, window grids",
        },
        "useful": {
            "volumetric_haze": "Blooms city lights and separates depth planes",
            "wet_road_reflections": "Doubles perceived detail and neon glow",
            "traffic_animation": "Light trails/flying vehicles for scale",
        },
        "optional": {
            "hologram_shaders": "Additive/transparent hero signage",
        },
    },
    "cyberpunk": {
        "required": {
            "neon_emissive_lighting": "Magenta/cyan/amber practical contrast",
            "wet_surfaces": "Rain-slick asphalt and puddles reflecting signs",
            "modular_architecture": "Dense layered alleys, cables, vents, signage",
        },
        "useful": {
            "volumetric_haze": "Smog/steam catches neon light cones",
            "compositor_bloom_glare": "Restrained halation around practicals",
            "steam_vents": "Localized rising plumes for atmosphere",
        },
        "optional": {
            "chromatic_aberration": "Very subtle lens edge color fringing",
        },
    },
    "industrial_factory": {
        "required": {
            "modular_machinery": "Pipes, trusses, tanks, catwalks, corrugated walls",
            "weathered_metal_pbr": "Rust, oil grime, scratched steel, roughness breakup",
        },
        "useful": {
            "steam_smoke": "Localized exhaust vents and smokestacks",
            "practical_lighting": "Harsh sodium/fluorescent industrial fixtures",
            "volumetric_fog": "Heavy dust/smoke catching overhead beams",
        },
        "optional": {
            "sparks_particles": "Welding/machinery hero accents",
        },
    },
    "abandoned_building": {
        "required": {
            "damaged_architecture": "Broken windows, cracked plaster, exposed rebar",
            "heavy_weathering_pbr": "Layered dirt, peeling paint, damp stains, moss",
        },
        "useful": {
            "debris_scattering": "Rubble, glass shards, fallen tiles",
            "volumetric_light_shafts": "Dusty sunlight cutting through broken roofs",
            "dust_particles": "Slow floating interior motes",
        },
        "optional": {
            "overgrown_vegetation": "Vines/weeds creeping through cracks",
        },
    },
    "interior": {
        "required": {
            "architectural_shell": "Accurate room proportions, trim, windows",
            "area_portal_lighting": "Soft bounced light from windows and fixtures",
            "pbr_interior_materials": "Wood, fabric sheen, glass, painted drywall",
        },
        "useful": {
            "global_illumination": "Critical for realistic color bleed and soft shadows",
            "depth_of_field": "Subtle focus separation for cinematic intimacy",
            "contact_shadows": "Grounds furniture tightly to floors",
        },
        "optional": {
            "dust_particles": "Only when bright window shafts exist",
        },
    },
    "architecture_urban": {
        "required": {
            "architectural_modeling": "Clean bevels, real-world dimensions, glazing",
            "pbr_building_materials": "Concrete, stone, metal, glass with subtle variation",
            "physical_sky": "Accurate sun angle for crisp facade shadow play",
        },
        "useful": {
            "depth_of_field": "Optional telephoto compression",
            "asset_variation": "Street furniture, trees, people silhouettes for scale",
        },
        "optional": {
            "wet_surfaces": "Only after rain or for dramatic twilight shots",
        },
    },
    "roads_highways_bridges": {
        "required": {
            "curve_spline_modeling": "Smooth road/bridge sweeps with guardrails",
            "asphalt_pbr": "Aggregate bump, tire wear tracks, painted markings",
        },
        "useful": {
            "wet_road_reflections": "Dramatic specular streaks at night/rain",
            "motion_blur": "Conveys vehicle/tracking speed",
        },
        "optional": {
            "traffic_animation": "Spline-constrained vehicle light trails",
        },
    },
    "space_planetary": {
        "required": {
            "planetary_modeling": "High-res sphere with terrain/cloud layers",
            "atmospheric_shell_shader": "Fresnel Rayleigh glow rim around horizon",
            "harsh_directional_sun": "Unfiltered parallel sunlight, deep black shadows",
        },
        "useful": {
            "star_field": "Procedural/point stars with restrained brightness",
            "nebula_volumetrics": "Deep-space color backdrop (stylized/hero)",
            "orbital_camera": "Slow sweeping parallax sells planetary scale",
        },
        "optional": {
            "debris_asteroid_instancing": "Foreground scale elements",
        },
    },
    "alien_world": {
        "required": {
            "procedural_terrain": "Unusual silhouettes, craters, arches, rock strata",
            "exotic_palette_lighting": "Distinct sun hue + atmospheric tint",
        },
        "useful": {
            "emissive_flora": "Subtle bioluminescence in shadow zones",
            "volumetric_fog": "Alien atmospheric density/color scatter",
            "scattered_alien_assets": "Geometry Nodes instanced organic/crystal forms",
        },
        "optional": {
            "multi_moon_sky": "Clear non-Earth visual cue",
        },
    },
    "fantasy_magical": {
        "required": {
            "hero_silhouette_architecture": "Iconic towers, runes, floating islands, or portals",
            "emissive_materials": "Controlled magical focal glow",
            "cinematic_lighting": "Strong warm/cool contrast directing the eye",
        },
        "useful": {
            "magic_particles": "Drifting glowing spores, embers, or rune trails",
            "volumetric_fog": "Mystical depth and light rays",
            "compositor_bloom_glare": "Soft ethereal glow without clipping",
        },
        "optional": {
            "cloth_simulation": "Flowing robes/banners",
        },
    },
    "horror": {
        "required": {
            "low_key_lighting": "Deep shadows, motivated narrow pools of light",
            "weathered_grime_pbr": "Stains, decay, damp roughness",
            "negative_space_framing": "Off-center tension and obscured backgrounds",
        },
        "useful": {
            "volumetric_fog": "Limits sightlines and conceals silhouettes",
            "subtle_camera_drift": "Handheld or slow creeping dolly",
            "film_grain": "Raw gritty cinematic texture",
        },
        "optional": {
            "flickering_light_driver": "Unsettling practical light instability",
        },
    },
    "post_apocalyptic": {
        "required": {
            "damaged_architecture": "Collapsed concrete, rusted husks, debris",
            "heavy_weathering_pbr": "Rust, ash, peeling paint, dust layers",
            "muted_color_grading": "Desaturated dusty palette with sparse accents",
        },
        "useful": {
            "atmospheric_haze": "Smog/dust blanket hiding distant skyline",
            "overgrown_vegetation": "Nature reclaiming ruins",
            "dust_ash_particles": "Drifting wind debris",
        },
        "optional": {
            "smoke_plumes": "Distant burning ruins",
        },
    },
    "battlefield": {
        "required": {
            "scarred_terrain": "Craters, mud, trenches, churned earth",
            "smoke_fire_vfx": "Atmosphere and focal illumination",
            "debris_scattering": "Splinters, casings, rubble, barriers",
        },
        "useful": {
            "sparks_ember_particles": "Active energy and wind cue",
            "camera_shake": "Motivated impact rumble (used sparingly)",
            "volumetric_fog": "Battle haze separating foreground from horizon",
        },
        "optional": {
            "rigid_body_destruction": "Only for hero collapsing/exploding beats",
        },
    },
    "rural_farm": {
        "required": {
            "terrain_crop_rows": "Plowed ridges and instanced crop rows",
            "weathered_wood_pbr": "Barns, fences, dirt paths",
        },
        "useful": {
            "wind_animation": "Gentle crop sway",
            "golden_hour_lighting": "Warm raking rural atmosphere",
        },
        "optional": {
            "dust_pollen_particles": "Warm sunlit air detail",
        },
    },
}

WEATHER_ADDITIONS: Dict[str, Dict[str, Dict[str, str]]] = {
    "storm_rain": {
        "required": {
            "rain_particles": "Falling rain streaks matched to shutter/motion blur",
            "wet_surfaces": "Darkened albedo, reduced roughness, sharper speculars",
        },
        "useful": {
            "puddles": "Flat mirror breaks reflecting sky/practicals",
            "storm_clouds": "Heavy dark overcast directional ceiling",
            "lightning_flash": "Brief dramatic exposure/rim spike",
        },
        "optional": {
            "ripple_simulation": "Close-up puddle raindrop rings",
        },
    },
    "fog_mist": {
        "required": {
            "volumetric_fog": "Core visibility falloff and light scatter",
        },
        "useful": {
            "ground_mist": "Height-clamped low layer for realism",
        },
        "optional": {},
    },
    "wind_dust": {
        "required": {
            "dust_particles": "Directional airborne grit/sand",
        },
        "useful": {
            "wind_animation": "Secondary sway across foliage, cloth, debris",
        },
        "optional": {},
    },
    "snowfall": {
        "required": {
            "snowfall_particles": "Layered near/far drifting snow",
        },
        "useful": {
            "wind_animation": "Slanted wind-driven trajectory",
        },
        "optional": {},
    },
}

TIME_ADDITIONS: Dict[str, Dict[str, str]] = {
    "sunrise": {"golden_hour_lighting": "Low warm grazing sun with cool shadow fill"},
    "sunset": {"golden_hour_lighting": "Warm orange key with long dramatic shadows"},
    "twilight": {"blue_hour_ambient": "Deep blue sky fill contrasting warm practical lights"},
    "night": {"night_lighting_balance": "Moonlight/practical key lights without crushing all shadow detail"},
    "day": {"physical_sky": "Nishita/physical sky with calibrated sun elevation"},
}

# Candidate pool used to explicitly surface EXCLUDED techniques so plans are auditable.
COMMON_CANDIDATES: Dict[str, str] = {
    "ocean_surface": "No ocean/water body detected in prompt",
    "flip_fluid_sim": "High simulation cost without a hero fluid requirement",
    "desert_sand_sim": "No desert/sand dune environment detected",
    "snow_accumulation": "No snow/winter environment detected",
    "vegetation_instancing": "No forest/grassland/overgrown biome detected",
    "neon_emissive_lighting": "No cyberpunk/futuristic signage environment detected",
    "pyro_explosion_sim": "No explosion/volcano/battlefield beat requested",
    "cloth_simulation": "No hero fabric/banner/cloak motion requested",
    "rigid_body_destruction": "No collapsing/fracturing destruction beat requested",
    "underwater_caustics": "Camera/scene is not underwater",
}


def select_keywords(
    prompt: str,
    realism: str = "cinematic",
    budget: str = "medium",
) -> Dict[str, object]:
    """Return classified technique selection dict for a scene prompt."""
    detection = detect_environments(prompt)
    envs: List[str] = detection["environments"]  # type: ignore[assignment]
    weather: List[str] = detection["weather"]  # type: ignore[assignment]
    times: List[str] = detection["time_of_day"]  # type: ignore[assignment]

    required: Dict[str, str] = {}
    useful: Dict[str, str] = {}
    optional: Dict[str, str] = {}

    def _add(bucket: Dict[str, str], items: Dict[str, str]) -> None:
        for k, reason in items.items():
            if k not in required and k not in bucket:
                bucket[k] = reason

    for env in envs:
        prof = ENV_PROFILES.get(env, {})
        for k, v in prof.get("required", {}).items():
            required.setdefault(k, f"[{env}] {v}")
            useful.pop(k, None)
            optional.pop(k, None)
        _add(useful, {k: f"[{env}] {v}" for k, v in prof.get("useful", {}).items()})
        _add(optional, {k: f"[{env}] {v}" for k, v in prof.get("optional", {}).items()})

    for w in weather:
        wprof = WEATHER_ADDITIONS.get(w, {})
        for k, v in wprof.get("required", {}).items():
            required.setdefault(k, f"[weather:{w}] {v}")
            useful.pop(k, None)
            optional.pop(k, None)
        _add(useful, {k: f"[weather:{w}] {v}" for k, v in wprof.get("useful", {}).items()})
        _add(optional, {k: f"[weather:{w}] {v}" for k, v in wprof.get("optional", {}).items()})

    for t in times:
        _add(useful, {k: f"[time:{t}] {v}" for k, v in TIME_ADDITIONS.get(t, {}).items()})

    # Always add core cinematic finishing fundamentals if any environment matched.
    if envs or weather:
        required.setdefault("cinematic_camera", "Framed shot with motivated lens length & movement")
        required.setdefault("agx_color_management", "Wide-dynamic-range tone mapping without highlight clipping")
        useful.setdefault("denoising", "Cuts render samples cleanly at low hardware cost")

    # Hardware budget gating: demote expensive sims if budget == 'low'.
    expensive = {"flip_fluid_sim", "pyro_explosion_sim", "rigid_body_destruction", "sandstorm_volumetrics"}
    excluded: Dict[str, str] = {}
    if budget == "low":
        for tech in list(expensive):
            if tech in useful:
                optional[tech] = useful.pop(tech) + " (demoted: low hardware budget)"
            if tech in required:
                optional[tech] = required.pop(tech) + " (demoted: low hardware budget)"

    selected: Set[str] = set(required) | set(useful) | set(optional)
    for cand, reason in COMMON_CANDIDATES.items():
        if cand not in selected:
            excluded[cand] = reason

    return {
        "prompt": prompt,
        "realism": realism,
        "budget": budget,
        "detection": detection,
        "REQUIRED": required,
        "USEFUL": useful,
        "OPTIONAL": optional,
        "EXCLUDED": excluded,
    }


def _self_test() -> None:
    ocean = select_keywords("realistic ocean scene at sunset")
    assert "ocean_surface" in ocean["REQUIRED"]
    assert "water_shader" in ocean["REQUIRED"]
    assert "desert_sand_sim" in ocean["EXCLUDED"]
    assert "snow_accumulation" in ocean["EXCLUDED"]
    assert "vegetation_instancing" in ocean["EXCLUDED"]

    mixed = select_keywords("futuristic city during heavy rain at night with neon lights", budget="low")
    assert "rain_particles" in mixed["REQUIRED"]
    assert "wet_surfaces" in mixed["REQUIRED"]
    assert "neon_emissive_lighting" in mixed["REQUIRED"]
    assert "ocean_surface" in mixed["EXCLUDED"]
    print("self-test passed (2/2)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Select cinematic 3D techniques for a scene prompt.")
    parser.add_argument("prompt", nargs="?", default="", help="Scene description text.")
    parser.add_argument("--realism", choices=["stylized", "balanced", "cinematic", "photoreal"], default="cinematic")
    parser.add_argument("--budget", choices=["low", "medium", "high"], default="medium")
    parser.add_argument("--json", action="store_true", help="Output JSON.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in assertions.")
    args = parser.parse_args()

    if args.self_test:
        _self_test()
        return 0

    result = select_keywords(args.prompt, realism=args.realism, budget=args.budget)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        det = result["detection"]
        print(f"Environments: {', '.join(det['environments']) or 'none detected'}")
        print(f"Budget:       {args.budget} | Realism: {args.realism}\n")
        for tier in ("REQUIRED", "USEFUL", "OPTIONAL", "EXCLUDED"):
            print(f"{tier}:")
            items = result[tier]
            if not items:
                print("  (none)")
            for k, v in items.items():
                print(f"  - {k}: {v}")
            print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
