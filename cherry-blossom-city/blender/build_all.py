import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

from gen_nature import build_giant_sakura_tree, build_floating_island, build_sakura_cluster_and_toro
from gen_architecture import (
    build_pagoda,
    build_teahouse_pavilion,
    build_torii_gate,
    build_arched_bridge,
    build_machiya_variants,
    build_treehouse_unit,
)
from gen_teahouse_props import build_tea_ceremony_set
from gen_creatures_vehicles import (
    build_koi_fish,
    build_japanese_crane,
    build_canal_boat,
    build_futuristic_assets,
)

OUT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "public", "models"))
os.makedirs(OUT_DIR, exist_ok=True)

def main():
    print("=== Building Cherry Blossom City Sculpted Hero GLBs via Blender ===")
    build_giant_sakura_tree(os.path.join(OUT_DIR, "giant_sakura_tree.glb"))
    build_floating_island(os.path.join(OUT_DIR, "floating_island.glb"))
    build_sakura_cluster_and_toro(
        os.path.join(OUT_DIR, "sakura_cluster.glb"),
        os.path.join(OUT_DIR, "stone_toro.glb"),
    )
    build_pagoda(os.path.join(OUT_DIR, "pagoda_5tier.glb"), tiers=5, base_w=11.5, roof_color=(0.04, 0.08, 0.25))
    build_pagoda(os.path.join(OUT_DIR, "pagoda_3tier.glb"), tiers=3, base_w=8.5, roof_color=(0.05, 0.28, 0.34))
    build_teahouse_pavilion(os.path.join(OUT_DIR, "teahouse_pavilion.glb"))
    build_treehouse_unit(os.path.join(OUT_DIR, "treehouse_unit.glb"))
    build_torii_gate(os.path.join(OUT_DIR, "torii_gate.glb"))
    build_arched_bridge(os.path.join(OUT_DIR, "arched_bridge.glb"))
    build_machiya_variants(os.path.join(OUT_DIR, "machiya_variants.glb"))
    build_tea_ceremony_set(os.path.join(OUT_DIR, "tea_ceremony_set.glb"))
    build_koi_fish(os.path.join(OUT_DIR, "koi_fish.glb"))
    build_japanese_crane(os.path.join(OUT_DIR, "japanese_crane.glb"))
    build_canal_boat(os.path.join(OUT_DIR, "canal_boat.glb"))
    build_futuristic_assets(os.path.join(OUT_DIR, "futuristic_assets.glb"))
    print("=== ALL 14 HERO GLB ASSETS GENERATED SUCCESSFULLY ===")

if __name__ == "__main__":
    main()
