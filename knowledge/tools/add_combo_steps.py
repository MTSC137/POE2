"""Build the 01-04 "how to play" boxes of #play as skill icons; the explanation lives in each icon's tooltip.

Add a build to COMBO (4 boxes: title, then skills in press order), then run:
    python -I knowledge/tools/add_combo_steps.py [guide.html ...]
A skill is (name, when, what to do, "condition|condition"); put the string OR between two alternatives.
Icon and gem colour come from the page's own #skills section, or EXTRA for skills that are not listed there.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
E = lambda t: html.escape(t, quote=True)
OR = "หรือ"
HINT = '<div class="hover-hint">💡 ชี้หรือแตะที่รูปสกิลเพื่อดูวิธีเล่น</div>'
EXTRA = {
    "Parry": ("skill-c-none", "../assets/icons/Parry-sword-skill-icon-mobalytics.png"),
}
WEIGHT = {1: "1fr", 2: "1.3fr", 3: "1.8fr", 4: "2.2fr", 5: "2.6fr"}

COMBO = {
    "blood-hunter-witchhunter-spear-guide.html": [
        ("พุ่งเฉือน", [("Rake", "ปุ่ม 1 · เปิดฝูง", "กดจากระยะไกล พุ่งเข้ากลางฝูง ทุกตัวที่โดนจะเลือดไหล", "ยิ่งพุ่งไกลยิ่งแรง (สูงสุด 2 เท่า)|โดนหลายตัวยิ่งดี Gouge ระเบิดได้ถึง 5 ครั้ง")]),
        ("เชือดต่อกัน", [("Cull The Weak", "ปุ่ม 2 · เก็บฝูง", "กดเมื่อศัตรูขึ้นไฮไลต์ พุ่งเชือดให้ตายทันทีแล้วพุ่งต่อตัวถัดไป", "เชือด 1 ตัว ฟื้นเลือด 12% จาก Life Drain|ศพที่เลือดไหลอยู่จะระเบิดจาก Herald of Blood")]),
        ("บอส: ปูเลือด", [
            ("Parry", "ปุ่ม 5 · เปิดบอส", "กดค้างรอรับท่าบอส ปัดสำเร็จแล้วบอสติด Parried", "อย่าปัดท่าที่ขึ้นแสงแดง|Parried อยู่ราว 2 วินาที ต้องกดท่าต่อไปทันที"),
            ("Disengage", "ปุ่ม 6 · ถอยตั้งระยะ", "กดทันทีหลัง Parry กระโดดถอยและได้บัฟให้ท่าถัดไป", "ได้ Ancestral Boost และ Frenzy Charge เฉพาะตอนบอสติด Parried|ถ้าบอสไม่ตี กดถอยเฉยๆ เพื่อเอาระยะพุ่งได้"),
            ("Rake", "ปุ่ม 1 · ปูเลือด", "พุ่งเป็นท่าแรกหลัง Disengage จากระยะไกล ให้ได้เลือดไหลก้อนใหญ่", "วิญญาณ 2 ตนตีซ้ำ และลำแสง Lunar Bombardment ลงตาม|กดท่าอื่นก่อน บัฟจะไปลงท่านั้นแทน"),
            ("Rapid Assault", "ปุ่ม 3 · ระเบิดผลึก", "แทงรัวทันทีหลัง Rake ยิงผลึก Haemocrystals และสะสม Glory", "บอสต้องเลือดไหลอยู่ก่อน|ตีโดนราว 10 ครั้ง Glory จะเต็ม"),
            ("War Banner", "ธง · ปักตอน Glory เต็ม", "ปักธงข้างบอส แล้วตีต่อในวงธง ตีแรงและเร็วขึ้น 25%", "ธงอยู่ราว 10 วินาที วงกว้างราว 6 เมตร|อย่าปักตอนบอสกำลังวิ่งหนี")]),
        ("บอส: ระเบิด", [
            ("Blood Hunt", "ปุ่ม 4 · ปิดรอบ", "กดหลัง Rake ราว 7 วินาที ระเบิด Blood Loss ที่สะสมไว้ แล้ววนกลับไปขั้น 03", "อย่ากดทันทีหลัง Rake เพราะกินเลือดไหลที่ติดอยู่"),
            ("Cull The Weak", "ปุ่ม 2 · ปิดงาน", "กดตอนบอสเลือดเหลือราว 5% ตายทันที", "Rare เชือดได้ที่ราว 10%")]),
    ],
    "amazon-crit-bleed-sword-guide.html": [
        ("เข้า Blood Stance", [
            ("Parry", "เปิด", "กดค้างรอรับท่าศัตรูด้วยดาบ ปัดสำเร็จแล้วศัตรูติด Parried", "อย่าปัดท่าที่ขึ้นแสงแดง"),
            ("Engage", "สวนหลัง Parry", "พุ่งแทงศัตรูที่ติด Parried ระเบิดรอบตัวและได้ Frenzy Charge", "ต้องกดตอนศัตรูยังติด Parried ถึงจะได้ Charge"),
            ("Bloodied Blade", "กดค้าง", "ใช้ Frenzy Charge เข้า Blood Stance และระเบิดเลือดใส่ทุกตัวที่โดน", "ต้องมี Frenzy Charge ก่อน")]),
        ("เล็งจุดอ่อนบอส", [("Perforate", "ปูเลือด", "เดินหาจุดอ่อนที่ขึ้นบนตัวบอส แล้วแทงให้ครบท่าสุดท้าย บอสจะเลือดไหล", "จุดอ่อนมาจาก Predatory Instinct (Ascendancy รอบ 1)|เลือดไหลมาจากท่าสุดท้าย อย่าหยุดกลางท่า")]),
        ("ฟันท่าใหญ่!", [("Worldcutter", "สายดาบสองมือ (2H)", "ฟันท่าใหญ่ใส่จุดอ่อนหลังบอสเลือดไหลแล้ว", "Worldcutter ไม่ทำเลือดไหลเอง ต้อง Perforate ก่อน|สายดาบมือเดียว (1H) ใช้ Perforate ซ้ำแทน")]),
        ("เร่งเลือดไหล!", [
            ("Haemorrhage", "เร่งเลือด", "ฟันซ้ำใส่บอสที่เลือดไหลอยู่ ให้เสียเลือดไวขึ้น", "บอสต้องเลือดไหลอยู่ก่อน"),
            ("Rending Dash", "ปิดท้าย", "พุ่งทะลุปิดท่า ศัตรูที่มี Blood Loss เสียเลือดเพิ่ม", "ใช้พุ่งหลบท่าบอสได้ด้วย")]),
    ],
    "black-swordsman-warbringer-dual-guide.html": [
        ("คำรามเปิด", [("Intimidate", "ปุ่ม 4 · เปิด", "คำรามใส่กลุ่มมอนหรือบอสก่อนเริ่มตี", "กดซ้ำได้ตลอด ไม่ต้องรอคูลดาวน์")]),
        ("ตั้งท่าดาบคู่", [("Bloodied Blade", "ปุ่ม 1 · กดค้าง", "กดค้างเข้า Ready Stance", "ถ้ามี Frenzy Charge จากการ Pin จะเข้า Blood Stance แทน")]),
        ("Starburst Stream", [("Perforate", "ปุ่ม 2 · ทำเลือดไหล", "ปล่อยต่อเนื่อง 2–3 ครั้ง ให้ถึงท่าสุดท้ายที่ทำเลือดไหล", "เลือดไหลไม่บวกกัน นับก้อนที่แรงสุด|แทงให้ครบท่า อย่าหยุดกลางท่า")]),
        ("Vorpal Strike", [
            ("Haemorrhage", "ปุ่ม 3 · ปิดท่า", "ฟันปิดใส่ศัตรูที่เลือดไหลอยู่ ระเบิดเลือด", "ศัตรูต้องเลือดไหลอยู่ก่อน"),
            ("Encase in Jade", "ปุ่ม 5 · ป้องกัน", "กดก่อนโดนท่าแรง เปลี่ยน Jade ทั้งหมดเป็น Guard", "ได้เมื่อ Lv75+ จาก Ascendancy รอบ 4|ระหว่างมี Guard จะไม่ได้ Jade เพิ่ม")]),
    ],
    "flame-alchemist-stormweaver-guide.html": [
        ("จุดไฟ", [("Flame Wall", "ปุ่ม 1 · จุดไฟ", "วางให้ฝูงยืนอยู่ในแนวไฟ", "Snap ใช้กับมอนที่ไม่ติดไฟไม่ได้ ต้องจุดไฟก่อนเสมอ")]),
        ("ดีดนิ้ว", [("Snap", "ปุ่ม 3 · ระเบิดลาม", "กดใส่ตัวกลางฝูง ระเบิดจะลามไปตัวที่ติดไฟ", "Snap กินไฟไป ต้องจุดใหม่ก่อนกดครั้งต่อไป")]),
        ("เก็บ Infusion", [("Living Bomb", "ปุ่ม 2 · เติม Infusion", "ฝังระเบิดใส่มอน แล้ว Fire Infusion จะลอยมาเอง", "Infusion ที่ Snap ทิ้งไว้ ต้องเดินผ่านเพื่อเก็บ|ฝูงใหญ่หรือบอสให้กดก่อน Flame Wall")]),
        ("เรียกฝนไฟ", [("Firestorm", "ปุ่ม 4 · ท่าใหญ่", "เรียกฝนไฟถล่มจุดเดียว ใช้กับ Rare ฝูงใหญ่ และบอส", "กดตอนมี Fire Infusion เท่านั้น ไม่มีแล้วแรงลดลงมาก")]),
    ],
    "kokuto-yoru-monk-chayula-guide.html": [
        ("ปั่นเก็บไฟม่วง", [("Cyclone", "กดค้าง · เคลียร์มอน", "หมุนเคลียร์มอนและดูดไฟสีม่วงให้เต็ม", "ปั่นไปเก็บ Rage ไปด้วย ไว้ใช้กับ Blood Rage")]),
        ("แปะคำสาป", [("Despair", "เจอบอส", "ร่ายลงพื้นใต้บอส ลดค่ากันเคออส", "ร่ายก่อนเปิดบัฟ")]),
        ("เปิดบัฟร่างเงา", [
            ("Blood Rage", "บัฟ 1", "เปลี่ยน Rage ทั้งหมดเป็น Frenzy Charge", "ต้องมี Rage จาก Cyclone ก่อน"),
            ("Echoing Strikes", "บัฟ 2", "ใช้ Frenzy Charge สร้างร่างเงาฟันซ้ำให้ท่าถัดไป", "ต้องมี Frenzy Charge อย่างน้อย 1 อัน|ท่าถัดไปต้องเป็น Worldcutter")]),
        ("ผ่าดาบดำ!", [("Worldcutter", "กดค้าง · ท่าไม้ตาย", "ชาร์จแล้วผ่าบอสด้วยพลังเคออสเต็มสแต็ก", "หันหน้าตอนชาร์จไม่ได้ เล็งให้ตรงก่อนกด")]),
    ],
    "soulreaver-lich-1h-sword-guide.html": [
        ("โยนคำสาป", [("Despair", "เปิดทุกครั้ง", "ร่ายลงกลางฝูงก่อนเริ่มตี ลดค่ากันเคออส", "ทำให้ศพระเบิดตอนมอนตายด้วย")]),
        ("คุมระยะห่าง", [("Sand Scour", "ถอยเข้า Stance", "ถอยฉากออกจากฝูงและเข้า Stance ให้ปลอดภัย", "ใช้แทรกระหว่างสกิลอื่นเพื่อหลบได้")]),
        ("สาดสกิลดาบ", [
            ("Slicing Winds", "สายคมลม", "ยิงคมลมระยะ 5 เมตรใส่ฝูง", "เลือกเล่นสายใดสายหนึ่ง ไม่ต้องกดครบ"), OR,
            ("Earthrend", "สายสายฟ้า 1", "ปักดาบลงพื้นระยะไกล", "กดก่อน Charged Slash"),
            ("Charged Slash", "สายสายฟ้า 2", "ยิงสายฟ้าชิ่งไปหลายตัว", "กดหลัง Earthrend")]),
        ("ระเบิดศพ!", [("Blink", "ถอยรอ ES", "มอนตายแล้วศพระเบิดเองทั้งกลุ่ม ไม่ต้องกด ถ้าเกราะ ES ลดให้วาร์ปถอยรอเด้ง", "มีคูลดาวน์ เก็บไว้ใช้ตอนจำเป็น")]),
    ],
    "tenno-heika-banzai-duelist-guide.html": [
        ("ปั่นเก็บเกจ", [("Cyclone", "เคลียร์มอน", "ปั่นเก็บเกจ Rage และ Glory ให้เต็ม", "Glory ใช้กับ Liberator's Chariot|Rage ใช้กับ Blood Rage")]),
        ("ชนสตันบอส", [("Liberator's Chariot", "กดค้าง · เปิดบอส", "ขี่รถศึกพุ่งชนให้บอสติดสตันนิ่งๆ", "ต้องมี Glory เต็มก่อน")]),
        ("กดบัฟ 3 ปุ่ม", [
            ("Blood Rage", "บัฟ 1", "เปลี่ยน Rage ทั้งหมดเป็น Frenzy Charge", "ต้องมี Rage จาก Cyclone ก่อน"),
            ("Intimidate", "บัฟ 2", "คำรามเพิ่มดาเมจก่อนฟัน", "กดใกล้บอส"),
            ("Echoing Strikes", "บัฟ 3", "ใช้ Frenzy Charge สร้างร่างเงาฟันซ้ำให้ท่าถัดไป", "กดเป็นบัฟสุดท้าย ท่าถัดไปต้องเป็น Worldcutter")]),
        ("ผ่าปิดฉาก!", [("Worldcutter", "กดค้าง · ท่าไม้ตาย", "ชาร์จให้เต็มหลอดแล้วปล่อย ผ่าบอสทีเดียวจบ", "หันหน้าตอนชาร์จไม่ได้ รอให้บอสติดสตันหรือแช่แข็งก่อน|Act 1–4 ยังไม่มี ใช้ Blade Plunge แทน")]),
    ],
    "thunder-breathing-master-at-arms-guide.html": [
        ("เก็บดาบ", [("Bloodied Blade", "ปุ่ม 1 · กดค้าง", "กดค้างเพื่อเข้า Ready Stance", "ทำก่อน Charged Slash ทุกครั้ง")]),
        ("ชักฟันสายฟ้า", [("Charged Slash", "ปุ่ม 2 · ท่าหลัก", "ปล่อยหมุนฟัน ยิงสายฟ้าเด้ง Shock ทั้งกลุ่ม", "กดจาก Ready Stance|ใช้ดาบสองมือ ถือดาบคู่แล้วดาเมจลด 30%")]),
        ("Thunderclap and Flash", [("Rending Dash", "ปุ่ม 3 · พุ่งต่อ", "พุ่งทะลุไปกลุ่มถัดไป แล้ววนกลับไปขั้น 01", "ได้ตั้งแต่ Lv14")]),
        ("เจอบอส", [
            ("Shock and Awe", "ปุ่ม 4 · เปิดบอส", "กดก่อนเริ่มตีบอส แล้วกดใหม่ทันทีที่ Glory เต็ม", "ได้ตั้งแต่ Lv52|ต้องมี Glory เต็ม"),
            ("Charged Slash", "ปุ่ม 2 · ตีต่อ", "ฟันต่อเนื่องเก็บ Glory ไว้กด Shock and Awe รอบใหม่", "กดจาก Ready Stance")]),
    ],
}


def harvest(page):
    """name -> (colour class, icon src) from the page's skill pills."""
    out = {}
    for m in re.finditer(r'<div class="skill-pill ([^"]*)" data-tip-title="([^"]+)"[^>]*>\s*<img[^>]*src="([^"]+)"', page):
        out.setdefault(html.unescape(m.group(2)), (m.group(1).strip(), m.group(3)))
    return out


def icon(entry, skills):
    name, when, what, conds = entry
    cls, src = skills.get(name) or EXTRA[name]
    return (f'<span class="combo-skill {cls}" role="img" aria-label="{E(name)}: {E(what)}" data-tip-title="{E(name)}" data-tip-type="{E(when)}" '
            f'data-tip-desc="{E(what)}" data-tip-req="{E(conds)}"><img src="{src}" alt="" width="44" height="44"></span>')


def row(items, skills):
    parts = []
    for i, it in enumerate(items):
        if it == OR:
            continue
        nxt = items[i + 1] if i + 1 < len(items) else None
        sep = "" if nxt is None else f'<span class="combo-arrow{" combo-or" if nxt == OR else ""}">{OR if nxt == OR else "→"}</span>'
        parts.append(f'<span class="combo-step">{icon(it, skills)}{sep}</span>')
    return "".join(parts)


def build(fname, page):
    skills, boxes = harvest(page), COMBO[fname]
    counts = [sum(x != OR for x in items) for _, items in boxes]
    out, col = [], 0
    for n, (title, items) in enumerate(boxes):
        # Two-column layout on small screens: long combos, and boxes that would sit alone, take the full width.
        wide = counts[n] > 2 or (col == 0 and (n + 1 == len(boxes) or counts[n + 1] > 2))
        col = 0 if wide else 1 - col
        out.append(f'<div class="step-box{" combo-wide" if wide else ""}"><div class="step-n">0{n + 1}</div><div class="step-t">{E(title)}</div>'
                   f'<div class="combo-row">{row(items, skills)}</div></div>')
    cols = " ".join(WEIGHT[c] for c in counts)
    return f'<div class="grid-4 combo-grid" style="--combo-cols: {cols}; margin-bottom: 16px;">{"".join(out)}</div>'


def main():
    for fname in sys.argv[1:] or COMBO:
        fname = Path(fname).name
        p = ROOT / "guides" / fname
        s = p.read_text(encoding="utf-8")
        a = s.index('<section id="play"')
        b = s.index("</section>", a)
        play = s[a:b]
        play, n = re.subn(r'<div class="grid-4[^\n]*?</div></div></div>(?=\s*\n)', lambda m: build(fname, s), play, count=1)
        assert n == 1, f"{fname}: step grid not found"
        if HINT not in play:
            play, n = re.subn(r"(</h2></div>)", lambda m: m.group(1) + HINT, play, count=1)
            assert n == 1, f"{fname}: section head not found"
        p.write_text(s[:a] + play + s[b:], encoding="utf-8", newline="")
        print("ok", fname)


if __name__ == "__main__":
    main()
