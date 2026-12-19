"""Fill tooltip requirements and real gem colours in guide pages.

For every element with data-tip-title:
  - skill-pill / mini-skill: add `skill-c-<colour>` class and colour label to data-tip-type
    (knowledge/data/skill-gem-colors.json), add data-tip-req from skill-gems.tsv.
  - gem-chip: set gem-str|dex|int class + "Support Gem · สี..." type
    (knowledge/data/support-gem-colors.json), add data-tip-req from support-gems.tsv.
Existing data-tip-req values are kept. Ascendancy-granted skills go in SPECIAL.

Usage: python -I knowledge/tools/fill_tooltips.py guides/<page>.html [more pages...]
"""
import csv
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "knowledge/data"

SKILLS = {}
for r in csv.DictReader(open(DATA / "skill-gems.tsv", encoding="utf-8"), delimiter="\t"):
    old = SKILLS.get(r["name"])
    score = lambda x: (any(a in x["requires"] for a in ("Str", "Dex", "Int")), bool(x["category"]))
    if old is None or score(r) > score(old):
        SKILLS[r["name"]] = r
SUPPORTS = {r["name"]: r for r in csv.DictReader(open(DATA / "support-gems.tsv", encoding="utf-8"), delimiter="\t")}
SKILL_COL = json.loads((DATA / "skill-gem-colors.json").read_text(encoding="utf-8"))
SUP_COL = json.loads((DATA / "support-gem-colors.json").read_text(encoding="utf-8"))

WEAP = {"sword": "ดาบ", "spear": "หอก", "dagger": "มีดสั้น", "quarterstaff": "ไม้พลอง", "bow": "ธนู",
        "crossbow": "หน้าไม้", "mace": "ค้อน/กระบอง", "talisman": "Talisman"}
TH = {"str": "แดง", "dex": "เขียว", "int": "ฟ้า"}
SUP_LABEL = {"str": "สีแดง (STR)", "dex": "สีเขียว (DEX)", "int": "สีฟ้า (INT)"}
SUPMAP = [
    ("Supports Spell Skills that Hit and you cast yourself", "Spell ที่ Hit (กดใช้เอง)"), ("Supports Spells that Hit", "Spell ที่ Hit"),
    ("Supports Fire Spells you cast yourself", "Fire Spell (กดใช้เอง)"), ("Supports Fire Skills", "สกิล Fire ที่มีเลเวล"),
    ("Supports Skills which have a Limit", "สกิลที่มี Limit (จำนวนจำกัด)"),
    ("Supports Melee Attacks that Hit and are made with Bladed weapons", "Melee Attack ที่ใช้อาวุธมีคม"),
    ("Supports Melee Attacks that Hit", "Melee Attack ที่ Hit"), ("Supports Melee Attacks", "Melee Attack"),
    ("Supports Attacks you use yourself that Hit", "Attack ที่ Hit (กดใช้เอง)"), ("Supports Attacks that Hit", "Attack ที่ Hit"),
    ("Supports Attacks", "สกิล Attack"), ("Supports any Skill that Hits", "สกิลที่ Hit"), ("Supports Skills that Hit", "สกิลที่ Hit"),
    ("Supports any Skill that deals damage", "สกิลที่ทำดาเมจ"), ("Supports any damaging Skill that you use yourself", "สกิลที่ทำดาเมจ (กดใช้เอง)"),
    ("Supports Persistent Buff Skills", "สกิลบัฟถาวร (Persistent Buff)"), ("Supports any Skill with an area of effect", "สกิลที่มี AoE"),
    ("Supports any Skill with a duration", "สกิลที่มีระยะเวลา (Duration)"),
    ("Supports non-instant Skills you use yourself which have a Cooldown", "สกิลที่มีคูลดาวน์ (ไม่ใช่ instant, กดใช้เอง)"),
    ("Supports Skills which can Consume Parried", "สกิลที่กินสถานะ Parried"),
    ("Supports Skills which generate Charges", "สกิลที่สร้าง Charge ได้"),
    ("Supports Skills with Cooldowns", "สกิลที่มีคูลดาวน์"), ("Supports Curse Skills", "สกิลคำสาป (Curse)"), ("Supports Warcries", "Warcry"),
    ("Supports Skills which create Sand Disks", "สกิลที่สร้าง Sand Disk"), ("Supports Buried Blade skills", "สกิลที่ปัก Buried Blade"),
    ("Supports Channelling Skills", "สกิล Channelling (กดค้าง)"),
    ("Supports Skills that can Empower Skills other than themselves", "สกิลที่ Empower สกิลอื่นได้ (เช่น Warcry)"),
    ("Supports Skills which inflict Parried", "สกิลที่ทำให้ศัตรูติด Parried"),
    ("Supports Projectile Skills and any other Skills that Chain", "สกิล Projectile หรือสกิลที่ Chain"),
    ("Supports Chaos Skills", "สกิล Chaos ที่มีเลเวล"), ("Supports Lightning Skills", "สกิล Lightning ที่มีเลเวล"),
    ("Supports Skills that you use yourself", "สกิลที่กดใช้เอง (ยกเว้นสกิลที่ใช้ Frenzy Charge อยู่แล้ว)"),
    ("Supports Skills which create damageable Minions", "สกิลที่เรียก Minion"), ("Supports Skills that create Reviving Minions", "สกิลที่เรียก Minion ที่ฟื้นได้"),
    ("Supports Skills which place you in Ready Stance", "สกิลที่พาเข้า Ready Stance"),
]
COMMON = ["ใส่ซ้ำหลายสกิลได้ (ใช้ gem แยกสกิลละ 1 ชิ้น)", "ทำให้สกิลที่ใส่ต้องการ attribute เพิ่ม"]

# Skills granted by ascendancy nodes (no gem, no colour).
SPECIAL = {
    "Encase in Jade": ["ได้จาก Ascendancy Warbringer (Jade Heritage) ไม่ต้องตัด gem", "ได้ Jade 1 stack ทุกวินาที · กดแล้วใช้ Jade ทั้งหมดแลกเป็น Guard ตามเลือดสูงสุด", "ระหว่างมี Guard จะไม่ได้ Jade เพิ่ม"],
    "Liberator's Chariot": ["ได้จาก Ascendancy Knight (Glorious Entrance) ไม่ต้องตัด gem", "ต้องมี Glory เต็มก่อน (ได้ Glory จากการโจมตีศัตรู)", "Mana 7.2 ต่อครั้ง · กดค้าง (Channelling) เพื่อขี่รถศึก"],
    "Summon Squire": ["ได้จาก Ascendancy Knight (Esteemed Mentor) ไม่ต้องตัด gem", "ใส่อุปกรณ์และสกิลให้ Squire ได้ในหน้า Skills", "Cast Time 1 วิ"],
}


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("'", "")).strip("-")


def base_name(title):
    return re.sub(r"\s+(I|II|III)([/–-](I|II|III))*$", "", title)


def support_hits(title):
    b = base_name(title)
    return [k for k in SUPPORTS if k == b or re.fullmatch(re.escape(b) + r" I+", k)]


def rng(s):
    return s.replace("-", "–")


def skill_req(r):
    out = []
    gl = re.match(r"\((\d+)", r["gem_level"])
    lv = re.search(r"Level \((\d+)-(\d+)\)", r["requires"])
    line = f"Gem Tier {gl.group(1) if gl else '?'}"
    if lv:
        line += f" · ตัวละคร Lv{lv.group(1)}+ (gem Lv20 ต้องตัวละคร Lv{lv.group(2)})"
    out.append(line)
    at = re.findall(r"\(([\d-]+)\) (Str|Dex|Int)", r["requires"])
    if at:
        out.append(" · ".join(f"{a} {rng(v)}" for v, a in at))
    ws = [WEAP[c] for c in r["category"].split(",") if c in WEAP]
    if ws and "Attack" in r["tags"].split(","):
        out.append("อาวุธ: " + " / ".join(ws))
    m, cost = r["meta"], []
    mm = re.search(r"\(?([\d.\-]+)\)? manaMana", m)
    if mm:
        cost.append(f"Mana {rng(mm.group(1))} ต่อครั้ง")
    rs = re.search(r"(\d+)Reservation", m)
    if rs:
        cost.append(f"ใช้ Spirit {rs.group(1)} (เปิดค้างไว้)")
    ct = re.search(r"([\d.]+)Cast Time", m)
    if ct:
        cost.append(f"Cast Time {float(ct.group(1)):g} วิ")
    if cost:
        out.append(" · ".join(cost))
    return out


def support_req(title):
    hits = support_hits(title)
    if not hits:
        return None
    d = SUPPORTS[hits[0]]["description"]
    tgt = next((v for k, v in SUPMAP if d.startswith(k)), d.split(".")[0])
    out = ["ใส่ได้กับ: " + tgt]
    if len(hits) > 1:
        out.append("มีหลายระดับ (" + " / ".join(h.split()[-1] if h != base_name(title) else "I" for h in sorted(hits)) + ") เลขสูง = แรงกว่า")
    return out + COMMON


def colour_label(c, title=""):
    if c == "none":
        return "ไม่มีสี (สกิลจากโล่)" if title == "Parry" else "ไม่มีสี (สกิลจาก Ascendancy)"
    p = c.split("-")
    return "สี" + "+".join(TH[x] for x in p) + " (" + "/".join(x.upper() for x in p) + ")"


def fix_tag(tag, kind, title, missing):
    if kind in ("skill-pill", "mini-skill"):
        c = SKILL_COL.get(slug(title))
        if c:
            tag = re.sub(r" skill-c-[\w-]+", "", tag).replace(f'class="{kind}', f'class="{kind} skill-c-{c}', 1)
            tag = re.sub(r'data-tip-type="([^"]*)"',
                         lambda m: 'data-tip-type="' + re.sub(r" · (สี[^\"]*\)|ไม่มีสี[^\"]*\))$", "", m.group(1)) + " · " + colour_label(c, title) + '"',
                         tag, count=1)
        else:
            missing.add(f"colour:{title}")
        req = SPECIAL.get(title) or (skill_req(SKILLS[title]) if title in SKILLS else None)
    else:  # gem-chip
        cs = {SUP_COL[slug(h)] for h in support_hits(title) if slug(h) in SUP_COL}
        if len(cs) == 1:
            c = cs.pop()
            tag = re.sub(r'class="gem-chip gem-\w+"', f'class="gem-chip gem-{c}"', tag, count=1)
            tag = re.sub(r'data-tip-type="[^"]*"', f'data-tip-type="Support Gem · {SUP_LABEL[c]}"', tag, count=1)
        else:
            missing.add(f"colour:{title}")
        req = support_req(title)
    if "data-tip-req" not in tag:
        if req:
            tag = tag.replace(f'data-tip-title="{html.escape(title, quote=True)}"',
                              f'data-tip-title="{html.escape(title, quote=True)}" data-tip-req="{html.escape("|".join(req), quote=True)}"', 1)
        else:
            missing.add(f"req:{title}")
    return tag


def main(paths):
    for p in paths:
        p = Path(p)
        s = p.read_text(encoding="utf-8")
        missing = set()

        def sub(m):
            return fix_tag(m.group(0), m.group(1), html.unescape(m.group(2)), missing)

        s = re.sub(r'<\w+ class="(skill-pill|mini-skill|gem-chip)[^"]*" data-tip-title="([^"]+)"[^>]*>', sub, s)
        p.write_text(s, encoding="utf-8", newline="")
        print("ok", p.name, "missing:", sorted(missing) or "-")


if __name__ == "__main__":
    main(sys.argv[1:])
