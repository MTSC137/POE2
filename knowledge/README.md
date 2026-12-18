# PoE 2 Build Knowledge Base (patch 1.0 "Conquerors of Wraeclast")

ฐานข้อมูลสำหรับวิเคราะห์/ออกแบบ build ตาม workflow ใน `../CLAUDE.md`
เก็บข้อมูลเมื่อ **2026-12-17** (สัปดาห์แรกของ 1.0, launch 11 Dec 2026) — ตัวเลขอาจเปลี่ยนตาม patch; ถ้าการตัดสินใจขึ้นกับตัวเลขไหน ให้เช็กซ้ำบน Mobalytics

## แหล่งข้อมูล

| ที่มา | ใช้ทำอะไร |
|---|---|
| mobalytics.gg/poe-2/builds, /tier-list | meta builds, tier list ascendancy, โครงไกด์ build จริง |
| mobalytics.gg/poe-2/database (skill/support/spirit gems) | รายชื่อ + tags + ค่าสถิติ gem ทุกตัว |
| mobalytics.gg/poe-2/guides (class/ascendancy overview) | สรุปคลาส/ascendancy 1.0 |
| pathofexile2.wiki.fextralife.com/Gems | ระบบ gem พื้นฐาน, ไอคอน |
| pathofexile2.com/game/passive-skill-tree (`/internal-api/content/game-passive-skill-tree`) | passive tree จริงของ GGG: keystone, notable, ascendancy nodes |

## ไฟล์ในโฟลเดอร์นี้

| ไฟล์ | เนื้อหา | วิธีใช้ |
|---|---|---|
| `data/skill-gems.tsv` | skill gem 639 ตัว: `name, category(อาวุธ/ประเภท), tags, gem_level, requires, meta, description, stats` | `grep -i -P '^Cyclone\t'` / กรองคอลัมน์ category เช่น `sword` |
| `data/support-gems.tsv` | support gem 705 ตัว: `name, tags, description, stats` | grep ตาม tag เช่น `Melee`, `Strike`, `Bleed` |
| `data/ascendancies.md` | ทุก node ของทุก ascendancy (stats เต็ม) | อ่านเฉพาะหัวข้อ ascendancy ที่สนใจ |
| `data/passive-keystones.md` | keystone 38 อัน + พื้นที่คลาสที่ใกล้ | |
| `guides/*.txt` | ไกด์ campaign 1.0 (รางวัลถาวรแต่ละ Act), วิธี Ascend 4 รอบ, endgame progression | วางแผนเล่นทีละ Act (หัวข้อ #progress) |
| `data/unique-armour-accessories.md` | unique armour 273 + แหวน/สร้อย/เข็มขัด 106 + req + mods | เลือก armour/accessories unique ให้ build |
| `data/unique-weapons.md` | อาวุธ unique 125 ชิ้น แยกตามประเภทอาวุธ + req + mods | เลือกอาวุธ unique ให้ build (หัวข้อ #uniques) |
| `data/passive-notables.tsv` | notable 1,066 อัน + คลาสที่ใกล้ + ระยะ | grep ตามคำ เช่น `Strike`, `Bleed`, `Stance` |
| `classes/*.txt` | ไกด์ Mobalytics: ภาพรวม 10 คลาส + ascendancy 26 ตัว (ไม่มีหน้าแยกของ Abyssal Lich) + beginner guide + สรุป 1.0 | อ่านไฟล์ของคลาสที่เกี่ยวข้องก่อนวิเคราะห์ |
| `data/raw/` | dump ดิบ (JSON) — สร้าง index ใหม่ด้วย `python -I knowledge/tools/build_index.py A:/poe2/knowledge` | |

หมายเหตุ: `gem_level` ตัวแรก = **Gem Tier** (เช่น Cyclone `(7-20)` = Tier 7 → ตัด gem ได้ตอนมี Uncut Gem ระดับ 7+). คอลัมน์ category ว่าง = spell/minion/สกิลจากไอเทม/ascendancy (ดู tags แทน)

## กลไกหลักของ PoE 2 ที่ต้องคิดทุกครั้ง (1.0)

**Gem**
- Skill Gem ไม่ได้อยู่ในช่องไอเทม: ใส่ใน Skill Panel (G) ได้สูงสุด ~9 สกิล; ทุกคลาสใช้ gem ไหนก็ได้ แต่หลายสกิล **ต้องใช้อาวุธเฉพาะ** (ดู category)
- ได้ gem จาก **Uncut Gem** → Gemcutting; ระดับ Uncut กำหนด tier ที่ตัดได้ (Tier 1…13+)
- Support socket เริ่ม 2 ช่อง → เพิ่มเป็น 3/4/5 ด้วย Lesser/Greater/Perfect **Jeweller's Orb** — ใส่ให้สกิลหลักก่อน
- **Support ตัวเดียวกันใส่ซ้ำหลายสกิลได้** (ใช้ gem แยกสกิลละ 1 ชิ้น; ยืนยันจาก planner ของ build 1.0 หลายตัวบน Mobalytics) และ support หลายตัวมีเลข I/II/III (tier สูงกว่าแรงกว่า)
- แต่ละ support เพิ่ม attribute requirement ของสกิลนั้น (+5); ไกด์ 1.0 แสดง **Support Gem Capacity** ตาม Str/Dex/Int ด้วย → build ต้องมี attribute พอ
- Support มีสี (แดง Str / เขียว Dex / ฟ้า Int); notable **Gem Enthusiast** (ฝั่ง Duelist/Mercenary) ให้บัฟถ้ามี support สีเดียวกันครบ 10 ตัว
- Support ใช้กับสกิลได้เมื่อ **tag ตรงกัน** (เช่น AoE support กับสกิล AoE)
- **Lineage Support** = support พิเศษ (เช่น Medved's Felling, Uruk's Smelting) แรงแต่แพง/หายาก
- **Spirit Gems / Persistent buff** (Herald, Banner, Berserk, Aura, Companion ฯลฯ) จอง **Spirit**; Spirit ได้จากเควสต์ + ไอเทม (โดยเฉพาะ body armour/sceptre) → ต้องทำ Spirit budget เสมอ
- **Meta Gems** (Cast on X, Invocation) สะสม Energy แล้ว trigger spell ที่ socket ไว้
- **Kalguuran Skills / Runic Ward** (ตั้งแต่ 0.5): ไม่มีสี, ใช้ Runic Ward แทน mana, ไม่สน attribute/อาวุธ

**อาวุธ & Weapon Set**
- มี 2 weapon set (Master-at-Arms ได้ set ที่ 3 + Weapon Mastery ฟรี); ผูกสกิลกับ set ได้ → สลับอัตโนมัติ
- Passive point บางส่วนจัดสรร **แยกตาม weapon set** ได้ (ไกด์ใช้สีแดง/น้ำเงินแยก set)
- **ดาบ (ใหม่ 1.0)**: ระบบ **Stance** — Ready / Blood / Sand. กดค้างสกิลดาบเพื่อเข้า stance แล้วสกิลถัดไปแรงขึ้น/เปลี่ยนรูปแบบ → ดาบ = เล่นเป็นคอมโบ (Knight เข้าถึง Blood Stance ง่าย)
- อาวุธอื่น: Mace (slam/stun/armour break), Quarterstaff (Monk combo/elemental), Spear (Huntress melee+throw), Bow, Crossbow (ammo/grenade), Dagger (Shadow, ใหม่), Talisman (Druid shapeshift), Wand/Staff/Sceptre (caster/minion), Trap (Shadow, ใหม่)

**ป้องกัน**: Armour (ลด phys hit, สาย Str) / Evasion (หลบ, คู่กับ Deflection, สาย Dex) / Energy Shield (หลอดที่สอง, สาย Int); endgame ควรโฟกัส 1–2 อย่าง. Resist cap สำคัญ (Fire/Cold/Lightning + Chaos). Dodge roll ไม่โดน stun ตอน sprint ถึงตาย
- Charms สูงสุด 3 (ตาม belt) + Life/Mana flask; Runes ใส่ socket ไอเทม (Artificer's Orb เพิ่ม socket)

**ตัวละคร**
- Ascendancy เลือกตอน Trial แรก (Act 2); ได้ 2 แต้มต่อ trial รวม **8 แต้ม** — node ปลายทางมัก "เลือก 1 จากหลายตัวเลือก" (choice nodes)
- Respec passive ด้วย gold ที่ The Hooded One; เปลี่ยน ascendancy ได้โดยทำ trial สูงสุดใหม่
- Campaign 1.0 = 6 Acts; มี **quest reward ถาวร** (resist, stun threshold, charm slot ฯลฯ) — ไกด์ build ควรระบุตัวเลือก
- 1.0: jewel socket ย้ายเข้าไปใน cluster (ต้องเดินผ่าน small passive)

## คลาส & Ascendancy (12 คลาสใน data; เล่นได้ 10)

| คลาส | Attr เริ่ม (S/D/I) | โซนเริ่มบน tree | อาวุธเด่น | Ascendancy (tier ลีกสตาร์ท Mobalytics) |
|---|---|---|---|---|
| Warrior | 15/7/7 | ล่างซ้าย (Str) | Mace, Shield | Titan **S**, Warbringer **A**, Smith of Kitava C |
| Ranger | 7/15/7 | ล่างขวา (Dex) แชร์ Huntress | Bow | Pathfinder **S**, Deadeye **A** |
| Huntress | 7/15/7 | ล่างขวา (Dex) | Spear (+ Buckler) | Amazon **A**, Spirit Walker **A**, Ritualist D |
| Sorceress | 7/7/15 | บน (Int) แชร์ Witch | Staff, Wand | Stormweaver B, Chronomancer B, Disciple of Varashta B |
| Witch | 7/7/15 | บน (Int) | Sceptre, Wand (minion/chaos/curse) | Infernalist **A**, Lich B, Blood Mage D, Abyssal Lich (ยังไม่จัด) |
| Mercenary | 11/11/7 | ล่างกลาง แชร์ Duelist | Crossbow, Grenade | Tactician **S**, Gemling Legionnaire **S**, Witchhunter C |
| Duelist (ใหม่ 1.0) | 11/11/7 | ล่างกลาง | **Sword** (1H/2H/dual) | Master-at-Arms **S**, Knight C |
| Monk | 7/11/11 | บนขวา แชร์ Shadow | Quarterstaff, unarmed | Acolyte of Chayula **S**, Martial Artist **S**, Invoker C |
| Shadow (ใหม่ 1.0) | 7/11/11 | บนขวา | **Dagger, Trap**, Stealth/Shades | Infiltrator **S**, Assassin B |
| Druid | 11/7/11 | บนซ้าย (Str/Int) | Talisman (Bear/Wolf/Wyvern form), Staff | Shaman **A**, Oracle B |

(Marauder / Templar มีใน tree data แต่ไม่มี ascendancy — ไม่ใช่คลาสที่เล่นได้. **Abyssal Lich** มีชื่อใน tree data แต่ไม่มี node ของตัวเองใน data ที่เก็บมา และยังไม่ถูกจัด tier — ถ้าจะใช้ต้องเช็กเพิ่ม)

Tier list = "ลีกสตาร์ทสบายแค่ไหนใน Softcore Trade" ไม่ใช่เพดานพลัง; ทุก ascendancy เคลียร์เนื้อหาได้หมด. เหตุผลแต่ละตัวอยู่ในหัวข้อ "Meta notes" ด้านล่าง

## Meta notes 1.0 (จาก tier list + build ยอดนิยม)

- **Duelist/ดาบ**: Cyclone ถูก nerf ก่อนเปิด — ต้อง setup 2 stance (Engage → Gladiator's Prowess → Cyclone, ใช้ Greentusk ใน weapon set 3) ไม่งั้นใช้ Charged Slash ไปก่อน; ช่วงเลเวล = Bloodied Blade (เข้า stance) + Charged Slash. ดาบ "คอมโบเยอะ ลงโทษมือใหม่". Gemling Legionnaire อาจเป็น ascendancy ดาบ/Cyclone ที่ดีที่สุด. Knight: Squire AI อ่อน, Chariot เป็น meme
- **Shadow**: Infiltrator (Dart Trap แรงมาก, อาจโดน nerf), Perma Eclipse dagger builds ยอดนิยม
- **Monk**: Acolyte of Chayula (node Decay เพิ่ม flat chaos ทุก hit), Martial Artist (crit gloves แรงมาก)
- **Mercenary**: Tactician (Supporting Fire, double Herald), Gemling (quality bonus)
- **Warrior**: Titan (mace buff), Warbringer (armour break clear), Smith of Kitava (ช่วยเรื่องไอเทม)
- **Witch**: Infernalist (mana stacking/Pacts ~30% more), Lich (chaos DoT: Essence Drain/Contagion ดีกว่า crit)
- **Ranger/Huntress**: Pathfinder (crossbow day-one), Deadeye (Tailwind, Ice Shot), Amazon (accuracy→crit, ดาบ 2 มือคู่ + Bringer of Rain), Spirit Walker (Tame Beast "monkey")
- Build ยอดนิยมบน Mobalytics (verified 1.0): Radiant Grief Ritualist, Spark/Comet Stormweaver, Stormlord Duelist, Cyclone/Charged Slash Master-at-Arms, ED Contagion Infernalist/Lich, Chaos Trapper Chayula, Shadow dagger/Eclipse, Ice Shot Deadeye, Plant Oracle, Whirling Trinity Martial Artist, Zoo Companion Huntress, Aftershock Titan, Fire Cyclone Smith of Kitava

## Checklist วิเคราะห์ความเป็นไปได้ (ขั้นที่ 2)

1. **แก่นของ ref** — ตัวละคร/ไอเดียทำอะไร (อาวุธ, ธาตุ, ท่าไม้ตาย, minion, ความเร็ว, แท็งก์) → แปลงเป็นคำของเกม (tags)
2. **สกิลที่มีจริง** — grep `skill-gems.tsv` ตามอาวุธ/tag; เช็ก Gem Tier (ได้ตอนไหน) และอาวุธที่บังคับ
3. **คลาส/ascendancy** — ascendancy ไหนขยายแก่นนั้น (`data/ascendancies.md`) + โซนเริ่มบน tree ใกล้ notable ที่ต้องการ (`passive-notables.tsv`)
4. **การสเกลดาเมจ** — ธาตุ/กายภาพ/chaos, hit vs DoT/ailment (Bleed/Ignite/Poison/Shock/Freeze), crit vs non-crit; support ที่เข้ากัน (`support-gems.tsv`) โดยไม่ใช้ support ซ้ำ
5. **Spirit budget** — buff/herald/banner/minion รวมแล้วพอไหม
6. **Attribute** — สกิล+support ต้องการ Str/Dex/Int เท่าไร (Support Gem Capacity)
7. **ป้องกัน** — Armour/Evasion/ES + life/recovery + resist; keystone ที่เกี่ยวข้อง
8. **เลเวลลิ่ง** — สกิลช่วงแรก (Tier 1–5) ก่อนได้สกิลหลัก
9. **งบ/ของ** — ต้องพึ่ง unique/lineage support แพงไหม; ทางเลือกงบต่ำ
10. **ความง่ายสำหรับมือใหม่** — กี่ปุ่ม, คอมโบซับซ้อนไหม, ตายง่ายไหม
11. **สรุป** — ทำได้ / ทำได้บางส่วน (ปรับตรงไหน) / ไม่แนะนำ (เพราะอะไร + ทางเลือกใกล้เคียง)

## โครงร่างฉบับร่าง (ขั้นที่ 3) — text เท่านั้น

1. ชื่อ build + แรงบันดาลใจ (ref) + concept 1 ประโยค
2. Quick info: คลาส → ascendancy, อาวุธ, ธาตุ/ประเภทดาเมจ, ระดับความยาก, งบ, เหมาะกับ (เคลียร์แมพ/บอส/มือใหม่)
3. จุดเด่น 3–4 ข้อ
4. ลำดับ Ascendancy 1→4 (8 แต้ม) + เหตุผล
5. สกิลหลัก + supports (ระบุ I/II/III), สกิลรอง, Spirit gems + Spirit budget, weapon set
6. ของสวมใส่: stat priority ต่อช่อง, unique ที่ช่วย (ถ้ามี) + ตัวเลือกงบต่ำ
7. Passive tree: ทิศทาง/notable/keystone สำคัญ
8. วิธีเล่น: คอมโบ/ลำดับกด, รับมือบอส
9. ช่วงเลเวล (Act 1–6) สกิลที่ใช้ก่อนถึง build จริง
10. **ข้อดี / ข้อเสีย / คำแนะนำ**
11. คำถามเปิดสำหรับ Q&A (ขั้นที่ 4)
