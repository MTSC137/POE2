# Wraeclast Codex — PoE 2 build hub (static site)

Static HTML/CSS/JS, no build step. Thai-language beginner build guides for Path of Exile 2 (patch 1.0 "Conquerors of Wraeclast").
Preview locally: `python -m http.server 8765 --directory A:/poe2` (config in `.claude/launch.json`, name `poe2-static`).

## Build-crafting workflow (the user's process — follow it every time)

1. **User asks / gives a reference** — a build idea, often from an in-game character or an anime/manga character to turn into their own build.
2. **Feasibility analysis** — check the idea against the knowledge base (`knowledge/`): which class/ascendancy, which skills/supports actually exist in 1.0, weapon requirements, damage scaling, defences, budget. Say plainly what works, what doesn't, and the closest workable alternative.
3. **Text draft** — a full build write-up in chat (text only, Thai, beginner-friendly): class → ascendancy order, main skills + supports, spirit gems, gear priorities, passive direction, how to play / combo, leveling notes, **pros / cons / recommendations**.
4. **Q&A loop** — discuss and adjust with the user until the direction is agreed. Do not create files during steps 1–4.
5. **Only when the user says "สร้างbuildลงเว็บ"** — create the guide page in `guides/` and add its card to `index.html` (see "Adding a guide page" below).

## Knowledge base — read before analysing any build

- `knowledge/README.md` — **start here**: 1.0 mechanics summary, class/ascendancy roster, meta/tier list, build-analysis checklist.
- `knowledge/data/skill-gems.tsv` — all 639 skill gems (name, weapon/category, tags, requirements, description, stats). Grep it, don't read it whole.
- `knowledge/data/support-gems.tsv` — all 705 support gems.
- `knowledge/data/ascendancies.md` — every ascendancy node with its stats (GGG tree data).
- `knowledge/guides/` — Mobalytics 1.0 text guides: campaign checklist (permanent rewards per act), how-to-ascend (trial keys per round), endgame progression, map bosses, power leveling.
- `knowledge/data/unique-armour-accessories.md` — 379 unique armours (body/helmet/gloves/boots/shields/foci) + rings, amulets, belts; raw in `raw/mobalytics-unique-armour-accessories.json`.
- `knowledge/data/unique-weapons.md` — all 125 unique weapons (1.0) by weapon class with requirements and mods; raw + icon URLs in `raw/mobalytics-unique-weapons.json`.
- `knowledge/data/passive-keystones.md`, `passive-notables.tsv` — keystones / notables with nearest class start area.
- `knowledge/data/raw/` — raw dumps (Mobalytics DB, GGG passive tree JSON, Mobalytics class/ascendancy guides). `knowledge/tools/build_index.py` rebuilds the index files from them.

Sources: mobalytics.gg/poe-2 (builds, DB, tier list, class guides), pathofexile2.wiki.fextralife.com (Gems), pathofexile2.com passive tree (`/internal-api/content/game-passive-skill-tree`). Data captured 2026-12-17 (1.0 launch week): numbers may change with patches — re-check a skill on Mobalytics if a decision hinges on it.

## Adding a guide page (step 5)

- Copy the structure of an existing build guide, e.g. `guides/amazon-crit-bleed-sword-guide.html`: `<nav class="topbar">` with 5 anchor links, `<header class="hero">` (badges, h1, hero-sub, hero-desc, hero-quick ×4), then 5 sections `#highlights`, `#ascendancy` (asc-step ×4), `#skills` (skill-row → skill-pill + gems-wrap of gem-chip), `#gear`, `#play` (step-box, warn-box). Per-guide colour via `:root { --accent; --accent-bright; --accent-soft }`.
- Shared CSS `assets/css/guide-common.css`; scripts `../assets/js/tooltip.js`. Tooltips: any element with `data-tip-title`, `data-tip-type`, `data-tip-desc`. Every tooltip also gets `data-tip-req` (requirements, lines split by `|`): skills → Gem Tier + character level, Str/Dex/Int, weapon, mana/Spirit/cast time; supports → what it can support (Thai), tiers I/II/III, the one-skill-per-character rule. Take values from `knowledge/data/*.tsv`. After changing `tooltip.js` or CSS, bump the `?v=N` query on every page (current: `?v=6`).
- Gem chips: `gem-chip gem-str|gem-dex|gem-int` (red/green/blue). Use the real in-game colour from `knowledge/data/support-gem-colors.json` (slug → str/dex/int, from Mobalytics `gemAttribute`); `data-tip-type` = `Support Gem · สีแดง (STR)` / `สีเขียว (DEX)` / `สีฟ้า (INT)`. Missing slug: open the gem's Mobalytics page in the browser and read `gemAttribute` from `window.__PRELOADED_STATE__`. Skill gems: add `skill-c-<colour>` to `skill-pill` / `mini-skill` (str, dex, int, str-dex, dex-int, none = ascendancy skill) from `knowledge/data/skill-gem-colors.json`, and end `data-tip-type` with e.g. `· สีแดง+เขียว (STR/DEX)`. 
- **Icons: local only**, from `assets/icons/` (Fextralife wiki PNGs; Mobalytics PNGs named `*-icon-mobalytics.png` for skills the wiki lacks). Never hot-link remote images. `<img src="../assets/icons/<file>" alt="<Gem Name>" width=".." height="..">`. Find a file with `ls assets/icons | grep -i <name>`; some supports use the wiki's old name (Concentrated Area → `Concentrated_effect_…`, Magnified Area → `Area_of_effect_…`, Prolonged Duration → `More_duration_…`, Rapid Attacks → `Faster_attacks_…`, Cooldown Recovery → `Reduce_cooldown_…`, Bleed → `Bleed_chance_…`, Shock → `Conduction_…`). If no icon exists, download the 64×64 PNG from the Mobalytics CDN (`https://cdn.mobalytics.gg/cdn-cgi/image/format=png,width=64,height=64,fit=contain/assets/poe-2/images/game/Art/2DArt/SkillIcons/<Name>.webp`, path shown on the gem's Mobalytics page) into `assets/icons/`.
- **Every build has a `#uniques` section "ของ Unique ที่เหมาะกับบิลด์"** (between `#gear` and `#play`; nav link "5. ของ Unique", play becomes 6) with two groups: ⚔️ weapons (2–3 of the build's weapon type, from `knowledge/data/unique-weapons.md`) and 🛡️ armour & accessories (3–4 from `knowledge/data/unique-armour-accessories.md`: body/helmet/gloves/boots/ring/amulet/belt), each with leveling vs endgame stage and a reason, plus an "avoid" note when a tempting unique conflicts with the build. Add picks to `PICKS` (weapons) and `GEAR_PICKS` (armour/accessories) in `knowledge/tools/add_unique_section.py` and run `python -I knowledge/tools/add_unique_section.py` (inserts/refreshes section, nav and numbering). Icons: `assets/icons/<Name>-unique-icon-mobalytics.png`, downloaded from the item's Mobalytics icon URL (in the raw JSON) via `https://cdn.mobalytics.gg/cdn-cgi/image/format=png,height=128,fit=contain/assets/poe-2/<path>.webp`. Also include these uniques in the step-3 text draft.
- **Every build has a `#progress` section "ไกด์เล่นทีละ Act → Endgame"** (after `#play`, nav "7. Act → Endgame"): 8 stages (Act 1–6, early endgame Maps T1–T10, late endgame) with approximate level range, skills unlocked (use gem level requirements from `skill-gems.tsv`), ascendancy round (1st Act 2 Sekhemas, 2nd Act 3 Trial of Chaos, 3rd area 60–74, 4th 75+), gear/uniques by level + Spirit (30 Act 1, 60 Act 3, 100 Act 5), permanent-choice advice (Act 3 Venom Vial, Act 4 Kaom/Rakiata + Tests) and a tip. Shared campaign checkpoints live in `COMMON`; add the build to `BUILDS` in `knowledge/tools/add_progression_section.py` and run it. Sources: `knowledge/guides/*.txt` (1.0 campaign checklist, how-to-ascend, endgame progression). Include this plan in the step-3 draft too.
- Add a card in `index.html` (`guide-card theme-*`, `data-group="build"`, `data-tags`), and update the hard-coded counts in the filter pills and `buildCount`.
- Verify in the browser via the local server: all images load, tooltips work.

## Conventions

- Page text in Thai, game terms in English (skill/gem/stat names exactly as in game).
- Code, comments, commit messages in English.
