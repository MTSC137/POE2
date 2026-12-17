"""Insert / refresh the act-by-act leveling section (#progress) in build guides.

Each build gets 8 stages: Act 1-6 of the 1.0 campaign, early endgame, late endgame.
COMMON holds campaign checkpoints shared by every build (from knowledge/guides/*.txt);
BUILDS holds the per-build plan. Edit and re-run:  python -I knowledge/tools/add_progression_section.py
Level ranges are approximate.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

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
    "a1": "Cowbell (Hunting Grounds) และส่ง Una's Lute = +2 แต้มต่อเควส · The Kind in the Mist (Freythorn) = +30 Spirit · Candlemass (Ogham Manor) = +20 Life",
    "a2": "ฆ่า Balbala (Traitor's Passage) ได้ Djinn Barya → ทำ Trial of the Sekhemas = Ascendancy รอบ 1 (2 แต้ม) · Kabala (Keth) +2 แต้ม · ศาล Garukhan +10% Lightning Res",
    "a3": "ฆ่า Xyclucian (Chimeral Wetlands) ได้ Inscribed Ultimatum → Trial of Chaos = Ascendancy รอบ 2 · Ignagduk (Azak Bog) = +30 Spirit · Venom Vial = เลือกบัฟถาวร · Flame Ritual ใน Azak Bog ฟาร์ม exp ได้ถึง ~Lv34",
    "a4": "เลือก Kaom's หรือ Rakiata's Lesson (ถาวร) · Halls of the Dead ทำ 3 Test เลือก +5 attribute หรือ +resist · Omniphobia และ Yama = +2 แต้มต่อตัว · Volcanic Warrens ได้แหวนดีมาก",
    "a5": "Blighted Crypt = +40 Spirit · The Cisterns = +5% Life · Grand Arena และ Den of Pleasure = +2 แต้มต่อที่",
    "a6": "ฆ่า Oriana จบ campaign (+2 แต้ม) · เริ่มเก็บ Djinn Barya / Inscribed Ultimatum ระดับ 60–74 = Ascendancy รอบ 3",
    "e1": "Ziggurat คุยกับ Doryani = +2 แต้ม · เปิด Waygate แล้วรีบไปหาบอสทุกแมพ · ไป Precursor Tower → Burning Monolith · Resist ต้องครบ 75% ก่อนขึ้น Tier 5+",
    "e2": "Enigma Chambers (Tier 10) เก็บ Crisis Fragment → สู้ Arbiter of Ash · Barya / Ultimatum ระดับ 75+ = Ascendancy รอบ 4 (ครบ 8 แต้ม) · Atlas Tree เก็บ Waystone drop ก่อน",
}

# per build: {stage: (skills, ascendancy, gear_spirit, tip)}
BUILDS = {
    "thunder-breathing-master-at-arms-guide.html": {
        "a1": ("เริ่มด้วย Bloodied Blade (กดค้างเข้า Ready Stance) + Charged Slash ตั้งแต่ Lv1 ใส่ support ที่ได้จากกล่อง/บอสลง Charged Slash ก่อน",
               "—", "ดาบสองมือที่ดาเมจกายภาพสูงสุดที่หาได้ ถ้าเจอ Shiversting (Lv5) ใช้ได้เลย · Lv10+ ใส่ War Banner ชั่วคราวใน 30 Spirit แรก",
               "ฝึกกดค้าง → ปล่อย ให้คล่องตั้งแต่ตอนนี้ เพราะเป็นจังหวะหลักของทั้งบิลด์"),
        "a2": ("Lv14 ได้ Rending Dash → ครบ 3 ปุ่ม (ค้าง 1 → ปล่อย 2 → พุ่ง 3)",
               "รอบ 1: Traditions of Combat → Karui Artefacts (+200 Life)",
               "Lv16: Wake of Destruction (รองเท้า) และ Levinstone (แหวน) ถ้าเจอ · Buried Shrines เลือกกล่อง Topaz Ring + Storm Rune",
               "Rending Dash ใช้หนีท่าบอสได้โดยไม่หลุด Ready Stance"),
        "a3": ("ใส่ support ให้ครบ: Charged Slash = Lightning Attunement, Elemental Penetration, Amplification, Shock Conduction I, Lightning Exposure",
               "รอบ 2: Defensive Styles → Bait and Switch",
               "Lv26 Combat Frenzy แทน War Banner · Spirit 60 → เพิ่ม Overwhelming Presence · Lv27 Edge of Confluence",
               "Venom Vial เลือก 25% Stun Threshold (สายประชิดโดนขัดง่าย)"),
        "a4": ("Rending Dash ใส่ Heavy Swing, Rapid Attacks I, Cooldown Recovery · Bloodied Blade ใส่ Cleaving Stance + Defensive Stance",
               "—", "Passive เก็บ Flash Storm และ Lightning Rod · หา resist ให้ใกล้ 75%",
               "Kaom's Lesson (+30% Armour/Evasion) · Test เลือก +5 Str/Dex ถ้า attribute ไม่พอใส่ gem"),
        "a5": ("Lv52 ได้ Shock and Awe → ปุ่ม 4 สำหรับบอส ใส่ Lightning Mastery",
               "—", "Spirit 100 → เพิ่ม Defiance Banner · Fellflight (สร้อยคอ) ถ้ายังไม่มี",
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
               "Lv9 Agnar / Lv11 Grip of Winter ช่วยแช่แข็ง · Lv18 Dreadroar (สร้อยคอ) · Spirit 30 → War Banner",
               "เก็บ Glory ให้เต็มก่อนสู้บอส Act แล้วเปิดด้วยรถศึก"),
        "a3": ("Lv22 Cyclone + Blood Rage → ปั่นเคลียร์แมป เก็บ Rage",
               "รอบ 2: Esteemed Mentor (ได้ Squire) ใส่สกิลให้ Squire 3 ประเภท",
               "Spirit 60 · ใส่ชุดเกราะเลือดเยอะให้ Squire ด้วย",
               "Venom Vial เลือก 25% Stun Threshold (กันโดนขัดตอนชาร์จ)"),
        "a4": ("Lv31 Echoing Strikes · Lv41 ปลดท่าไม้ตาย Worldcutter",
               "—", "Lv33 Deidbell (หมวก) ทำให้ Intimidate ไวขึ้น",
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
               "—", "Spirit 100 · หา Chaos Resistance บนของ",
               "ห้ามใส่ Brutality เพราะจะปิดดาเมจ Chaos"),
        "a6": ("อัปเลเวล gem ทุกตัว",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "Lv61 Horror's Flight (ถุงมือ) ถ้าหาได้",
               "ES + HP: ถ้าโดนตีแรงให้ถอยรอ ES ฟื้นก่อน"),
        "e1": ("Cyclone เคลียร์แมป · Worldcutter ปิดบอส",
               "รอบ 3: Consuming Questions", "Lv65 Makoto (แปลงเป็น Chaos) หรือ Sable Edge ถ้ายังจับจังหวะ Perfect Timing ไม่ได้",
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
               "—", "Spirit 100 → เพิ่ม Blink (ใช้ 60 Spirit) · Lv54 Benevolence",
               "ES ลดเมื่อไหร่ Blink ถอยรอให้ฟื้น"),
        "a6": ("อัปเลเวล gem ทุกตัว",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "Lv63 Requiem เป็นทางเลือก",
               "อย่าซื้อ Focus ที่มี Spell Damage เพราะสกิลดาบไม่ได้ผล"),
        "e1": ("Slicing Winds เคลียร์ · Despair + ระเบิดศพ",
               "รอบ 3: Unholy Might (+Chaos ทุกการโจมตี)", "Lv73 Cospri's Will (Withering Presence + คำสาปไม่หมดเวลา)",
               "รีบไปหาบอสทุกแมพ"),
        "e2": ("gem Lv20/21 + support II/III",
               "รอบ 4: Rupture the Soul (ศัตรูติดคำสาปตายแล้วระเบิด)", "หมวก Atziri's Disdain เพิ่ม ES",
               "ห้ามใส่ Brutality เพราะตัดดาเมจ Chaos/สายฟ้า"),
    },
    "amazon-crit-bleed-sword-guide.html": {
        "a1": ("Bloodied Blade + Engage (Lv1) · Lv6 Haemorrhage",
               "—", "Bluetongue (ดาบ 1H Lv1, คริ +10%)",
               "Huntress เป็นสาย Dex → เก็บ +Str บน passive เพื่อให้ถือดาบได้"),
        "a2": ("Lv14 Perforate + Rending Dash",
               "รอบ 1: Predatory Instinct (จุดอ่อนบอส)", "Lv9 Agnar ถ้าเล่นสาย 2H · Lv10 Herald of Blood ใน 30 Spirit แรก",
               "ทำโอกาสเลือดไหลให้ถึง 100% ก่อน"),
        "a3": ("Perforate แปะเลือดไหล + Haemorrhage เร่ง",
               "รอบ 2: Critical Strike (Accuracy ส่วนเกินเป็นคริ)", "Spirit 60 → เพิ่ม Wind Dancer · Lv26 The Smiling Knight · Venopuncture (แหวน)",
               "Venom Vial เลือก 25% Stun Threshold"),
        "a4": ("Lv41 ปลด Worldcutter (สาย 2H)",
               "—", "Lv45 Maligaro's Virtuosity (คริแรงคงที่ 250%)",
               "Kaom's Lesson · Test เลือก +5 Str ถ้ายังถือดาบไม่ได้"),
        "a5": ("คอมโบบอส: Engage → Bloodied Blade → Worldcutter/Perforate → Haemorrhage",
               "—", "Spirit 100 · ต้องมี Mana Leech 1 ชิ้น",
               "ห้ามหาม็อดธาตุ เพราะ Brutality ทำให้ใช้ได้แค่กายภาพ"),
        "a6": ("อัปเลเวล gem ทุกตัว",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "Lv60 Reins of the Lord (เลือดไหลแรงขึ้น)",
               "Passive เก็บ Aggravated Bleeding + Crit Damage"),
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
               "รอบ 1: Warcaller's Bellow (คำรามรัว + ศพระเบิด)", "Lv18 Dreadroar (สร้อยคอ) · Venopuncture (แหวน)",
               "ใช้ Intimidate เปิดทุกกลุ่มมอน ศพจะระเบิดต่อกัน"),
        "a3": ("ใส่ support ให้ครบ: Perforate = Bleed, Deep Cuts, Brutality, Open Wound, Rapid Attacks",
               "รอบ 2: Anvil's Weight", "Spirit 60 → Lv26 Combat Frenzy (ต้องมี Dex 48) · Lv27 Elysium",
               "Venom Vial เลือก 25% Stun Threshold"),
        "a4": ("Haemorrhage ใส่ Bloodlust, Heavy Swing, Close Combat",
               "—", "Meginord's Girdle (+Str) · ไล่ Str ให้ถึง 99",
               "Kaom's Lesson · Test เลือก +5 Str (และ +5 Dex ถ้า Dex ยังไม่ถึง 48)"),
        "a5": ("เอา keystone Giant's Blood → ถือ Edge of Confluence 2 เล่ม (ดาบสองมือคู่)",
               "—", "Spirit 100 · ห้ามถอด Jarngreipr",
               "รีเซ็ต passive บางส่วนเพื่อเดินไป Giant's Blood (เสีย Gold)"),
        "a6": ("ใช้ 4 ปุ่มเต็มรูปแบบด้วยดาบสองมือ 2 เล่ม",
               "เตรียม Barya/Ultimatum 60–74 สำหรับรอบ 3", "Lv58 Berserk (Str 103+) + Abyssus (หมวก)",
               "Berserk กินเลือดถ้า Rage ไม่ลด → ตีต่อเนื่องเสมอ"),
        "e1": ("อัป gem Lv18–20 · ไล่ Str ให้ถึง 252",
               "รอบ 3: Imploding Impacts", "Reins of the Lord (สร้อยคอ) · หาเลือดเพิ่มบนของ",
               "รีบไปหาบอสทุกแมพ ใช้คำรามเคลียร์ทาง"),
        "e2": ("Sable Edge (Elucidator) + ดาบสองมือ rare (Dark Repulser) · gem 20/21",
               "รอบ 4: Jade Heritage → ปลดปุ่ม 5 Encase in Jade", "support II/III + Str 252+",
               "สู้บอส: กด Encase in Jade ก่อนโดนท่าแรง แล้ว Starburst Stream ต่อ"),
    },
}

E = lambda s: html.escape(s, quote=True)


def stage_html(key, label, lv, data):
    skills, asc, gear, tip = data
    rows = [("🎮 สกิล", skills), ("👑 Ascendancy", asc), ("🛡️ ของ &amp; Spirit", gear), ("📌 ห้ามพลาด", COMMON[key]), ("💡 ทริค", tip)]
    body = "".join(
        f'<div class="prog-line"><span class="prog-k">{k}</span><span class="prog-v">{E(v)}</span></div>'
        for k, v in rows if v and v != "—"
    )
    cls = " prog-end" if key.startswith("e") else ""
    return (f'<div class="prog-stage{cls}"><div class="prog-head"><span class="prog-act">{E(label)}</span>'
            f'<span class="prog-lv">{E(lv)}</span></div>{body}</div>')


def section(num, plan):
    stages = "".join(stage_html(k, label, lv, plan[k]) for k, label, lv in STAGES)
    return (
        '<section id="progress">\n'
        f'    <div class="sec-head"><div class="sec-title-wrap"><span class="sec-num">{num:02d}</span><h2>ไกด์เล่นทีละ Act → Endgame</h2></div></div>\n'
        '    <p class="uq-intro">เลเวลในแต่ละช่วงเป็นค่าโดยประมาณ ถ้าเลเวลต่ำกว่าช่วงนั้นเยอะ ให้ฟาร์ม exp ก่อนไปต่อ</p>\n'
        f'    <div class="prog-list">{stages}</div>\n'
        '  </section>\n  '
    )


def main():
    for fname, plan in BUILDS.items():
        p = ROOT / "guides" / fname
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'<section id="progress">.*?</section>\n  ', "", s, flags=re.S)
        if 'href="#progress"' not in s:
            s = s.replace('<a class="nav-link" href="#play">6. วิธีเล่น</a>',
                          '<a class="nav-link" href="#play">6. วิธีเล่น</a>\n      <a class="nav-link" href="#progress">7. Act → Endgame</a>', 1)
        s = s.replace("<footer>", section(7, plan) + "<footer>", 1)
        assert s.count('id="progress"') == 1 and 'href="#progress"' in s, fname
        p.write_text(s, encoding="utf-8", newline="")
        print("ok", fname)


if __name__ == "__main__":
    main()
