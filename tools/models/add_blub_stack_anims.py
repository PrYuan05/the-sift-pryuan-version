"""Add cute Blub stack animations (stack_idle, hop_on, hop_off) to blub.animation.json."""
import json
from pathlib import Path

ANIM_PATH = Path(__file__).resolve().parents[2] / "src/main/resources/assets/pysift/geckolib/animations/entity/blub.animation.json"
doc = json.loads(ANIM_PATH.read_text(encoding="utf-8"))
anims = doc["animations"]

anims["animation.blub.stack_idle"] = {
    "loop": True,
    "animation_length": 1.6,
    "bones": {
        "body": {
            "rotation": {
                "0.0": [0, 0, -4],
                "0.4": [3, 0, 0],
                "0.8": [0, 0, 4],
                "1.2": [-3, 0, 0],
                "1.6": [0, 0, -4],
            },
            "position": {
                "0.0": [0, 0, 0],
                "0.4": [0, 0.35, 0],
                "0.8": [0, 0, 0],
                "1.2": [0, 0.35, 0],
                "1.6": [0, 0, 0],
            },
        },
        "left_ear": {
            "rotation": {"0.0": [0, 0, 8], "0.8": [0, 0, -6], "1.6": [0, 0, 8]},
        },
        "right_ear": {
            "rotation": {"0.0": [0, 0, -8], "0.8": [0, 0, 6], "1.6": [0, 0, -8]},
        },
    },
}

anims["animation.blub.hop_on"] = {
    "animation_length": 0.65,
    "bones": {
        "body": {
            "position": {
                "0.0": [0, 0, 0],
                "0.18": [0, -1.2, 0],
                "0.35": [0, 4.5, 0],
                "0.52": [0, -0.8, 0],
                "0.65": [0, 0, 0],
            },
            "scale": {
                "0.0": [1, 1, 1],
                "0.18": [1.18, 0.78, 1.18],
                "0.35": [0.86, 1.24, 0.86],
                "0.52": [1.16, 0.82, 1.16],
                "0.65": [1, 1, 1],
            },
            "rotation": {
                "0.0": [0, 0, 0],
                "0.18": [12, 0, 0],
                "0.35": [-18, 0, 0],
                "0.65": [0, 0, 0],
            },
        },
        "left_ear": {
            "rotation": {"0.0": [0, 0, 0], "0.18": [-20, 0, 14], "0.35": [28, 0, -10], "0.65": [0, 0, 0]},
        },
        "right_ear": {
            "rotation": {"0.0": [0, 0, 0], "0.18": [-20, 0, -14], "0.35": [28, 0, 10], "0.65": [0, 0, 0]},
        },
    },
}

anims["animation.blub.hop_off"] = {
    "animation_length": 0.60,
    "bones": {
        "body": {
            "position": {
                "0.0": [0, 0, 0],
                "0.16": [0, -1.1, 0],
                "0.34": [0, 3.8, -1.5],
                "0.60": [0, 0, 0],
            },
            "scale": {
                "0.0": [1, 1, 1],
                "0.16": [1.16, 0.80, 1.16],
                "0.34": [0.88, 1.20, 0.88],
                "0.60": [1, 1, 1],
            },
            "rotation": {
                "0.0": [0, 0, 0],
                "0.16": [15, 0, 0],
                "0.34": [-22, 0, 0],
                "0.60": [0, 0, 0],
            },
        },
        "left_ear": {
            "rotation": {"0.0": [0, 0, 0], "0.16": [-18, 0, 16], "0.34": [32, 0, -14], "0.60": [0, 0, 0]},
        },
        "right_ear": {
            "rotation": {"0.0": [0, 0, 0], "0.16": [-18, 0, -16], "0.34": [32, 0, 14], "0.60": [0, 0, 0]},
        },
    },
}

ANIM_PATH.write_text(json.dumps(doc, indent=2), encoding="utf-8")
print("Updated blub.animation.json with stack_idle, hop_on, hop_off")
