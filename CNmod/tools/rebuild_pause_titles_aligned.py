from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT.parent / "assets" / "pause_menu" / "newBase"
TARGET = ROOT / "CNmod" / "texture-pack-current" / "CN" / "Recomp Pause Titles"

PAGES = {
    "Map": "candidate_synth_Map.png",
    "Masks": "candidate_synth_Masks.png",
    "Quest Status": "candidate_synth_Quest_Status.png",
    "Select Item": "candidate_synth_Select_Item.png",
}

TARGET.mkdir(parents=True, exist_ok=True)

for page_name, candidate_name in PAGES.items():
    candidate_path = SOURCE / candidate_name
    with Image.open(candidate_path) as candidate_image:
        image = candidate_image.convert("RGBA")
        if image.size != (3872, 496):
            raise ValueError(f"{page_name}: expected 3872x496, got {image.size}")

        # Keep the supplied candidate as the complete inspection/rebuild image.
        image.save(SOURCE / f"{page_name}.png", format="PNG")

        # Recomp uses two 256px slices with a 16px overlap at y=240..255.
        image.crop((0, 0, 3872, 256)).save(
            TARGET / f"{page_name}1.png", format="PNG"
        )
        image.crop((0, 240, 3872, 496)).save(
            TARGET / f"{page_name}2.png", format="PNG"
        )
        print(f"{page_name}: {candidate_name} -> full image + two runtime slices")
