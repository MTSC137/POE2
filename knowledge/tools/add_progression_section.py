"""Insert / refresh the act-by-act leveling section (#progress) in build guides.

Each build gets 8 stages: Act 1-6 of the 1.0 campaign, early endgame, late endgame.
COMMON holds campaign checkpoints shared by every build (from knowledge/guides/*.txt);
BUILDS holds the per-build plan. Edit and re-run:  python -I knowledge/tools/add_progression_section.py
Level ranges are approximate.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fill_tooltips as ft  # noqa: E402

TIERS = json.loads((ROOT / "knowledge/data/support-gem-tiers.json").read_text(encoding="utf-8"))

# (key, label, approximate level range)
STAGES = [
    ("a1", "Act 1", "Lv 1–14"),
    ("a2", "Act 2", "Lv 14–26"),
    ("a3", "Act 3", "Lv 26–38"),
    ("a4", "Act 4", "Lv 38–48"),
    ("a5", "Act 5", "Lv 48–57"),
    ("a6", "Act 6", "Lv 57–63"),
    ("e1", "Endgame ช่วงต้น", "Maps T1–T10 · Lv 63–80"),
    ("e2", "Endgame ช่วงท้าย", "T10+ / บอสใหญ่ · Lv 80+"),
]

# Campaign checkpoints every build should not miss (Mobalytics 1.0 campaign checklist + how-to-ascend).
COMMON = {
    "a1": [("The Kind in the Mist (Freythorn)", "+30 Spirit"), ("Cowbell (Hunting Grounds)", "+2 แต้ม"),
           ("ส่ง Una's Lute", "+2 แต้ม"), ("Candlemass (Ogham Manor)", "+20 Life")],
    "a2": [("Balbala (Traitor's Passage) → Trial of the Sekhemas", "Ascendancy รอบ 1"), ("Kabala (Keth)", "+2 แต้ม"),
           ("ศาล Garukhan", "+10% Lightning Res")],
    "a3": [("Xyclucian (Chimeral Wetlands) → Trial of Chaos", "Ascendancy รอบ 2"), ("Ignagduk (Azak Bog)", "+30 Spirit"),
           ("Venom Vial", "เลือกบัฟถาวร"), ("Flame Ritual (Azak Bog)", "ฟาร์ม exp ถึง ~Lv34")],
    "a4": [("Kaom's / Rakiata's Lesson", "เลือกบัฟถาวร"), ("Halls of the Dead ทำ 3 Test", "+5 attribute หรือ Resist"),
           ("Omniphobia และ Yama", "+2 แต้มต่อตัว"), ("Volcanic Warrens", "แหวนดี")],
    "a5": [("Blighted Crypt", "+40 Spirit"), ("The Cisterns", "+5% Life"), ("Grand Arena และ Den of Pleasure", "+2 แต้มต่อที่")],
    "a6": [("ฆ่า Oriana จบ campaign", "+2 แต้ม"), ("เก็บ Barya / Ultimatum ระดับ 60–74", "ไว้ทำ Ascendancy รอบ 3")],
    "e1": [("Barya / Ultimatum ระดับ 60–74", "Ascendancy รอบ 3"), ("คุยกับ Doryani (Ziggurat)", "+2 แต้ม"),
           ("Precursor Tower → Burning Monolith", "เส้นทางหลัก"), ("Resist ธาตุ 75%", "ก่อนขึ้น Tier 5+")],
    "e2": [("Barya / Ultimatum ระดับ 75+", "Ascendancy รอบ 4"), ("Enigma Chambers (Tier 10) เก็บ Crisis Fragment", "สู้ Arbiter of Ash"),
           ("Atlas Tree", "เก็บ Waystone drop ก่อน")],
}

# one-line goal per stage, shown while the stage is collapsed
KEYS = ("a1", "a2", "a3", "a4", "a5", "a6", "e1", "e2")
# Support gems per stage. Tier of each support comes from support-gem-tiers.json (Mobalytics).
# TIER_CAP (highest support tier expected) and SOCKETS are estimates; only Act 1 = tier 1 and
# Act 2 = tier 2 are confirmed by the campaign checklist.
TIER_CAP = {"a1": 1, "a2": 2, "a3": 3, "a4": 3, "a5": 4, "a6": 4, "e1": 5, "e2": 5}
SOCKETS_MAIN = {"a1": 2, "a2": 2, "a3": 3, "a4": 3, "a5": 3, "a6": 4, "e1": 4, "e2": 5}
SOCKETS = {"a1": 2, "a2": 2, "a3": 2, "a4": 2, "a5": 3, "a6": 3, "e1": 3, "e2": 4}
# Prolonged Duration III adds a cooldown; Chain III is outside the guides' recommendation; Pin II and III cannot be obtained since 1.0.
SKIP = {"Overabundance III", "Prolonged Duration III", "Chain III", "Shock Conduction II", "Pin II", "Pin III"}

# Guides whose own gem descriptions win over the first guide that uses the same gem.
OWN_TIPS = {"blood-hunter-witchhunter-spear-guide.html"}

# Per build: (skill, first stage, last stage, main skill?, supports by priority). "+X" = filler used in the campaign only;
# "X I" = keep that exact version.
LOADOUT = {
    "thunder-breathing-master-at-arms-guide.html": [
        ("Charged Slash", "a1", "e2", 1, "Lightning Attunement, Elemental Penetration, Amplification, Shock Conduction, Lightning Exposure, +Rapid Attacks"),
        ("Bloodied Blade", "a1", "e2", 0, "Cleaving Stance, Defensive Stance, +Rapid Attacks"),
        ("Rending Dash", "a2", "e2", 1, "Heavy Swing, Rapid Attacks, Cooldown Recovery, +Momentum"),
        ("Shock and Awe", "a5", "e2", 0, "Lightning Mastery, Prolonged Duration"),
        ("War Banner", "a1", "e2", 0, ""), ("Overwhelming Presence", "a3", "e2", 0, ""), ("Defiance Banner", "a5", "e2", 0, "")],
    "tenno-heika-banzai-duelist-guide.html": [
        ("Bloodied Blade", "a1", "a1", 1, "+Brutality, +Rapid Attacks"),
        ("Blade Plunge", "a2", "a2", 1, "+Brutality, +Overchannel"),
        ("Cyclone", "a3", "e2", 1, "Rapid Attacks, Rage, Stun, Freeze"),
        ("Worldcutter", "a4", "e2", 1, "Heavy Swing, Concentrated Area, Brutality, Biting Frost, Overchannel"),
        ("Engage", "a1", "e2", 0, "Stun, Close Combat, +Rapid Attacks"),
        ("Intimidate", "a1", "e2", 0, "Enraged Warcry, Second Wind"),
        ("Liberator's Chariot", "a2", "e2", 0, "Stun, Momentum, Magnified Area"),
        ("Blood Rage", "a3", "e2", 0, ""), ("Echoing Strikes", "a4", "e2", 0, "Cooldown Recovery, Second Wind"),
        ("Summon Squire", "a3", "e2", 0, "Meat Shield, Last Gasp"), ("War Banner", "a2", "e2", 0, "")],
    "kokuto-yoru-monk-chayula-guide.html": [
        ("Cyclone", "a3", "e2", 1, "Rapid Attacks, Withering Touch, Rage, Chaos Attunement"),
        ("Worldcutter", "a4", "e2", 1, "Heavy Swing, Concentrated Area, Supercritical, Overchannel, Chaos Attunement"),
        ("Sand Scour", "a1", "e2", 0, "Stun, Magnified Area, +Rapid Attacks"),
        ("Blood Rage", "a3", "e2", 0, ""), ("Echoing Strikes", "a4", "e2", 0, "Cooldown Recovery, Second Wind"),
        ("Despair", "a4", "e2", 0, "Heightened Curse, Focused Curse"),
        ("Withering Presence", "a2", "e2", 0, "Prolonged Duration, Chaos Mastery"), ("Ghost Dance", "a3", "a4", 0, ""), ("Ghost Dance", "a5", "e2", 0, "Vitality I, Clarity I")],
    "soulreaver-lich-1h-sword-guide.html": [
        ("Slicing Winds", "a3", "e2", 1, "Rapid Attacks, Chaos Attunement, Supercritical, Withering Touch, Prolonged Duration"),
        ("Charged Slash", "a1", "e2", 1, "Lightning Attunement, Chaos Attunement, Supercritical, Chain, Withering Touch"),
        ("Sand Scour", "a1", "e2", 0, "Eroding Sands, Stun, Magnified Area"),
        ("Earthrend", "a1", "e2", 0, "Rapid Attacks, Galvanising Blades, Magnified Area, Prolonged Duration"),
        ("Perforate", "a2", "e2", 0, "Concentrated Area, Chaos Attunement, Heavy Swing, Gouge"),
        ("Rending Dash", "a2", "e2", 0, "Momentum, Cooldown Recovery"),
        ("Blade Conduit", "a4", "e2", 0, "Concentrated Area, Elemental Penetration, Chaos Attunement, Shock"),
        ("Intimidate", "a1", "e2", 0, "Second Wind, Cooldown Recovery"),
        ("Despair", "a4", "e2", 0, "Heightened Curse, Focused Curse, Cursed Ground"),
        ("Withering Presence", "a2", "e2", 0, "Prolonged Duration, Chaos Mastery"), ("Blink", "a5", "e2", 0, "Clarity I")],
    "amazon-crit-bleed-sword-guide.html": [
        ("Perforate", "a2", "e2", 1, "Brutality, Deep Cuts, Heavy Swing, Gouge, Supercritical"),
        ("Haemorrhage", "a1", "e2", 1, "Rapid Attacks, Brutality, Close Combat, Magnified Area"),
        ("Worldcutter", "a4", "e2", 1, "Brutality, Heavy Swing, Supercritical, Concentrated Area, Overchannel"),
        ("Bloodied Blade", "a1", "e2", 0, "Deep Cuts, Brutality, Rapid Attacks, Close Combat"),
        ("Engage", "a1", "e2", 0, "Stun, Close Combat, +Rapid Attacks"),
        ("Rending Dash", "a2", "e2", 0, "Momentum, Cooldown Recovery, Brutality"),
        ("Herald of Blood", "a2", "a4", 0, "Magnified Area, Brutality"), ("Herald of Blood", "a5", "e2", 0, "Magnified Area, Brutality, Cannibalism I"),
        ("Wind Dancer", "a3", "a4", 0, ""), ("Wind Dancer", "a5", "e2", 0, "Precision I, Clarity I")],
    "black-swordsman-warbringer-dual-guide.html": [
        ("Perforate", "a2", "e2", 1, "Deep Cuts, Brutality, Open Wound, Rapid Attacks, Heavy Swing"),
        ("Bloodied Blade", "a1", "e2", 1, "Rage, Magnified Area, Pin"),
        ("Haemorrhage", "a1", "e2", 0, "Heavy Swing, Close Combat, Brutality, +Rapid Attacks"),
        ("Intimidate", "a1", "e2", 0, "Brutality"), ("Herald of Blood", "a1", "e2", 0, ""),
        ("Combat Frenzy", "a3", "e2", 0, ""), ("Berserk", "a6", "e2", 0, ""), ("Encase in Jade", "e2", "e2", 0, "")],
    "blood-hunter-witchhunter-spear-guide.html": [
        ("Whirling Slash", "a1", "a1", 0, "+Brutality, +Rapid Attacks"),
        ("Rake", "a1", "e2", 1, "Brutality, Momentum, Gouge, Magnified Area, Deep Cuts"),
        ("Cull The Weak", "a1", "e2", 0, "Execute, Life Drain, Tear"),
        ("Rapid Assault", "a2", "e2", 1, "Rapid Attacks, Haemocrystals, Brutality, Life Leech, Close Combat"),
        ("Blood Hunt", "a2", "e2", 0, "Heavy Swing, Close Combat, Brutality, +Rapid Attacks"),
        ("Parry", "a3", "e2", 0, "Prolonged Duration, Stun"),
        ("Disengage", "a3", "e2", 0, "Ancestral Advantage, Lunar Bombardment, Rapid Attacks, Magnified Area, Close Combat"),
        # Cannibalism / Herbalism reserve +15 (I) or +30 (II) Spirit, so they wait for the 100 Spirit of Act 5 and stay at I.
        ("Herald of Blood", "a1", "a4", 0, ""), ("Herald of Blood", "a5", "e2", 0, "Cannibalism I"),
        ("War Banner", "a3", "a4", 0, "Prolonged Duration"), ("War Banner", "a5", "e2", 0, "Prolonged Duration, Herbalism I")],
    "flame-alchemist-stormweaver-guide.html": [
        ("Spark", "a1", "a1", 0, "+Controlled Destruction"),
        ("Flame Wall", "a1", "e2", 0, "Prolonged Duration, Ignite, Fire Exposure, Fiery Death"),
        ("Living Bomb", "a1", "e2", 0, "Wildfire, Overabundance, Considered Casting, Magnified Area"),
        ("Snap", "a1", "e2", 1, "Controlled Destruction, Considered Casting, Elemental Focus, Elemental Penetration, Magnified Area"),
        ("Fireball", "a1", "a3", 0, "+Controlled Destruction, +Considered Casting, +Magnified Area"),
        ("Firestorm", "a4", "e2", 1, "Considered Casting, Elemental Penetration, Prolonged Duration, Ancestral Inferno, Fire Mastery"),
        ("Mana Remnants", "a1", "a4", 0, ""), ("Mana Remnants", "a5", "e2", 0, "Clarity I"), ("Convalescence", "a3", "e2", 0, ""), ("Siphon Elements", "a5", "e2", 0, "")],
}

# Elements no guide shows in its skills section: (name, icon, class, description)
EXTRA_SKILLS = {
    "Spark": ("Spark-skill-icon-poe2-wiki-guide.png", "int", "ยิงประกายไฟฟ้าหลายลูก ใช้ยิงผ่าน Flame Wall ก่อนได้ Snap"),
    "Fireball": ("Fireball-skill-icon-poe2-wiki-guide.png", "int", "ลูกไฟระเบิด กิน Fire Infusion แล้วยิงลูกไฟเล็กรอบวง ใช้แทน Firestorm ก่อน Lv41"),
    "Whirling Slash": ("Whirling-slash-skill-icon-mobalytics.png", "dex", "หมุนหอกฟันรอบตัว ใช้เคลียร์มอนก่อนได้ Rake"),
    "Blade Plunge": ("Blade-plunge-skill-icon-mobalytics.png", "str-dex", "ปักดาบลงพื้นแล้วระเบิดเป็นวงกว้าง ใช้ชั่วคราวก่อนได้ Cyclone"),
    "Defiance Banner": ("Defiance-banner-skill-icon-mobalytics.png", "str-dex", "เต็ม Glory แล้วปักธง เพิ่ม Armour / Evasion / ความเร็วให้รอบตัว"),
}

GOALS = {
    "flame-alchemist-stormweaver-guide.html": ("ได้คอมโบจุดไฟ → Snap", "ได้ Searing Touch", "Snap แรงขึ้น + ปุ่มฟื้น ES", "ได้ Firestorm ครบ 4 ปุ่ม", "Spirit 100 เปิดบัฟครบ", "ซ้อมคอมโบบอส", "Resist 75% + พายุไฟฟรี", "Firestorm 3 วง"),
    "thunder-breathing-master-at-arms-guide.html": ("ฝึกกดค้าง → ปล่อย", "ได้ Rending Dash ครบ 3 ปุ่ม", "ใส่ support ให้ครบ + ออร่า", "เก็บ passive สาย Shock", "ได้ Shock and Awe ครบ 4 ปุ่ม", "ได้ชุดเกราะ Daresso's Defiance", "เปลี่ยนเป็น Sable Edge", "หาดาบ rare + gem Lv20"),
    "tenno-heika-banzai-duelist-guide.html": ("ปั่น Arctic Cyclone เคลียร์มอน", "ได้รถศึก Liberator's Chariot", "ได้ Cyclone + Squire", "ปลดท่าไม้ตาย Worldcutter", "ซ้อมคอมโบ Worldcutter", "อัป gem + เพิ่มความอึด", "เปลี่ยนเป็น Sable Edge", "เลือกธง + ล่าบอสใหญ่"),
    "kokuto-yoru-monk-chayula-guide.html": ("เข้า Sand Stance ด้วย Sand Scour", "ได้เปลวไฟ Chayula", "ได้ Cyclone สกิลหลัก", "ปลดท่าไม้ตาย Worldcutter", "ซ้อมคอมโบบอส", "อัป gem + เตรียมรอบ 3", "เปลี่ยนเป็น Makoto", "เปลวไฟแรงขึ้น + เพิ่ม ES"),
    "soulreaver-lich-1h-sword-guide.html": ("หา Str/Dex ให้ถือดาบได้", "ได้ Perforate + Rending Dash", "ได้ Slicing Winds สกิลหลัก", "ได้ Despair + Accuracy", "ได้ Benevolence + Blink", "อัป gem + เตรียมรอบ 3", "ได้ Unholy Might + Cospri's Will", "ศัตรูติดคำสาปตายแล้วระเบิด"),
    "amazon-crit-bleed-sword-guide.html": ("หา Str ให้ถือดาบได้", "ได้ Perforate ทำเลือดไหล", "คอมโบเลือดไหล + คริ", "ปลด Worldcutter (สาย 2H)", "ซ้อมคอมโบบอส", "เลือดไหลแรงขึ้น", "เปลี่ยนเป็น Sable Edge", "เลือกสายดาเมจหรือหลบ"),
    "black-swordsman-warbringer-dual-guide.html": ("ดาบมือเดียวคู่ + เก็บ Str", "ครบ 4 ปุ่ม + คำรามไม่จำกัด", "เปิดทาง Blood Stance", "ไล่ Str ให้ถึง 99", "ถือดาบสองมือ 2 เล่ม", "ได้ Berserk + Abyssus", "ไล่ Str ให้ถึง 252", "ได้ Sable Edge + ปุ่ม 5"),
    "blood-hunter-witchhunter-spear-guide.html": ("ได้คอมโบเฉือน → เชือด", "ครบ 4 ปุ่มหลัก + ศพระเบิด", "ขวดยาฟื้นทันที + ฝึก Parry", "เพิ่มเกราะ + ดูดเลือด", "หาหอก rare + Resist", "ฝึกจังหวะบอส", "หอกแรง + ดาเมจบอส", "อึดเต็มที่ด้วย Iron Reflexes"),
}

# per build: {stage: (skills, ascendancy, gear_spirit, tip)}
BUILDS = {
    "flame-alchemist-stormweaver-guide.html": {
        "a1": ("Lv1 Flame Wall + Spark (ยิงผ่านกำแพงไฟ) · Lv6 Snap + Living Bomb + Fireball = ได้คอมโบแล้ว เลิกใช้ Spark",
               "—", "Lv8 Cracklecreep (แหวน ไฟลาม) · Lv10 Mana Remnants (Spirit 30) · Lv12 Candlemaker (ถุงมือ)",
               "รอให้มอนติดไฟก่อน แล้วค่อยกด Snap ใส่ตัวกลางฝูง"),
        "a2": ("คอมโบ: Flame Wall → Snap → เก็บ Infusion → Fireball",
               "รอบ 1: Storm's Recollection (Infusion โผล่ซ้ำ)", "Lv16 The Searing Touch (staff) · passive Raw Power, Practiced Signs, Pure Energy",
               "ใส่ Wildfire ที่ Living Bomb ช่วยให้ไฟลาม ฝูงจะระเบิดพร้อมกันมากขึ้น"),
        "a3": ("ใช้คอมโบเดิม อัป support ที่ Snap ก่อน",
               "รอบ 2: Refracted Infusion", "Spirit 60 → Convalescence · passive Breath of Fire, Firestarter",
               "ใส่ Elemental Focus ที่ Snap เท่านั้น ใส่สกิลอื่นจะจุดไฟไม่ติด"),
        "a4": ("Lv41 Firestorm แทน Fireball → ครบ 4 ปุ่ม",
               "—", "Int 74 สำหรับ Firestorm · Lv45 Ashcaller ถ้าอยากเล่น Wand + Focus · passive Empowering Infusions",
               "มี Fire Infusion ก่อนค่อยกด Firestorm"),
        "a5": ("ใช้ 4 ปุ่มเต็มรูปแบบ อัป gem ตามเลเวล",
               "—", "Spirit 100 → Siphon Elements + Clarity I (เต็ม 100) · Lv54 Leopold's Applause (ถุงมือ) · passive Everlasting Infusions, Infernal Limit",
               "ใส่ Fire Exposure ที่ Flame Wall ให้มอนรับไฟแรงขึ้น"),
        "a6": ("ฝึกจังหวะบอส: Living Bomb → Flame Wall → Snap → Firestorm",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "เติม Resist ให้ใกล้ 75% · Energy Shield บนทุกชิ้น",
               "Firestorm ร่าย 1.4 วินาที กดหลังบอสออกท่าใหญ่เสร็จ"),
        "e1": ("อัป gem Lv18–20 (Int 157 ที่ Lv20)",
               "รอบ 3: Tempest Caller", "Lv67 Silks of Veneration · Staff rare +Level Fire Spell ถ้าแรงกว่า · passive Cremation, Ruin",
               "mana ไม่พอ ให้หา Mana Regeneration บนแหวนและสร้อยก่อนเพิ่มดาเมจ"),
        "e2": ("วาง Firestorm ซ้อนได้ 3 วง",
               "รอบ 4: Multiplying Squalls", "ES และ Chaos Resist · passive Volcanic Skin · +Level Fire Spell",
               "วงซ้อนอาจไม่ได้ดาเมจเต็มทุกวงกับบอสตัวเดียว (ยังไม่ได้ทดสอบ) ถ้าตีไม่แรงขึ้น วางแยกคลุมพื้นที่แทน"),
    },
    "thunder-breathing-master-at-arms-guide.html": {
        "a1": ("Lv1 Bloodied Blade + Charged Slash",
               "—", "ดาบสองมือที่ % Phys สูงสุด · Lv5 Shiversting · Lv10 War Banner (Spirit 30)",
               "กดค้าง → ปล่อย เป็นจังหวะหลักของทั้งบิลด์"),
        "a2": ("Lv14 ได้ Rending Dash → ครบ 3 ปุ่ม (ค้าง 1 → ปล่อย 2 → พุ่ง 3)",
               "รอบ 1: Traditions of Combat → Karui Artefacts (+200 Life)",
               "Lv16 Wake of Destruction (รองเท้า) + Levinstone (แหวน) · Buried Shrines เลือก Topaz Ring + Storm Rune",
               "Rending Dash ใช้หนีท่าบอสได้โดยไม่หลุด Ready Stance"),
        "a3": ("ใช้ 3 ปุ่มเดิม อัป support ที่ Charged Slash ก่อน",
               "รอบ 2: Defensive Styles → Bait and Switch",
               "Spirit 60 → War Banner + Overwhelming Presence (Lv26) · Lv27 Edge of Confluence",
               "Venom Vial เลือก 25% Stun Threshold (สายประชิดโดนขัดง่าย)"),
        "a4": ("ใช้ 3 ปุ่มเดิม อัปเลเวล gem",
               "—", "Passive เก็บ Flash Storm และ Lightning Rod · หา resist ให้ใกล้ 75%",
               "Kaom's Lesson (+30% Armour/Evasion) · Test เลือก +5 Str/Dex ถ้า attribute ไม่พอใส่ gem"),
        "a5": ("Lv52 ได้ Shock and Awe → ปุ่ม 4 สำหรับบอส",
               "—", "Spirit 100 → เพิ่ม Defiance Banner · Lv42 Fellflight (สร้อยคอ)",
               "สู้บอส Act: กด Shock and Awe ก่อนทุกครั้ง แล้วยืนฟัน Charged Slash"),
        "a6": ("ฟันแบบ 4 ปุ่มเต็มรูปแบบแล้ว อัปเลเวล gem ให้สูงที่สุดเสมอ",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3",
               "Lv58: Daresso's Defiance (ชุดเกราะ) = ได้ Glory ตอนโดนตี",
               "Passive เก็บ Blade Transistor / Blade Capacitor"),
        "e1": ("ตัวละครครบแล้ว เน้นอัป gem Lv18–20 และ quality",
               "รอบ 3: Manifold Master → Weapon Mastery Ruin / Pinpoint / Consideration",
               "Lv65: Sable Edge = อัปดาเมจก้าวใหญ่ที่สุดของบิลด์",
               "รีบไปหาบอสทุกแมพ อย่าเคลียร์ทั้งแมพตอนยังไม่แข็ง"),
        "e2": ("ทำ gem Lv20/21 และหา support ระดับสูงขึ้น (II/III)",
               "รอบ 4: small nodes Attack Damage / Attack Speed",
               "หาดาบสองมือ rare ที่มี added Lightning + Attack Speed มาเทียบกับ Sable Edge",
               "สู้บอสใหญ่: Shock and Awe → Charged Slash ใส่บอส · ใช้ Rending Dash หลบท่าแรง"),
    },
    "tenno-heika-banzai-duelist-guide.html": {
        "a1": ("Engage (Lv1) + Bloodied Blade เคลียร์มอน · Lv6 ได้ Intimidate",
               "—", "Lv5: Shiversting = ได้สกิล Arctic Cyclone ฟรี ใช้ปั่นตั้งแต่ Act 1",
               "Engage ใช้หลัง Parry สำเร็จ = ระเบิด + ได้ Frenzy"),
        "a2": ("Lv14 ได้ Blade Plunge เป็นสกิลหลักชั่วคราว",
               "รอบ 1: Glorious Entrance (ได้ Liberator's Chariot)",
               "Lv9 Agnar / Lv11 Grip of Winter ช่วยแช่แข็ง · Spirit 30 → War Banner",
               "เก็บ Glory ให้เต็มก่อนสู้บอส Act แล้วเปิดด้วยรถศึก"),
        "a3": ("Lv22 Cyclone + Blood Rage → ปั่นเคลียร์แมป เก็บ Rage",
               "รอบ 2: Esteemed Mentor (ได้ Squire) ใส่สกิลให้ Squire 3 ประเภท",
               "Spirit 60 · ใส่ชุดเกราะเลือดเยอะให้ Squire ด้วย",
               "Venom Vial เลือก 25% Stun Threshold (กันโดนขัดตอนชาร์จ)"),
        "a4": ("Lv31 Echoing Strikes · Lv41 ปลดท่าไม้ตาย Worldcutter",
               "—", "Lv33 Deidbell (หมวก) ทำให้ Intimidate ไวขึ้น · Lv42 Dreadroar (สร้อยคอ)",
               "Kaom's Lesson · คอมโบบอส: Chariot → Blood Rage → Intimidate → Echoing Strikes → Worldcutter"),
        "a5": ("ซ้อมคอมโบ Worldcutter ให้คล่อง",
               "—", "Lv54 Caged Mammoth (ถุงมือ) ได้ Glory เร็วขึ้น · Spirit 100",
               "Worldcutter หันตัวตอนชาร์จไม่ได้ ต้องรอบอสติดสตันหรือแช่แข็งก่อน"),
        "a6": ("อัปเลเวล gem ทุกตัว",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "หา Stun Threshold บนเกราะ",
               "ถ้า Squire ตายบ่อย อัปเกราะ/เลือดให้มันก่อนอัปดาเมจ"),
        "e1": ("ใช้คอมโบเต็มแล้ว อัป gem Lv18–20",
               "รอบ 3: Lead the Crusade", "Lv65: Sable Edge (+2–3 Melee Skills)",
               "รีบไปหาบอสทุกแมพ · ใช้ Cyclone เคลียร์ทาง"),
        "e2": ("gem Lv20/21 + support II/III",
               "รอบ 4: Bannerlord (เลือกธง Karui หรือ Ezomyte)", "หาดาบสองมือ rare ที่มี +Melee Skills เทียบกับ Sable Edge",
               "สู้บอสใหญ่: ล็อกสตันด้วย Chariot ก่อนชาร์จ Worldcutter เสมอ"),
    },
    "kokuto-yoru-monk-chayula-guide.html": {
        "a1": ("Sand Scour (Lv1) ฟันถอยเข้า Sand Stance เป็นสกิลหลักช่วงแรก",
               "—", "Ghostwrithe (Lv1) แปลงเลือดเป็น ES ใส่ได้ตั้งแต่เริ่ม · Blackheart (แหวน) เพิ่มดาเมจ Chaos",
               "Monk เป็นสาย Dex/Int → เก็บ +Str บน passive/ของ เพื่อให้ถือดาบสองมือได้"),
        "a2": ("ใช้ Sand Scour ต่อ อัปเลเวล gem",
               "รอบ 1: Into the Breach (เปลวไฟ Chayula)", "Lv10 Withering Presence ใน 30 Spirit แรก",
               "เดินหมุนเก็บเปลวไฟสีม่วงที่ตกในฉาก"),
        "a3": ("Lv22 Cyclone (สกิลหลัก) + Blood Rage",
               "รอบ 2: Reality Rending", "Spirit 60 → เพิ่ม Ghost Dance · Lv27 Edge of Confluence",
               "Venom Vial เลือก 25% Mana Regen (บิลด์นี้กินมานา)"),
        "a4": ("Lv31 Despair + Echoing Strikes · Lv41 ปลด Worldcutter",
               "—", "ต้องมี Mana Leech อย่างน้อย 1 ชิ้น (แหวน/ถุงมือ)",
               "Rakiata's Lesson (ES ฟื้นเร็วขึ้น) · Test เลือก +5 Str ถ้ายังถือดาบไม่ได้"),
        "a5": ("คอมโบบอส: Despair → Blood Rage → Echoing Strikes → Worldcutter",
               "—", "Spirit 100 → ใส่ Vitality I + Clarity I (ใช้ 90) · หา Chaos Resistance บนของ",
               "ห้ามใส่ Brutality เพราะไม่ช่วยดาเมจ Chaos"),
        "a6": ("อัปเลเวล gem ทุกตัว",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "หา Resist ให้ใกล้ 75%",
               "ES + HP: ถ้าโดนตีแรงให้ถอยรอ ES ฟื้นก่อน"),
        "e1": ("Cyclone เคลียร์แมป · Worldcutter ปิดบอส",
               "รอบ 3: Consuming Questions", "Lv65 Makoto (แปลงเป็น Chaos) หรือ Sable Edge ถ้ายังจับจังหวะ Perfect Timing ไม่ได้ · Lv65 Horror's Flight (ถุงมือ) ถ้าหาได้",
               "Makoto: ต้องกดสกิล Perfect Timing เป็นระยะ ไม่งั้นโดนดาเมจ Chaos สะสม"),
        "e2": ("gem Lv20/21 + support II/III",
               "รอบ 4: Lucid Dreaming (เปลวไฟแรงและนาน x2)", "เติม Chaos Res และ ES ให้สูงขึ้น",
               "ระวังแหวน Ming's Heart: แรงแต่บางมาก"),
    },
    "soulreaver-lich-1h-sword-guide.html": {
        "a1": ("Charged Slash + Sand Scour (Lv1) · Lv6 Earthrend และ Intimidate",
               "—", "Bluetongue (ดาบ 1H Lv1) + Ghostwrithe (Lv1) + Blackheart",
               "Witch เป็นสาย Int → เก็บ +Str/+Dex เพื่อให้ถือดาบได้"),
        "a2": ("Lv14 Perforate + Rending Dash",
               "รอบ 1: Soulless Form (มานาฟื้นแรง)", "Lv10 Withering Presence ใน 30 Spirit แรก",
               "คุมระยะ: ยืนห่างแล้วใช้สกิลระยะกลาง"),
        "a3": ("Lv22 Slicing Winds = สกิลหลัก (ยิงคมลม 5 ม.)",
               "รอบ 2: Eternal Life", "Spirit 60 · Focus เน้น Energy Shield ล้วน",
               "Venom Vial เลือก 25% Mana Regen"),
        "a4": ("Lv31 Despair + Blade Conduit",
               "—", "หา +Accuracy บนดาบและแหวน ให้ตีโดน 95–100%",
               "Rakiata's Lesson (ES ฟื้นเร็วขึ้น) · Test เลือก +5 Str/Dex ถ้า attribute ไม่พอ"),
        "a5": ("คอมโบ: Despair → Slicing Winds / Earthrend + Charged Slash",
               "—", "Spirit 100 → เพิ่ม Blink (ใช้ 60 Spirit) + Clarity I = เต็ม 100 · Lv54 Benevolence",
               "ES ลดเมื่อไหร่ Blink ถอยรอให้ฟื้น"),
        "a6": ("อัปเลเวล gem ทุกตัว",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "Lv63 Requiem เป็นทางเลือก",
               "อย่าซื้อ Focus ที่มี Spell Damage เพราะสกิลดาบไม่ได้ผล"),
        "e1": ("Slicing Winds เคลียร์ · Despair + ระเบิดศพ",
               "รอบ 3: Unholy Might (+Chaos ทุกการโจมตี)", "Lv73 Cospri's Will (Withering Presence + คำสาปไม่หมดเวลา)",
               "รีบไปหาบอสทุกแมพ"),
        "e2": ("gem Lv20/21 + support II/III",
               "รอบ 4: Rupture the Soul (ศัตรูติดคำสาปตายแล้วระเบิด)", "หมวก Atziri's Disdain เพิ่ม ES",
               "ห้ามใส่ Brutality เพราะลดดาเมจสายฟ้า 50% และไม่ช่วย Chaos"),
    },
    "amazon-crit-bleed-sword-guide.html": {
        "a1": ("Bloodied Blade + Engage (Lv1) · Lv6 Haemorrhage",
               "—", "Bluetongue (ดาบ 1H Lv1, คริ +10%)",
               "Huntress เป็นสาย Dex → เก็บ +Str บน passive เพื่อให้ถือดาบได้"),
        "a2": ("Lv14 Perforate + Rending Dash",
               "รอบ 1: Predatory Instinct (จุดอ่อนบอส)", "Lv9 Agnar ถ้าเล่นสาย 2H · Lv10 Herald of Blood ใน 30 Spirit แรก",
               "แทง Perforate ให้ครบท่าสุดท้าย เลือดจะไหลเอง"),
        "a3": ("Perforate แปะเลือดไหล + Haemorrhage เร่ง",
               "รอบ 2: Critical Strike (Accuracy ส่วนเกินเป็นคริ)", "Spirit 60 → เพิ่ม Wind Dancer · Lv26 The Smiling Knight · Lv36 Venopuncture (แหวน)",
               "Venom Vial เลือก 25% Stun Threshold"),
        "a4": ("Lv41 ปลด Worldcutter (สาย 2H)",
               "—", "Lv45 Maligaro's Virtuosity (คริแรงคงที่ 250%)",
               "Kaom's Lesson · Test เลือก +5 Str ถ้ายังถือดาบไม่ได้"),
        "a5": ("คอมโบบอส: Engage → Bloodied Blade → Perforate → Worldcutter (สาย 2H) → Haemorrhage",
               "—", "Spirit 100 → ใส่ Cannibalism I + Precision I + Clarity I (ใช้ 95) · ต้องมี Mana Leech 1 ชิ้น",
               "ห้ามหาม็อดธาตุ เพราะ Brutality ลดดาเมจธาตุ 50%"),
        "a6": ("อัปเลเวล gem ทุกตัว",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "Lv60 Reins of the Lord (เลือดไหลแรงขึ้น)",
               "Passive เก็บ Perfectly Placed Knife + Crit Damage"),
        "e1": ("ใช้คอมโบเต็ม · Herald of Blood เคลียร์แมป",
               "รอบ 3: Mystic Harvest (ดูดเลือดแรงขึ้น)", "Lv65 Sable Edge (เลือดไหลเร็วขึ้น 100%)",
               "รีบไปหาบอสทุกแมพ"),
        "e2": ("gem Lv20/21 + support II/III",
               "รอบ 4: Penetrate (ดาเมจ) หรือ Stalking Panther (หลบ x2)", "หาดาบ rare ที่มี % Phys + Accuracy สูงเทียบกับ Sable Edge",
               "เล็งจุดอ่อนบอสก่อนปล่อยท่าใหญ่ทุกครั้ง"),
    },
    "black-swordsman-warbringer-dual-guide.html": {
        "a1": ("Bloodied Blade (Lv1) ถือดาบมือเดียว 2 เล่ม · Lv6 Haemorrhage + Intimidate",
               "—", "Bluetongue / ดาบมือเดียวที่ดาเมจกายภาพสูง · Lv6 Jarngreipr · Bristleboar · Lv10 Herald of Blood",
               "เก็บ node +Str ตั้งแต่ตอนนี้ จะได้เปลี่ยนไป Giant's Blood ได้ไว"),
        "a2": ("Lv14 Perforate → ครบ 4 ปุ่ม (ค้าง 1 → ปล่อย 2 → 3 → คำราม 4)",
               "รอบ 1: Warcaller's Bellow (คำรามรัว + ศพระเบิด)", "Blackheart หรือแหวน rare +Str",
               "ใช้ Intimidate เปิดทุกกลุ่มมอน ศพจะระเบิดต่อกัน"),
        "a3": ("ใช้ 4 ปุ่มเดิม อัป support ที่ Perforate ก่อน",
               "รอบ 2: Anvil's Weight", "Spirit 60 → Lv26 Combat Frenzy (ต้องมี Dex 48) + support Pin ที่ Bloodied Blade · Lv27 Elysium",
               "Venom Vial เลือก 25% Stun Threshold"),
        "a4": ("ใช้ 4 ปุ่มเดิม อัปเลเวล gem",
               "—", "Lv40 Meginord's Girdle (+Str) · Lv42 Dreadroar (สร้อยคอ) · ไล่ Str ให้ถึง 99",
               "Kaom's Lesson · Test เลือก +5 Str (และ +5 Dex ถ้า Dex ยังไม่ถึง 48)"),
        "a5": ("เอา keystone Giant's Blood → ถือ Edge of Confluence 2 เล่ม (ดาบสองมือคู่)",
               "—", "Spirit 100 · ห้ามถอด Jarngreipr",
               "รีเซ็ต passive บางส่วนเพื่อเดินไป Giant's Blood (เสีย Gold)"),
        "a6": ("ใช้ 4 ปุ่มเต็มรูปแบบด้วยดาบสองมือ 2 เล่ม",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "Lv58 Berserk (Str 103+) + Abyssus (หมวก)",
               "Berserk กินเลือดถ้า Rage ไม่ลด → ตีต่อเนื่องเสมอ"),
        "e1": ("อัป gem Lv18–20 · ไล่ Str ให้ถึง 252",
               "รอบ 3: Imploding Impacts", "Reins of the Lord (สร้อยคอ ลองก่อนใช้คู่ Berserk) · หาเลือดเพิ่มบนของ",
               "รีบไปหาบอสทุกแมพ ใช้คำรามเคลียร์ทาง"),
        "e2": ("Sable Edge (Elucidator) + ดาบสองมือ rare (Dark Repulser) · gem 20/21",
               "รอบ 4: Jade Heritage → ปลดปุ่ม 5 Encase in Jade", "support II/III + Str 252+",
               "สู้บอส: กด Encase in Jade ก่อนโดนท่าแรง แล้ว Starburst Stream ต่อ"),
    },
    "blood-hunter-witchhunter-spear-guide.html": {
        "a1": ("เริ่มด้วย Whirling Slash (Lv1) · Lv6 Rake + Cull The Weak = ได้คอมโบเฉือนแล้วเชือด",
               "—", "Coat of Red (ชุดเกราะ Lv1) · โล่ Targe ที่มี Armour + Life · Lv10 Chainsting + Herald of Blood",
               "passive แรก: Battle-hardened, Feel no Pain, Hard to Kill, Bloodletting"),
        "a2": ("Lv14 Rapid Assault · Lv22 Blood Hunt → ครบ 4 ปุ่มหลัก",
               "รอบ 1: Zealous Inquisition (ศพระเบิด)", "ใส่ Life Drain ที่ Cull The Weak · สร้อยคอที่มี Life",
               "รอให้เลือดไหลสะสมก่อนกด Blood Hunt อย่ากดทันทีหลัง Rake"),
        "a3": ("เพิ่ม Disengage (ใส่ Ancestral Advantage + Lunar Bombardment) ไว้สู้บอส: Parry → Disengage → Rake · อัป support ที่ Rake ก่อน",
               "รอบ 2: Witchbane", "Spirit 60 → War Banner (ยังไม่มี Keelhaul ใช้ Alchemist's Boon ไปก่อน) · Lv33 Belly of the Beast + Keelhaul · Lv33 Deathblow (ถุงมือ) · Lv33 Saitha's Spear (Dex 47)",
               "Venom Vial เลือก 25% Stun Threshold"),
        "a4": ("ใช้ 6 ปุ่มเดิม อัปเลเวล gem",
               "—", "เก็บ passive เกราะ Saqawal's Hide, Saqawal's Talon, Locked On · Lv36 Venopuncture (แหวน) · Lv42 Dreadroar (สร้อยคอ)",
               "Kaom's Lesson (Armour +30%) · Test เลือก +5 Dex · Abandoned Prison เลือก Life Recovery from Flasks +30%"),
        "a5": ("ใช้ 6 ปุ่มเต็มรูปแบบ อัป gem ตามเลเวล",
               "—", "Spirit 100 → ใส่ Cannibalism I + Herbalism I (ใช้ 90) · เปลี่ยนเป็นหอก rare ถ้า % Phys สูงกว่า",
               "เริ่มหา Resist ธาตุบนหมวก รองเท้า และแหวน"),
        "a6": ("ฝึกจังหวะบอส: Parry → Disengage → Rake → Rapid Assault → ปัก War Banner → Blood Hunt",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "Lv60 Reins of the Lord (สร้อยคอ) · Resist ใกล้ 75%",
               "ขวดเลือดฟื้นทันที กดได้แม้กำลังโดนตี"),
        "e1": ("อัป gem Lv18–20 (Dex 157 ที่ Lv20)",
               "รอบ 3: No Mercy", "หอก rare % Phys สูง + Attack Speed · passive Knight of Izaro (ธงแรงขึ้น 15%), Knight of Tarcus (Glory เร็วขึ้น 15%)",
               "ถ้าบอสตายช้า เช็ก % Phys บนหอกก่อนอย่างอื่น"),
        "e2": ("Deep Cuts II + support ระดับสูงสุด (ยกเว้น Cannibalism และ Herbalism ใช้ระดับ I)",
               "รอบ 4: Pitiless Killer (เปลี่ยน Deathblow เป็นถุงมืออื่นได้)", "keystone Iron Reflexes · passive เลือดไหลและหอก: Strike True, Strike Fast, Roll and Strike, Precise Point · เลือดบนของทุกชิ้น · Chaos Resist",
               "ท่าใหญ่ของบอสต้องเดินหรือกลิ้งออก ขวดช่วยไม่ทันถ้าโดนทีเดียวตาย"),
    },
}

E = lambda s: html.escape(s, quote=True)


def bullets(text):
    """Split 'a · b' into list items; a leading 'Lv14' becomes a level pill."""
    out = []
    for part in text.split(" · "):
        m = re.match(r"Lv(\d+)\+?:? (?:ได้ )?(.+)", part)
        out.append(f'<li><b class="prog-pill">Lv{m.group(1)}</b>{E(m.group(2))}</li>' if m else f"<li>{E(part)}</li>")
    return f'<ul class="prog-ul">{"".join(out)}</ul>'


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("'", "")).strip("-")


def harvest(files=None):
    """Icon, colour and description of every skill / support already used in the guides."""
    skills, sups = {}, {}
    for fname in files or LOADOUT:
        s = (ROOT / "guides" / fname).read_text(encoding="utf-8")
        s = re.sub(r'<section id="progress">.*?</section>', "", s, flags=re.S)
        for m in re.finditer(r'<(?:div|span) class="(skill-pill|gem-chip)([^"]*)"([^>]*)>\s*<img[^>]*src="([^"]+)"', s):
            at = dict(re.findall(r'data-tip-(\w+)="([^"]*)"', m.group(3)))
            name = html.unescape(at["title"])
            if m.group(1) == "gem-chip":
                name = ft.base_name(name)
            (skills if m.group(1) == "skill-pill" else sups).setdefault(name, (m.group(2).strip(), m.group(4), at))
    for name, (icon, col, desc) in EXTRA_SKILLS.items():
        skills.setdefault(name, (f"skill-c-{col}", f"../assets/icons/{icon}",
                                 {"type": E("สกิล · " + ft.colour_label(col)), "desc": E(desc), "req": E("|".join(ft.skill_req(ft.SKILLS[name])))}))
    return skills, sups


def tier(name):
    t = TIERS[slug(name)]
    assert t is not None, f"{name}: no tier, so it is probably not obtainable (check poe2db and the patch notes)"
    return t


def picks(key, main, supports):
    """Best available version of each support for this stage, limited by tier and sockets."""
    out = []
    for fam in filter(None, supports.split(", ")):
        if fam.startswith("+") and key.startswith("e"):
            continue
        fam = fam.lstrip("+")
        exact = ft.base_name(fam) != fam
        ok = [v for v in ft.support_hits(fam) if v not in SKIP and tier(v) <= TIER_CAP[key] and (not exact or v == fam)]
        if ok:
            out.append(max(ok, key=lambda v: (tier(v), v)))
    return out[:(SOCKETS_MAIN if main else SOCKETS)[key]]


def chip_html(name, sups, new):
    cls, src, at = sups[ft.base_name(name)]
    known = TIERS[slug(name)]
    req = ft.support_req(name)
    req = [r for r in req if not r.startswith("มีหลายระดับ")]
    req.insert(1, f"ตัดจาก Uncut Support Gem Level {known}" if known else "ไม่มีข้อมูล tier (ช่วงที่แนะนำเป็นค่าประมาณ)")
    return (f'<span class="gem-chip {cls}{" is-new" if new else ""}" data-tip-title="{E(name)}" data-tip-req="{E("|".join(req))}" '
            f'data-tip-type="{at["type"]}" data-tip-desc="{at["desc"]}"><img src="{src}" alt="{E(name)}" width="24" height="24"><span>{E(name)}</span></span>')


def loadout_html(fname, key, skills, sups):
    rows, i = [], KEYS.index(key)
    for name, first, last, main, wanted in LOADOUT[fname]:
        a, b = KEYS.index(first), KEYS.index(last)
        if not a <= i <= b:
            continue
        cls, src, at = skills[name]
        now = picks(key, main, wanted)
        before = picks(KEYS[i - 1], main, wanted) if i > a else []
        if now:
            chips = "".join(chip_html(n, sups, n not in before) for n in now)
        else:
            chips = f'<span class="gem-none">{"ยังไม่มี support ที่ใส่ได้ในช่วงนี้ เว้นว่างไว้ก่อน" if wanted else "ไม่ต้องใส่ support"}</span>'
        rows.append(f'<div class="load-row"><div class="mini-skill load-skill {cls}" data-tip-title="{E(name)}" data-tip-req="{at.get("req", "")}" '
                    f'data-tip-type="{at["type"]}" data-tip-desc="{at["desc"]}"><img src="{src}" alt="{E(name)}" width="28" height="28"><span>{E(name)}</span></div>'
                    f'<div class="load-gems">{chips}</div></div>')
    return ('<div class="prog-load"><h4>💎 Support gem ที่ใส่ช่วงนี้ <span class="load-legend">กรอบสว่าง = เพิ่มหรืออัประดับจากช่วงก่อน</span></h4>'
            + "".join(rows) + "</div>")


def stage_html(key, label, lv, goal, data, loadout):
    skills, asc, gear, tip = data
    has_asc = asc.startswith("รอบ")  # "เตรียม ..." is already covered by COMMON
    badge = f'<span class="prog-asc">👑 {E(asc.split(":")[0])}</span>' if has_asc else ""
    asc_html = f'<p class="prog-asc-line">👑 {E(asc)}</p>' if has_asc else ""
    quests = "".join(f'<li><span>{E(a)}</span><b>{E(b)}</b></li>' for a, b in COMMON[key])
    cls = " prog-end" if key.startswith("e") else ""
    opened = " open" if key == "a1" else ""
    return (
        f'<details class="prog-stage{cls}"{opened}><summary class="prog-head"><span class="prog-act">{E(label)}</span>'
        f'<span class="prog-goal">{E(goal)}</span>{badge}<span class="prog-lv">{E(lv)}</span></summary>'
        f'<div class="prog-body">{asc_html}{loadout}<div class="prog-cols">'
        f'<div><h4>🎮 สกิล</h4>{bullets(skills)}</div><div><h4>🛡️ ของ &amp; Spirit</h4>{bullets(gear)}</div>'
        f'<div><h4>📌 เควสห้ามพลาด</h4><ul class="prog-quest">{quests}</ul></div></div>'
        f'<div class="prog-tip">💡 {E(tip)}</div></div></details>'
    )


def section(num, plan, goals, fname, skills, sups):
    stages = "".join(stage_html(k, label, lv, goals[KEYS.index(k)], plan[k], loadout_html(fname, k, skills, sups)) for k, label, lv in STAGES)
    return (
        '<section id="progress">\n'
        f'    <div class="sec-head"><div class="sec-title-wrap"><span class="sec-num">{num:02d}</span><h2>ไกด์เล่นทีละ Act → Endgame</h2></div>'
        '<span class="hover-hint">👆 กดแต่ละช่วงเพื่อดูรายละเอียด</span></div>\n'
        f'    <div class="prog-list">{stages}</div>\n'
        '    <p class="prog-note">เลเวลเป็นค่าโดยประมาณ ถ้าต่ำกว่านี้มาก ให้ฟาร์ม exp ก่อนไปต่อ · ช่วงที่ได้ support และจำนวนช่องใส่เป็นค่าประมาณ ได้ gem เร็วกว่าก็ใส่ได้เลย ช่องไม่พอให้ใส่จากซ้ายก่อน</p>\n'
        '  </section>\n  '
    )


def main():
    shared = harvest()
    only = sys.argv[1:]  # optional guide file names; default: all
    for fname, plan in BUILDS.items():
        if only and fname not in only:
            continue
        skills, sups = shared
        if fname in OWN_TIPS:
            own = harvest([fname])
            skills, sups = {**skills, **own[0]}, {**sups, **own[1]}
        p = ROOT / "guides" / fname
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'<section id="progress">.*?</section>\n  ', "", s, flags=re.S)
        if 'href="#progress"' not in s:
            s = s.replace('<a class="nav-link" href="#play">6. วิธีเล่น</a>',
                          '<a class="nav-link" href="#play">6. วิธีเล่น</a>\n      <a class="nav-link" href="#progress">7. Act → Endgame</a>', 1)
        s = s.replace("<footer>", section(7, plan, GOALS[fname], fname, skills, sups) + "<footer>", 1)
        assert s.count('id="progress"') == 1 and 'href="#progress"' in s, fname
        p.write_text(s, encoding="utf-8", newline="")
        print("ok", fname)


if __name__ == "__main__":
    main()
