# Environment Classification

Classify every scene into **primary**, **secondary**, **weather**, and **time-of-day** layers before choosing techniques. Never force a mixed scene into one bucket.

Run `scripts/environment_detector.py "<prompt>" --json` for deterministic baseline detection, then refine manually for implicit cues (e.g., "wet neon alley" → `cyberpunk` + `storm_rain` + `night`).

## Supported Environment Taxonomy

| Domain | Environment IDs | Defining Visual Cues |
|--------|-----------------|----------------------|
| Water & Coast | `ocean`, `underwater`, `river_waterfall_lake`, `beach_coastal` | Horizon swell, submerged turbidity, flowing channels, wet/dry shore |
| Biomes | `tropical_rainforest`, `forest_jungle`, `grassland_plains`, `desert_dunes` | Multi-tier canopy, wind-swept grass, sweeping sand ridges |
| Cold & Terrain | `snow_landscape`, `ice_glacier`, `mountain_cliff`, `volcano_lava`, `cave_underground` | Drifts/SSS, fractured blue ice, steep rock strata, molten fissures, enclosed shafts |
| Historical & Fantasy | `ancient_civilization`, `historical_village`, `medieval_kingdom`, `fantasy_magical` | Weathered masonry, period architecture, keeps/banners, runes/glow |
| Urban & Sci-Fi | `modern_city`, `futuristic_city`, `cyberpunk`, `industrial_factory`, `abandoned_building`, `interior`, `architecture_urban`, `roads_highways_bridges` | Curtain walls, megastructures, neon + wet asphalt, rust/pipes, decay, enclosed GI, splines |
| Cosmic & Genre | `space_planetary`, `alien_world`, `horror`, `post_apocalyptic`, `battlefield`, `rural_farm` | Orbital scale/black sky, exotic palette, low-key tension, ruins, mud/smoke, crop rows |
| Weather Layer | `storm_rain`, `fog_mist`, `wind_dust`, `snowfall`, `clear` | Rain streaks/puddles, visibility falloff, directional grit, flakes |
| Time Layer | `sunrise`, `sunset`, `twilight`, `night`, `day` | Low warm grazing light, blue hour fill, practicals, high noon |

## Mixed Environment Rules

1. **Union required techniques**: merge `REQUIRED` sets from every detected environment and weather layer (e.g., forest beside ocean → vegetation instancing **and** ocean surface/water shader).
2. **Resolve conflicts by priority**:
   - **Time-of-day** overrides default sky/sun elevation.
   - **Weather** overrides surface roughness (rain/storm forces wet roughness and puddles across all exterior materials).
   - **Interior** suppresses outdoor weather particles except visible through openings/windows.
3. **Common mixes**:
   - *Forest beside ocean*: `ocean` + `forest_jungle` + `beach_coastal` transition band.
   - *Futuristic city in heavy rain*: `futuristic_city` + `cyberpunk` + `storm_rain` + `night`.
   - *Ancient city in desert*: `ancient_civilization` + `desert_dunes` + sand accumulation masks.
   - *Snowy mountain village*: `mountain_cliff` + `snow_landscape` + `historical_village`.
   - *Volcanic island in ocean*: `volcano_lava` + `ocean` + coastal steam/ash.
   - *Underground fantasy kingdom*: `cave_underground` + `fantasy_magical` + `medieval_kingdom`.

## Scale & Physical Checks

Always record: estimated world bounds (meters), camera-to-hero distance, hero silhouette elements, and whether the camera ever goes underwater, underground, or into space. These gates eliminate wasted simulation and modeling work.
