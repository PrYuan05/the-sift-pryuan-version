"""Generate the 6 new Living Sift advancements under data/pysift/advancement/story/
and merge bilingual en_us / zh_tw translations cleanly.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "src/main/resources/assets/pysift"
D = ROOT / "src/main/resources/data/pysift"


def wj(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def impossible_adv(adv_id: str, parent: str, icon: str, frame="task", hidden=False):
    return {
        "parent": parent,
        "criteria": {"done": {"trigger": "minecraft:impossible"}},
        "display": {
            "icon": {"id": icon},
            "title": {"translate": f"advancements.pysift.story.{adv_id}.title"},
            "description": {"translate": f"advancements.pysift.story.{adv_id}.description"},
            "frame": frame,
            "show_toast": True,
            "announce_to_chat": frame in ("goal", "challenge"),
            "hidden": hidden,
        },
    }


def main():
    advs = {
        "blub_tower": impossible_adv(
            "blub_tower", "pysift:progression/root", "pysift:blub_jelly_lamp", frame="task"
        ),
        "warm_nuzzle": impossible_adv(
            "warm_nuzzle", "pysift:progression/root", "pysift:soul_berries", frame="task"
        ),
        "sift_rainbow_nuzzle": impossible_adv(
            "sift_rainbow_nuzzle", "pysift:story/warm_nuzzle", "pysift:teal_wool", frame="goal"
        ),
        "mini_choir": impossible_adv(
            "mini_choir", "pysift:progression/eight_songs", "pysift:soul_wind_chime", frame="goal"
        ),
        "baby_collection": {
            "parent": "pysift:story/warm_nuzzle",
            "criteria": {
                mob: {"trigger": "minecraft:impossible"}
                for mob in ("nuzzle", "slabber", "echo_golem", "lootkin", "blub")
            },
            "display": {
                "icon": {"id": "pysift:soul_crystal_block"},
                "title": {"translate": "advancements.pysift.story.baby_collection.title"},
                "description": {"translate": "advancements.pysift.story.baby_collection.description"},
                "frame": "challenge",
                "show_toast": True,
                "announce_to_chat": True,
                "hidden": False,
            },
        },
        "living_landmarks": {
            "parent": "pysift:progression/root",
            "criteria": {
                s: {
                    "trigger": "minecraft:location",
                    "conditions": {
                        "player": {
                            "type": "minecraft:entity_properties",
                            "entity": "this",
                            "predicate": {
                                "minecraft:location": {
                                    "structures": f"pysift:{s}"
                                }
                            },
                        }
                    },
                }
                for s in ("blub_hot_spring", "singer_pavilion", "lootkin_burrow")
            },
            "display": {
                "icon": {"id": "pysift:echo_brazier"},
                "title": {"translate": "advancements.pysift.story.living_landmarks.title"},
                "description": {"translate": "advancements.pysift.story.living_landmarks.description"},
                "frame": "goal",
                "show_toast": True,
                "announce_to_chat": True,
                "hidden": False,
            },
        },
    }

    for adv_id, doc in advs.items():
        wj(D / f"advancement/story/{adv_id}.json", doc)

    en_add = {
        "advancements.pysift.story.blub_tower.title": "Tower of Blubs!",
        "advancements.pysift.story.blub_tower.description": "Spot a natural 4-Blub tower stacked high in The Sift.",
        "advancements.pysift.story.warm_nuzzle.title": "Fluffy Warmth",
        "advancements.pysift.story.warm_nuzzle.description": "Receive a cozy nuzzle from a Baby Nuzzle.",
        "advancements.pysift.story.sift_rainbow_nuzzle.title": "Sift Rainbow Ranch",
        "advancements.pysift.story.sift_rainbow_nuzzle.description": "Dye a Nuzzle with one of The Sift's 9 unique colors.",
        "advancements.pysift.story.mini_choir.title": "Pocket Choir",
        "advancements.pysift.story.mini_choir.description": "Ring a Tuning Fork to harmonize 3 or more Singers at once.",
        "advancements.pysift.story.baby_collection.title": "Sift Nursery",
        "advancements.pysift.story.baby_collection.description": "Breed all 5 friendly mobs: Nuzzle, Slabber, Echo Golem, Lootkin, and Blub.",
        "advancements.pysift.story.living_landmarks.title": "Springs, Chimes & Burrows",
        "advancements.pysift.story.living_landmarks.description": "Discover a Blub Hot Spring, an Ancient Singer Pavilion, and a Lootkin Burrow.",
    }
    zh_add = {
        "advancements.pysift.story.blub_tower.title": "疊高高！",
        "advancements.pysift.story.blub_tower.description": "親眼目睹 4 隻自然疊成高塔的噗魯怪。",
        "advancements.pysift.story.warm_nuzzle.title": "毛茸茸的暖意",
        "advancements.pysift.story.warm_nuzzle.description": "被一隻小親暱獸主動蹭蹭撒嬌。",
        "advancements.pysift.story.sift_rainbow_nuzzle.title": "隙浮彩虹牧場",
        "advancements.pysift.story.sift_rainbow_nuzzle.description": "用任一種隙浮專屬 9 色染料為親暱獸染色。",
        "advancements.pysift.story.mini_choir.title": "小小合唱團",
        "advancements.pysift.story.mini_choir.description": "敲響調音叉讓 3 隻以上歌者同時共鳴合唱。",
        "advancements.pysift.story.baby_collection.title": "全員寶寶圖鑑",
        "advancements.pysift.story.baby_collection.description": "繁殖出全部 5 種友善生物幼體（親暱獸、泥板獸、迴音傀儡、藏寶小鬼、噗魯怪）。",
        "advancements.pysift.story.living_landmarks.title": "靈魂溫泉巡禮",
        "advancements.pysift.story.living_landmarks.description": "探索全部 3 座小型地標：噗魯怪靈液溫泉池、古老歌者涼亭與藏寶小鬼秘密樹洞。",
    }

    for fname, additions in (("en_us.json", en_add), ("zh_tw.json", zh_add)):
        lp = A / "lang" / fname
        doc = json.loads(lp.read_text(encoding="utf-8"))
        doc.update(additions)
        wj(lp, doc)

    print("ALL 6 LIVING SIFT ADVANCEMENTS & TRANSLATIONS GENERATED!")


if __name__ == "__main__":
    main()
