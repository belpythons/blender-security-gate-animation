# blender-security-gate-Animation

3D animation project created in Blender, featuring a security gate guard inspecting a sedan car at a portal gate. The anim depicts a low-poly stylized scene with a duration of 16 seconds at 24fps (frames 1-384), rendered at 1920x1080 using Blender Eevee.

---

## Project Overview

This project demonstrates a complete Blender 3D pipeline from modeling to final render, including:
- Low-poly stylized environment and assets
- Character rigging for the security guard
- Vehicle rigging for the sedan
- 6-camera animation setup
- Physics-based simulation and audio synchronization
- FBX export pipeline for Unity integration

**Duration:** 16 seconds (384 frames at 24 fps)
**Resolution:** 1920 x 1080 px (16:9)
**Render Engine:** Blender Eevee (3.6.23 LTS)
**Style:** Low-poly stylized with warm clean colors

---

## Folder Structure

All project files are located in `portal_project/` to keep them separate from the Blender installation:

```
portal_project/
├── docs/             # Documentation & guides
│   ├── 01_target_and_overview.md      # Project targets, story, technical specs
│   ├── 02_modeling_and_rigging.md     # Modeling breakdown, coordinates, rigging hierarchies
│   ├── 03_lighting_materials_ambient.md # Lighting, materials, ambient setup
│   ├── 04_frame_by_frame_and_audio.md # Per-frame breakdown, audio sync
│   └── 05_skills_constraints_and_mcp_workflow.md # MCP workflow constraints
├── blends/           # .blend files per production stage
│   ├── 01_env_materials.blend         # Environment & materials
│   ├── 02_car_rigged.blend            # Car rig
│   ├── 03_guard_rigged.blend          # Guard character rig
│   ├── 04_build_guard.blend           # Guard build step
│   └── portal_animation_master.blend  # Master scene with all rigs, cameras, animation
├── exports/          # Exported assets
│   ├── portal_assets.fbx              # FBX export ready for Unity
│   └── textures/
│       ├── road_stop_mark.png
│       └── barrier_stripes.png
├── audio/            # Audio assets
│   ├── bgm_santai.mp3                   # Background music (lo-fi acoustic)
│   └── sfx_portal_full.wav              # Sound effects (16s, synchronized)
├── render/           # Render output videos
│   ├── portal_final.mp4                 # Final render with audio (16s, 1080p)
│   └── portal_visual_only.mp4           # Raw render before audio mix
└── scripts/          # Python scripts per production phase
    ├── 01_setup_materials_lighting.py   # Initial setup
    ├── 02_build_environment.py          # Environment building
    ├── 03_build_car.py                  # Car modeling/rigging
    ├── 04b_build_asset_lineup_and_singles.py
    ├── 04_build_guard.py                # Guard modeling/rigging
    ├── 05_animate_and_cameras.py        # Animation and camera setup
    ├── 06_generate_sfx.py               # SFX generation
    ├── 07_export_fbx.py                 # FBX export script
    └── 08_vse_mix_audio.py              # VSE audio mixing
```

---

## Key Assets

| Asset | Description |
|-------|-------------|
| `portal_animation_master.blend` | Master blend file containing complete scene, all rigs (6 cameras, guard rig, car rig), animation (384 frames), materials, and lighting |
| `portal_assets.fbx` | Exported FBX containing model, rig, and animation for Unity integration |
| `01_target_and_overview.md` | Project objectives, story flow, technical specifications |
| `02_modeling_and_rigging.md` | Detailed breakdown of modeling, coordinate system, and rig hierarchies |
| `sfx_portal_full.wav` | Synchronized sound effects: engine, footsteps, door, gate animation |

---

## How to Use This Project

### Opening in Blender

1. **Use the provided launcher** - Double-click `launch_blender_3.6.23.bat` to open Blender 3.6.23.0 (portable). This ensures the correct Blender version and MCP addon are used.

2. **Open the master file** - Inside Blender, open `portal_project/blends/portal_animation_master.blend`. This is the main scene with everything ready.

### Navigating the Scene

The outliner is organized into these collections:
- `Env_Jalan` / `Env_PosPortal` - Environment environment
- `Asset_Mobil` - Sedan car with full rig
- `Asset_Satpam` - Security guard character with armature
- `Cameras` - 6 cameras covering different angles
- `Lights` - Eevee lighting setup

### Running the Scripts

The Python scripts in `portal_project/scripts/` follow the production pipeline. To run a script:

```python
import bpy
 blender.exe -b -P scripts/01_setup_materials_lighting.py
```

Or via Blender's built-in execution (Scripting workspace → Run Script).

### FBX Export

The FBX has already been exported at `portal_project/exports/portal_assets.fbx`. To re-export:

1. Open the master blend
2. Run script `07_export_fbx.py`
3. The FBX will be updated with current rig and animation state

### Audio Mixing

The VSE (Video Sequence Editor) mix has been pre-rendered. To regenerate:

1. Import `portal_visual_only.mp4` and audio files into Blender's VSE
2. Run script `08_vse_mix_audio.py`
3. Export as `portal_final.mp4`

---

## Project Constraints (Key Rules)

- **100% procedural**: All assets created from scratch via Python `bpy`, no external model/HDRI/texture imports
- **Low-poly target**: Environment ~1,200-1,800 tris; Car ~1,200-1,500 tris; Guard ~1,000-1,500 tris
- **Real-world scale**: 1 Blender unit = 1 meter
- **Coordinate system**: Y-axis forward (car travels from +Y to -Y), X-axis for lateral movement
- **Frame range**: Frame 1 to Frame 384 (16 seconds at 24 fps)

---

## License

This project is for educational purposes. Documentation files reference various open-source licenses used by Blender and its dependencies.