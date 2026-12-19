"""Insert / refresh the "ของ Unique" section (#uniques) in build guides.

Two groups per build: unique weapons (PICKS) and unique armour + accessories (GEAR_PICKS).
Data: knowledge/data/raw/mobalytics-unique-weapons.json and mobalytics-unique-armour-accessories.json.
Edit PICKS / GEAR_PICKS below and re-run:  python -I knowledge/tools/add_unique_section.py
Icons must exist in assets/icons/<Name>-unique-icon-mobalytics.png.
"""
import html
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ITEMS = {}
for _f in ("mobalytics-unique-weapons.json", "mobalytics-unique-armour-accessories.json"):
    for _i in json.loads((ROOT / "knowledge/data/raw" / _f).read_text(encoding="utf-8")):
        ITEMS.setdefault(_i["slug"], _i)

CLS_TH = {"Staves": "Staff", "Wands": "Wand", "Two Hand Swords": "ดาบสองมือ", "One Hand Swords": "ดาบมือเดียว", "Body Armours": "ชุดเกราะ", "Helmets": "หมวก",
          "Gloves": "ถุงมือ", "Boots": "รองเท้า", "Rings": "แหวน", "Amulets": "สร้อยคอ", "Belts": "เข็มขัด",
          "Bucklers": "Buckler", "Foci": "Focus", "Tower Shields": "โล่"}

# guide file -> (intro, [(slug, stage, why, [key mods to show])], avoid note or None)
PICKS = {
    "flame-alchemist-stormweaver-guide.html": (
        "ได้ The Searing Touch ตั้งแต่ Act 2 ก็ใช้ยาวได้ ช่วงท้ายเกมเทียบกับ Staff rare ที่มี +Level ของ Fire Spell สูงๆ",
        [
            ("the-searing-touch", "เก็บเลเวล → กลางเกม (Lv16+)", "Spell ไฟแรงขึ้นมากตั้งแต่ต้นเกม ไฟลามไปตัวข้างๆ ให้ Snap ระเบิดได้ทั้งฝูง และแถมสกิล Solar Orb",
             ["(51-62)% more Spell Fire Damage", "100% increased Flammability Magnitude", "(10-20)% increased Cast Speed", "Ignites you inflict spread to other Enemies that stay within 1.5 metres for 0.5 seconds"]),
            ("ashcaller", "กลางเกม → Endgame (Lv45+)", "ทางเลือกสาย Wand + Focus เก็บ Fire Infusion ได้เพิ่ม 1 และ Fire Spell หลังได้ Infusion จะได้ Ancestral Boost",
             ["(49-59)% more Spell Fire Damage", "Gain 50% of Damage as Extra Fire Damage", "The next (2-3) Fire Spells you cast after gaining a Fire Infusion are Ancestrally Boosted", "+1 to maximum Fire Infusions"]),
        ],
        None,
    ),
    "thunder-breathing-master-at-arms-guide.html": (
        "ยังไม่มีดาบ unique สายฟ้าใน 1.0 จึงเลือกดาบที่มีดาเมจกายภาพสูง เพราะ Charged Slash เปลี่ยนกายภาพ 75% เป็นสายฟ้าให้เอง",
        [
            ("sable-edge", "Endgame", "ดาเมจกายภาพสูงมาก + เลเวลสกิลระยะประชิด +2–3 ทำให้ Charged Slash และ Rending Dash แรงขึ้นทั้งคู่ ดูดเลือดได้ด้วย",
             ["(250-350)% increased Physical Damage", "+(2-3) to Level of all Melee Skills", "+(20-30) to Strength and Dexterity", "25% increased Attack Speed while Leeching"]),
            ("edge-of-confluence", "กลางเกม (Lv27+)", "ดาบกายภาพ + ตีเร็วที่ใส่ได้ตั้งแต่ Lv27 ใช้ระหว่างรอ Sable Edge",
             ["(80-120)% increased Physical Damage", "(10-20)% increased Attack Speed"]),
            ("shiversting", "เก็บเลเวล (Lv5+)", "ดาบสองมือ unique ที่ใส่ได้เร็วสุด ดาเมจดีช่วงต้นเกม (ดาเมจน้ำแข็งที่ได้จะถูก Lightning Attunement ลดลง)",
             ["(60-90)% increased Physical Damage", "Adds (15-20) to (30-40) Cold Damage", "Cannot be Frozen"]),
        ],
        "<strong>Makoto</strong> ได้สกิล Perfect Draw (ท่าเก็บดาบแล้วชักพุ่ง ธีมตรงกับ Zenitsu ที่สุด) แต่แปลงดาเมจกายภาพของสกิลดาบ 73% เป็น Chaos ทำให้ทางสายฟ้าเสีย และ <strong>Oro's Sacrifice</strong> ไม่มีดาเมจกายภาพเลย → ไม่แนะนำทั้งคู่",
    ),
    "tenno-heika-banzai-duelist-guide.html": (
        "บิลด์นี้ผ่าบอสด้วย Worldcutter (ดาเมจกายภาพ) + แช่แข็งล็อกบอส จึงเลือกดาบสองมือที่แรงหรือช่วยแช่แข็ง",
        [
            ("sable-edge", "Endgame", "ดาเมจกายภาพสูงสุดในดาบสองมือ unique + เลเวลสกิลระยะประชิด +2–3 ทำให้ Worldcutter และ Cyclone แรงขึ้นมาก",
             ["(250-350)% increased Physical Damage", "+(2-3) to Level of all Melee Skills", "+(20-30) to Strength and Dexterity"]),
            ("agnar", "เก็บเลเวล (Lv9+)", "ดาเมจน้ำแข็งเพิ่มตามเลเวลตัวละคร + ติดคริง่าย ช่วยแช่แข็งบอสตามธีมบิลด์",
             ["Hits with this Weapon have (2-4) to (5-7) Added Cold Damage per Player Level", "+(5-8)% to Critical Hit Chance", "Hits with this Weapon Penetrate 50% Cold Resistance against Frozen Enemies"]),
            ("shiversting", "เก็บเลเวล (Lv5+)", "แช่แข็งไวขึ้น 50% + ได้สกิล Arctic Cyclone ใช้ช่วง Act แรกก่อนได้ Worldcutter",
             ["Grants Skill: Level 2 Arctic Cyclone", "50% increased Freeze Buildup", "Cannot be Frozen"]),
        ],
        None,
    ),
    "kokuto-yoru-monk-chayula-guide.html": (
        "บิลด์นี้ใช้ดาบสองมือสาย Chaos ปั่น Cyclone ดาบที่แปลงดาเมจเป็น Chaos ได้จึงตรงที่สุด",
        [
            ("makoto", "Endgame", "สกิลดาบแปลงดาเมจกายภาพ 73% เป็น Chaos ตรงกับธีมบิลด์ + ดาเมจกายภาพและความเร็วโจมตีสูง",
             ["Sword Skills Convert 73% of Physical Damage to Chaos Damage", "(300-350)% increased Physical Damage", "(13-23)% increased Attack Speed", "Gain 1 Entropic Wasting every 1 seconds if you haven't Perfectly Timed a Skill Recently"]),
            ("sable-edge", "Endgame (ทางเลือก)", "ถ้ายังจับจังหวะ Perfect Timing ไม่ได้ ใช้ตัวนี้แทน ได้เลเวลสกิลระยะประชิด +2–3 และดูดเลือด (เสียความเป็น Chaos)",
             ["(250-350)% increased Physical Damage", "+(2-3) to Level of all Melee Skills"]),
            ("edge-of-confluence", "กลางเกม (Lv27+)", "ดาบกายภาพ + ตีเร็ว ใช้ปั่น Cyclone ระหว่างเก็บเลเวล",
             ["(80-120)% increased Physical Damage", "(10-20)% increased Attack Speed"]),
        ],
        "<strong>Makoto</strong>: ถ้าไม่ได้ใช้สกิลแบบ Perfect Timing นานๆ จะสะสม Entropic Wasting (โดนดาเมจ Chaos 100/วิ ต่อ stack) → ต้องกดสกิลที่มี Perfect Timing เป็นระยะ หรือเล่นแบบ Low Life",
    ),
    "soulreaver-lich-1h-sword-guide.html": (
        "บิลด์นี้ถือดาบมือเดียว + Focus และทำดาเมจ Chaos จึงเลือกดาบมือเดียวที่ให้ดาเมจ Chaos",
        [
            ("benevolence", "Endgame", "ดาเมจ Chaos ก้อนใหญ่ในตัวดาบ + ได้สกิล Tear Through Reality (พุ่งฟัน ถ้าใช้ใน Ready Stance จะฉีกมิติปล่อยเปลวไฟ Chaos)",
             ["Adds (73-157) to (271-367) Chaos damage", "+(10-15)% to Critical Hit Chance", "Grants Skill: Level 13 Tear Through Reality", "Chaos Incarnate"]),
            ("requiem", "Endgame (ทางเลือก)", "ตีโดนแล้วได้ Rage และได้ดาเมจ Chaos เพิ่มตาม Rage ที่มี",
             ["Grants (2-3) Rage on Hit", "Gains 1 to 2 Added Chaos damage per Rage"]),
            ("bluetongue", "เก็บเลเวล (Lv1+)", "ใส่ได้ตั้งแต่ Lv1 ตีเร็ว ติดคริง่าย และใช้สกิลดาบได้แม้มานาไม่พอ",
             ["Adds (6-8) to (10-12) Physical Damage", "+10% to Critical Hit Chance", "Insufficient Mana doesn't prevent your Sword Skills"]),
        ],
        None,
    ),
    "amazon-crit-bleed-sword-guide.html": (
        "บิลด์นี้เน้นคริ + เลือดไหล ใช้ได้ทั้งดาบสองมือ และดาบมือเดียว + Buckler",
        [
            ("sable-edge", "Endgame (2H)", "เลือดไหลทำดาเมจเร็วขึ้น 100% + ดาเมจกายภาพสูง + เลเวลสกิลระยะประชิด +2–3 ตรงกับบิลด์ที่สุด",
             ["Bleeding you inflict deals damage 100% faster", "(250-350)% increased Physical Damage", "+(2-3) to Level of all Melee Skills"]),
            ("agnar", "เก็บเลเวล (2H, Lv9+)", "ติดคริง่ายและคริแรงขึ้น ดูดเลือดในตัว ใช้ช่วงกลางเกม",
             ["+(5-8)% to Critical Hit Chance", "+(10-20)% to Critical Damage Bonus", "Leeches (8-12)% of Physical Damage as Life"]),
            ("bluetongue", "เก็บเลเวล (1H, Lv1+)", "สำหรับสาย 1H + Buckler ใส่ได้ตั้งแต่ Lv1 คริ +10% และตีเร็ว",
             ["Adds (6-8) to (10-12) Physical Damage", "+10% to Critical Hit Chance", "10% increased Attack Speed"]),
        ],
        None,
    ),
    "black-swordsman-warbringer-dual-guide.html": (
        "ช่วงแรกถือดาบมือเดียว 2 เล่ม พอเอา Giant's Blood (Act 5) เปลี่ยนเป็นดาบสองมือ 2 เล่ม: เล่มดำ = Elucidator, เล่มฟ้า = Dark Repulser",
        [
            ("sable-edge", "Endgame · Elucidator", "เลือดไหลทำดาเมจเร็วขึ้น 100% + เลเวลสกิลระยะประชิด +2–3 + ดูดเลือด ตรงกับบิลด์ที่สุด (ต้องมี Str 252 เมื่อใช้ Giant's Blood)",
             ["Bleeding you inflict deals damage 100% faster", "(250-350)% increased Physical Damage", "+(2-3) to Level of all Melee Skills", "+(20-30) to Strength and Dexterity"]),
            ("edge-of-confluence", "Act 5+ (Giant's Blood) · Dark Repulser", "ดาบสองมือเล่มแรกหลังเอา Giant's Blood (ต้องมี Str 99) ดาเมจกายภาพ + ตีเร็ว",
             ["(80-120)% increased Physical Damage", "(10-20)% increased Attack Speed"]),
            ("elysium", "กลางเกม (1H, Lv27+)", "ดาบมือเดียวช่วงก่อน Giant's Blood: AoE กว้าง ตีเร็ว และ Break Armour ทุกครั้งที่ตีโดน เข้ากับ Anvil's Weight",
             ["Breaks (100-150) Armour on Hit", "(20-30)% increased Area of Effect", "(10-15)% increased Attack Speed", "Gain Sand-Ingrained after using a Skill from Ready Stance"]),
        ],
        "<strong>Hiltless</strong> (2H, Lv27) ดาเมจสูงแต่ทำให้เสียเลือด 8% ทุกครั้งที่โจมตี ถ้าใช้คู่กับ Berserk จะบางเกินไป → ใช้ Edge of Confluence แทน",
    ),
    "blood-hunter-witchhunter-spear-guide.html": (
        "ใช้หอกที่ดาเมจกายภาพสูงเป็นหลัก เพราะเลือดไหลคิดจากดาเมจกายภาพ ช่วงท้ายเกมหอก rare ที่ % Phys สูง + Attack Speed แรงกว่า unique",
        [
            ("chainsting", "เก็บเลเวล (Lv10+)", "ดาเมจกายภาพสูงสำหรับช่วงต้นเกม + ตีเร็ว + แม่นยำ",
             ["Adds (13-17) to (22-28) Physical Damage", "10% increased Attack Speed", "+(100-150) to Accuracy Rating"]),
            ("saithas-spear", "กลางเกม (Lv33+)", "เลือดไหลทำดาเมจเร็วขึ้น และมีโอกาส Aggravate เลือดไหลให้แรงขึ้นทุกครั้งที่ตี ดาเมจไฟบนหอกไม่ช่วยเลือดไหล จึงเปลี่ยนเมื่อเจอหอก rare ที่กายภาพสูงกว่า",
             ["(25-40)% chance to Aggravate Bleeding on Hit", "(15-25)% chance to inflict Bleeding on Hit", "Adds (14-26) to (27-32) Physical Damage", "Adds (33-41) to (47-53) Fire Damage"]),
        ],
        "<strong>Skysliver</strong> ไม่มีดาเมจกายภาพ ทำเลือดไหลไม่ได้ผล · <strong>Tyranny's Grip</strong> ดาเมจสูงแต่ตีช้าลงและดันมอนกระเด็นหนี",
    ),
}


# guide file -> ([(slug, stage, why, [key mods])], avoid note or None) — armour + accessories
GEAR_PICKS = {
    "flame-alchemist-stormweaver-guide.html": (
        [
            ("cracklecreep", "เก็บเลเวล (Lv8+) · แหวน", "ไฟลามไปตัวข้างๆ เอง ทำให้ Snap มีเชื้อระเบิดทั้งฝูงตั้งแต่ Act 1",
             ["Ignites you inflict spread to other Enemies that stay within 1.5 metres for 0.5 seconds", "(20-30)% increased Fire Damage", "(20-30)% increased Mana Regeneration Rate"]),
            ("candlemaker", "เก็บเลเวล (Lv12+) · ถุงมือ", "ไฟแรงขึ้นและจุดไฟติดง่ายขึ้น 2 เท่า ต้องเติม Cold Resist จากชิ้นอื่น",
             ["(30-50)% increased Fire Damage", "Flammability Magnitude is doubled", "(50-80)% increased Energy Shield", "(-20--10)% to Cold Resistance"]),
            ("leopolds-applause", "Endgame (Lv54+) · ถุงมือ", "เจาะ Resist ธาตุและให้ ES + mana ใช้แทน Candlemaker",
             ["Damage Penetrates 10% Elemental Resistances", "(60-100)% increased Energy Shield", "+(60-100) to maximum Mana"]),
            ("silks-of-veneration", "Endgame (Lv67+) · ชุดเกราะ", "เก็บ Infusion ทุกธาตุได้เพิ่ม 1 + ES สูง + Spirit",
             ["(150-200)% increased Energy Shield", "+(30-50) to Spirit", "(30-50)% increased Energy Shield Recharge Rate"]),
        ],
        "<strong>Blueflame Bracers</strong> (ถุงมือ) เปลี่ยน Fire Damage ทั้งหมดเป็น Cold ทำให้โบนัสไฟทั้งบิลด์ใช้ไม่ได้",
    ),
    "thunder-breathing-master-at-arms-guide.html": (
        [
            ("daressos-defiance", "Endgame · ชุดเกราะ", "โดนตีแล้วได้ Glory ทำให้กด Shock and Awe ได้บ่อยขึ้น + Armour/Evasion และ Str/Dex ตรงกับ Duelist",
             ["Generate 1 Glory when Hit by an Enemy", "(120-160)% increased Armour and Evasion", "+(10-20) to Strength and Dexterity"]),
            ("levinstone", "ทุกช่วง (Lv16+) · แหวน", "Shock ติดง่ายและแรงขึ้น + สายฟ้าที่ Charged Slash ยิงออกไปเด้งเพิ่ม 1 ครั้ง",
             ["(10-20)% increased chance to Shock", "Lightning Skills Chain +1 times", "(10-20)% increased Magnitude of Shock you inflict"]),
            ("fellflight", "กลางเกม (Lv42+) · สร้อยคอ", "เพิ่มดาเมจสายฟ้าให้ทุก Attack + โอกาส Shock และได้ค่า attribute ทุกตัว",
             ["Adds 1 to (17-21) Lightning damage to Attacks", "(20-30)% increased chance to Shock", "+(5-7) to all Attributes"], 42),
            ("wake-of-destruction", "เก็บเลเวล (Lv16+) · รองเท้า", "เดินแล้วทิ้งพื้น Shocked Ground (ศัตรูที่ยืนบนพื้นนี้ติด Shock) + ดาเมจสายฟ้าเพิ่มให้ Attack",
             ["Adds 1 to (30-50) Lightning damage to Attacks", "Drop Shocked Ground while moving, lasting 8 seconds", "10% increased Movement Speed"]),
        ],
        None,
    ),
    "tenno-heika-banzai-duelist-guide.html": (
        [
            ("caged-mammoth", "Endgame · ถุงมือ", "ได้ Glory เร็วขึ้น ทำให้เรียก Liberator's Chariot ได้บ่อยขึ้น + ดาเมจกายภาพเพิ่มให้ Attack",
             ["(20-30)% increased Glory generation", "Adds 10 to 15 Physical Damage to Attacks", "(80-110)% increased Armour"]),
            ("deidbell", "กลางเกม (Lv33+) · หมวก", "Intimidate ร้องเร็วขึ้นและวงกว้างขึ้น + ระเบิดศพรอบตัว",
             ["(20-30)% increased Warcry Speed", "Warcry Skills have (20-30)% increased Area of Effect", "Warcries Explode Corpses dealing 10% of their Life as Physical Damage"]),
            ("dreadroar", "กลางเกม (Lv42+) · สร้อยคอ", "สตันง่ายขึ้น + ดาเมจกายภาพและเลือดเพิ่ม เข้ากับคอมโบคำราม + Rage",
             ["(30-40)% increased Stun Buildup", "Adds (8-13) to (17-22) Physical Damage to Attacks", "+(60-80) to maximum Life"], 42),
            ("grip-of-winter", "เก็บเลเวล (Lv11+) · ถุงมือ", "แช่แข็งไวขึ้น 40–50% ช่วยล็อกบอสช่วงต้นเกม",
             ["(40-50)% increased Freeze Buildup", "Adds (3-5) to (6-8) Cold damage to Attacks"]),
        ],
        None,
    ),
    "kokuto-yoru-monk-chayula-guide.html": (
        [
            ("ghostwrithe", "ทุกช่วง (Lv1+) · ชุดเกราะ", "แปลงเลือด 35% เป็น Energy Shield + กัน Chaos สูง ตรงกับสาย ES + HP",
             ["35% of Maximum Life Converted to Energy Shield", "+100 to maximum Energy Shield", "+(29-37)% to Chaos Resistance"]),
            ("horrors-flight", "Endgame (Lv65+) · ถุงมือ", "เพิ่มดาเมจ Chaos ให้ทุก Attack + ตีเร็วขึ้น 7–17%",
             ["Adds (19-23) to (31-37) Chaos Damage to Attacks", "(7-17)% increased Attack Speed", "(200-300)% increased Evasion Rating"], 65),
            ("blackheart", "เก็บเลเวล · แหวน", "แหวนราคาถูก เพิ่มดาเมจ Chaos ให้ Attack + ฟื้นเลือด",
             ["Adds (4-6) to (8-10) Chaos Damage to Attacks", "(3-6) Life Regeneration per second"]),
        ],
        "<strong>Ming's Heart</strong> (แหวน) ให้ดาเมจ Chaos เพิ่ม 30–40% แต่เลือดลด 20% และเกราะ/ES ลด 30% → ใช้ได้เมื่อตัวละครถึกพอแล้วเท่านั้น",
    ),
    "soulreaver-lich-1h-sword-guide.html": (
        [
            ("cospris-will", "Endgame (Lv73+) · ชุดเกราะ", "ได้ Withering Presence Lv17 ฟรี + คำสาป (Despair) ไม่มีวันหมดเวลาและติดศัตรู Hexproof ได้ ตรงกับบิลด์ที่สุด",
             ["Grants Skill: Level 17 Withering Presence", "Curses you inflict have infinite Duration", "Curses you inflict can affect Hexproof Enemies", "Withered you inflict has infinite Duration"]),
            ("ghostwrithe", "เก็บเลเวล (Lv1+) · ชุดเกราะ", "แปลงเลือด 35% เป็น Energy Shield + กัน Chaos ใช้ก่อนได้ Cospri's Will",
             ["35% of Maximum Life Converted to Energy Shield", "+(29-37)% to Chaos Resistance"]),
            ("blackheart", "เก็บเลเวล · แหวน", "เพิ่มดาเมจ Chaos ให้ทุก Attack (Slicing Winds / Earthrend)",
             ["Adds (4-6) to (8-10) Chaos Damage to Attacks", "(3-6) Life Regeneration per second"]),
        ],
        "<strong>Ming's Heart</strong> (แหวน) ให้ดาเมจ Chaos เพิ่ม 30–40% แต่เลือดลด 20% และ ES ลด 30% → ไม่แนะนำสำหรับมือใหม่",
    ),
    "amazon-crit-bleed-sword-guide.html": (
        [
            ("the-smiling-knight", "กลางเกม (Lv26+) · หมวก", "คริใส่ศัตรูแล้วทำให้เลือดไหล Aggravate (เลือดไหลแรงเต็มที่แม้ศัตรูไม่ขยับ) + คริง่ายขึ้น ตรงกับบิลด์ที่สุด",
             ["Aggravate Bleeding on targets you Critically Hit with Attacks", "(15-25)% increased Critical Hit Chance", "(150-200)% increased Armour and Evasion"]),
            ("maligaros-virtuosity", "Endgame · ถุงมือ", "คริแรงคงที่ 250% + คริง่ายขึ้นและตีเร็วขึ้น ใส่แล้วให้ถอด support Supercritical เพราะโบนัสคริถูกล็อกไว้ที่ 250%",
             ["Your Critical Damage Bonus is 250%", "(20-30)% increased Critical Hit Chance", "5% increased Attack Speed"]),
            ("reins-of-the-lord", "Endgame (Lv60+) · สร้อยคอ", "เลือดไหลแรงขึ้น 20–30% + เลือดเพิ่ม 175–225 ⚠️ ทุกครั้งที่เสียเลือดจะติด Corrupted Blood (เสียเลือดต่อเนื่อง) ลองกับมอนง่ายก่อน",
             ["(20-30)% increased Magnitude of Bleeding you inflict", "+(175-225) to maximum Life", "Losing Life causes you to gain that much Corrupted Blood"]),
            ("venopuncture", "กลางเกม → Endgame (Lv36+) · แหวน", "เลือดไหลแรงขึ้น + ดาเมจกายภาพและ Str เพิ่ม",
             ["(15-25)% increased Magnitude of Bleeding you inflict", "Adds (5-7) to (9-13) Physical Damage to Attacks", "+(20-30) to Strength"], 36),
        ],
        None,
    ),
    "black-swordsman-warbringer-dual-guide.html": (
        [
            ("jarngreipr", "บังคับตลอดเกม (Lv6+) · ถุงมือ", "Str ใช้แทน attribute อื่นของอาวุธและสกิลระยะประชิดได้ → ใช้คู่กับ Giant's Blood ด้วย Str ตัวเดียว",
             ["Strength can satisfy other Attribute Requirements of Melee Weapons and Melee Skills", "Adds (2-3) to (5-6) Physical Damage to Attacks", "(4-8)% increased Attack Speed", "+(30-50) to maximum Life"]),
            ("meginords-girdle", "กลางเกม → Endgame (Lv40+) · เข็มขัด", "Str +40–50 ช่วยไล่ Str ให้ถึงเกณฑ์ Giant's Blood และ Berserk",
             ["+(40-50) to Strength", "Gain (5-30) Rage when any Life Flask effect ends if you have at least 200 Strength"], 40),
            ("bristleboar", "เก็บเลเวล (Lv1+) · ชุดเกราะ", "Rage สูงสุดเพิ่ม + ได้ Rage เมื่อโดนตี + ฟื้นเลือดตาม Rage เข้ากับ Berserk",
             ["+(15-20) to Maximum Rage", "Gain 5 Rage when Hit by an Enemy", "Every Rage also grants 1 Life Regeneration per second"]),
            ("abyssus", "Act 6+ (Lv58) · หมวก", "Rage ทุกแต้มเพิ่มดาเมจกายภาพระยะประชิด (แลกกับโดนดาเมจกายภาพมากขึ้น)",
             ["Every Rage also grants 1 to 3 Added Physical Damage to Melee Attacks", "Every Rage also grants 1% increased physical Damage Taken", "(30-40)% increased Critical Hit Chance"]),
            ("blackheart", "ทุกช่วง · แหวน", "ตีโดนมีโอกาสทำให้ศัตรูติด Intimidate + ฟื้นเลือดช่วยชดเชย Berserk และไม่ขัดกับศพระเบิด (ถ้า Str ยังไม่ถึงเกณฑ์ ใช้แหวน rare +Str แทน)",
             ["25% chance to Intimidate Enemies for 4 seconds on Hit", "(3-6) Life Regeneration per second", "Adds (4-6) to (8-10) Chaos Damage to Attacks"]),
            ("reins-of-the-lord", "Endgame (Lv60+) · สร้อยคอ", "เลือดไหลแรงขึ้น 20–30% + เลือดเพิ่ม 175–225 ช่วยชดเชยเลือดที่หายไปจาก Giant's Blood ⚠️ ทุกครั้งที่เสียเลือดจะติด Corrupted Blood (เสียเลือดต่อเนื่อง) เสี่ยงมากถ้าเปิดคู่ Berserk ที่กินเลือดอยู่แล้ว",
             ["(20-30)% increased Magnitude of Bleeding you inflict", "+(175-225) to maximum Life", "Losing Life causes you to gain that much Corrupted Blood"]),
        ],
        "<strong>Venopuncture</strong> (แหวน) เลือดไหลแรงขึ้นก็จริง แต่ทำให้ศัตรูเลือดไหลที่ฆ่าแตกเป็นเสี่ยง (Shatter) น่าจะไม่เหลือศพให้ Warcaller's Bellow ระเบิด · <strong>Death Articulated</strong> (ถุงมือ) ทำให้ Rage ไม่ลดเลย ถ้าใช้คู่กับ Berserk จะเสียเลือดตลอดเวลา และถุงมือต้องเป็น Jarngreipr อยู่แล้ว",
    ),
    "blood-hunter-witchhunter-spear-guide.html": (
        [
            ("belly-of-the-beast", "กลางเกม → Endgame (Lv33+) · ชุดเกราะ", "หัวใจความอึด: ขวดเลือดฟื้นทันที + เลือดเยอะ + เกราะ",
             ["Life Recovery from Flasks is instant", "Life Recovery from Flasks can Overflow Maximum Life", "+(100-150) to maximum Life", "(100-150)% increased Armour and Evasion"]),
            ("keelhaul", "ใช้คู่ Belly of the Beast · เข็มขัด", "ขวดเติม charge เองตลอดเวลา ขวดเลือดที่ฟื้นช้าลงไม่น่ามีผลเมื่อใช้คู่ Belly (ยังไม่ได้ทดสอบในเกม) แต่ขวด mana จะฟื้นช้าลงครึ่งหนึ่ง",
             ["Life Flasks gain (1-2) charges per Second", "Mana Flasks gain (1-2) charges per Second", "50% reduced Flask Life Recovery rate", "50% reduced Flask Mana Recovery rate", "Trigger Geyser Skill when you use a Flask"]),
            ("deathblow", "กลางเกม (Lv33+) · ถุงมือ", "ทุกท่าเชือดศัตรูเลือดน้อยได้ + ฟื้นเลือดและ mana ทุกครั้งที่ฆ่า ใน 1.0 ฆ่า Rare/Unique แล้วสะสม Reaper's Touch ไว้เชือดมอนธรรมดาและ Magic ได้ทันทีไม่ว่าเลือดเหลือเท่าไร",
             ["Culling Strike", "Gain 1 Reaper's Touch per Power of slain Rare or Unique Enemies", "Gain (20-30) Life per enemy killed", "Gain (20-30) Mana per enemy killed", "(5-10)% increased Attack Speed"]),
            ("venopuncture", "กลางเกม → Endgame (Lv36+) · แหวน", "เลือดไหลแรงขึ้น + ดาเมจกายภาพ (บิลด์นี้ไม่มีสกิลที่ใช้ศพ จึงไม่เสียอะไรจาก Shatter)",
             ["(15-25)% increased Magnitude of Bleeding you inflict", "Adds (5-7) to (9-13) Physical Damage to Attacks", "+(20-30) to Strength"], 36),  # level from poe2db; the Mobalytics dump is missing or lower for some items
            ("reins-of-the-lord", "Endgame (Lv60+) · สร้อยคอ", "เลือดสูงสุดเพิ่มมาก + เลือดไหลแรงขึ้น + เกราะ ⚠️ ทุกครั้งที่เสียเลือดจะติด Corrupted Blood (เสียเลือดต่อเนื่อง) ลองกับมอนง่ายก่อน ถ้าเลือดไหลไม่หยุดให้ใช้สร้อย rare แทน",
             ["+(175-225) to maximum Life", "(20-30)% increased Magnitude of Bleeding you inflict", "(25-50)% increased Armour", "Losing Life causes you to gain that much Corrupted Blood", "When Corrupted Blood reaches half your maximum Life, remove it to gain Petrified Blood"]),
        ],
        "<strong>Atziri's Acuity</strong> (ถุงมือ) ให้ Vaal Pact ทำให้ขวดยาฟื้นเลือดไม่ได้ · <strong>Kaom's Heart</strong> (ชุดเกราะ) เลือด +1500 แต่ไม่มี Spirit จะเสีย Herald of Blood และ War Banner",
    ),
}


def req_parts(item):
    req = dict(p.split(":") for p in item["req"].split(",") if p)
    lv = req.get("level", "1")
    attrs = " · ".join(f"{k.capitalize()} {v}" for k, v in req.items() if k != "level")
    return lv, attrs


def icon_name(item):
    return item["name"].replace("'", "").replace(" ", "-").capitalize() + "-unique-icon-mobalytics.png"


def icon_size(item):
    with open(ROOT / "assets/icons" / icon_name(item), "rb") as fh:
        w, h = struct.unpack(">II", fh.read(24)[16:24])
    scale = min(64 / w, 80 / h)
    return round(w * scale), round(h * scale)


def card(slug, stage, why, mods, min_level=None):
    it = ITEMS[slug]
    iw, ih = icon_size(it)
    lv, attrs = req_parts(it)
    lv = min_level or lv
    e = lambda s: html.escape(s, quote=True)
    cls_th = CLS_TH.get(it["cls"], it["cls"])
    req = [f"ตัวละคร Lv{lv}+"] + ([attrs] if attrs else []) + [f"ฐาน: {it['base']} ({it['cls']})", f"ช่วงที่ใช้: {stage}", "หาได้จากการดรอป หรือซื้อในตลาด (Trade)"]
    implicit = [m for m in (it.get("implicit") or []) if m]
    tip_desc = why
    lis = "".join(f"<li>{e(m)}</li>" for m in mods)
    impl = f'<div class="uq-impl">Implicit: {e(" / ".join(implicit))}</div>' if implicit else ""
    return (
        f'<div class="card unique-card">'
        f'<div class="uq-head" data-tip-title="{e(it["name"])}" data-tip-req="{e("|".join(req))}" data-tip-type="Unique · {e(cls_th)} · {e(it["base"])}" data-tip-desc="{e(tip_desc)}">'
        f'<img class="uq-icon" src="../assets/icons/{icon_name(it)}" alt="{e(it["name"])}" width="{iw}" height="{ih}">'
        f'<div><div class="uq-name">{e(it["name"])}</div><div class="uq-base">{e(it["base"])} · Lv{lv}+</div><span class="uq-stage">{e(stage)}</span></div></div>'
        f'<p>{e(why)}</p>{impl}<ul class="uq-mods">{lis}</ul></div>'
    )


def section(num, intro, picks, avoid, gear, gear_avoid):
    cards = "".join(card(*p) for p in picks)
    gcards = "".join(card(*p) for p in gear)
    notes = [n for n in (avoid, gear_avoid) if n]
    avoid_html = ('<div class="warn-box" style="margin-top:16px;"><h3>⚠️ ของ unique ที่ไม่แนะนำ / ข้อควรระวัง</h3><ul>'
                  + "".join(f"<li>{n}</li>" for n in notes) + '</ul></div>') if notes else ""
    return (
        f'<section id="uniques">\n'
        f'    <div class="sec-head"><div class="sec-title-wrap"><span class="sec-num">{num:02d}</span><h2>ของ Unique ที่เหมาะกับบิลด์</h2></div>'
        f'<span class="hover-hint">💡 ชี้ที่ชื่อไอเทมเพื่อดูเงื่อนไขการใส่</span></div>\n'
        f'    <h3 class="uq-group">⚔️ อาวุธ</h3>\n'
        f'    <p class="uq-intro">{html.escape(intro)}</p>\n'
        f'    <div class="grid-3">{cards}</div>\n'
        f'    <h3 class="uq-group">🛡️ ชุดเกราะ &amp; เครื่องประดับ</h3>\n'
        f'    <div class="grid-3">{gcards}</div>{avoid_html}\n'
        f'  </section>\n  '
    )


def main():
    only = sys.argv[1:]  # optional guide file names; default: all
    for fname, (intro, picks, avoid) in PICKS.items():
        if only and fname not in only:
            continue
        p = ROOT / "guides" / fname
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'<section id="uniques">.*?</section>\n  ', "", s, flags=re.S)
        s = s.replace('href="#uniques">5. อาวุธ Unique', 'href="#uniques">5. ของ Unique')
        if 'href="#uniques"' not in s:
            s = s.replace('<a class="nav-link" href="#play">5. วิธีเล่น</a>',
                          '<a class="nav-link" href="#uniques">5. ของ Unique</a>\n      <a class="nav-link" href="#play">6. วิธีเล่น</a>', 1)
            s = re.sub(r'(<section id="play">\s*<div class="sec-head"><div class="sec-title-wrap"><span class="sec-num">)05', r"\g<1>06", s, count=1)
        gear, gear_avoid = GEAR_PICKS[fname]
        s = s.replace('<section id="play">', section(5, intro, picks, avoid, gear, gear_avoid) + '<section id="play">', 1)
        assert s.count('id="uniques"') == 1, fname
        p.write_text(s, encoding="utf-8", newline="")
        print("ok", fname)


if __name__ == "__main__":
    main()
