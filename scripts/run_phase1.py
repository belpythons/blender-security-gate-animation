"""Run all Phase 1 steps in Blender 5.3 background mode."""
import os
import sys
import importlib.util

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))


def run_module(filename: str) -> None:
    path = os.path.join(SCRIPTS_DIR, filename)
    spec = importlib.util.spec_from_file_location(filename[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.main()


if __name__ == "__main__":
    for fname in [
        "01_init_scene_and_lighting.py",
        "02_build_environment.py",
        "03_build_props_and_hero.py",
        "04_animate_shots.py",
        "05_build_credits_scene.py",
        "07_assemble_vse_and_previews.py",
    ]:
        print(f"=== Running {fname} ===")
        run_module(fname)
    print("=== Phase 1 complete ===")
