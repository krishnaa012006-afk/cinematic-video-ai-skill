🎬 Cinematic Video AI Skill

An environment-aware AI skill for procedural 3D modeling, cinematic scene creation, and video generation using Blender and Three.js.

Turn simple ideas into detailed cinematic 3D workflows. The skill analyzes your prompt, identifies the environment, selects relevant techniques, and helps build the scene using the most suitable 3D engine.

✨ Features

- Dual-engine support: Blender and Three.js.
- Smart engine selection: Selects an engine based on the scene and project requirements.
- Environment-aware workflow: Understands environments such as oceans, forests, mountains, deserts, cities, space, horror scenes, and fantasy worlds.
- Procedural generation: Helps create terrain, buildings, materials, lighting, particles, and environments.
- Cinematic cameras: Supports camera movement, framing, depth of field, and cinematic composition.
- Visual effects: Supports fog, smoke, rain, snow, fire, water, and atmospheric effects.
- Animation: Helps design object animation, camera animation, and scene motion.
- Rendering and optimization: Provides workflows for rendering, performance optimization, and output validation.
- Hybrid workflow: Supports creating assets in Blender and using them in Three.js through GLB/GLTF.

🛠️ Supported Engines

Engine| Best suited for
Blender| Realistic 3D scenes, complex environments, simulations, and offline rendering
Three.js| Browser-based 3D scenes, interactive experiences, and real-time rendering
Hybrid| Blender asset creation combined with Three.js rendering

🌍 Environment Support

The skill is designed to understand different environment types, including:

- Ocean, underwater, beaches, rivers, and waterfalls
- Forests, jungles, grasslands, and deserts
- Mountains, cliffs, caves, and glaciers
- Cities, villages, buildings, and interiors
- Futuristic, cyberpunk, medieval, and historical environments
- Space, planets, and science-fiction worlds
- Horror, fantasy, and post-apocalyptic environments
- Storms, rain, snow, fog, and other weather conditions

🚀 Installation

Antigravity

1. Clone or download this repository.

2. Open your project folder.

3. Copy the "cinematic-video" folder from:
   
   ".agents/skills/cinematic-video/"

4. Place it inside your project's:
   
   ".agents/skills/"

5. Restart or reopen your AI coding agent if needed.

Your project structure should look like this:

your-project/
└── .agents/
    └── skills/
        └── cinematic-video/
            ├── SKILL.md
            ├── references/
            ├── scripts/
            └── examples/

💡 Example Prompts

Try prompts like:

Realistic Environment

«Create a realistic cinematic underwater environment with volumetric lighting, floating particles, and animated ocean movement.»

Futuristic City

«Build a cinematic futuristic cyberpunk city with neon lights, fog, reflective roads, and a moving camera.»

Nature Scene

«Create a realistic jungle environment with procedural trees, atmospheric depth, sunlight, and cinematic camera movement.»

Engine Selection

«Analyze my scene idea and choose the best engine between Blender and Three.js.»

⚙️ Requirements

Depending on the selected workflow:

- An AI coding agent that supports Agent Skills.
- Blender for Blender-based workflows.
- Node.js and npm for Three.js workflows.
- Relevant project dependencies and rendering support.

Not every workflow requires both engines.

📁 Project Structure

cinematic-video/
├── SKILL.md
├── references/
├── scripts/
└── examples/

- "SKILL.md" — Main skill instructions and workflow.
- "references/" — Technical references and guidance.
- "scripts/" — Automation and helper scripts.
- "examples/" — Example workflows and scene configurations.

🧪 Project Status

This project includes Blender and Three.js skill resources and automated checks. Actual rendering and engine-specific features depend on the installed software, dependencies, and hardware.

🤝 Contributions

Suggestions, bug reports, and improvements are welcome!

Feel free to open an issue or submit a pull request.

📜 License

License information will be added.

---

Built for creators who want to turn ideas into cinematic 3D worlds.
