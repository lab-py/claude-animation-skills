# UNWRITTEN — Official 3D Production Pipeline

Version 1.2 · 2026-12-30 · Applies to every future UNWRITTEN episode and Short.

Operating rule set of the UNWRITTEN 3D production system. It works together with
`UNWRITTEN_OFFICIAL_PROMPT.md` (the official video prompt), `MASCOT_IDENTITY/` (the approved
mascot), `3D référence/` (approved assets only), `3D à valider/` (objects waiting for
approval, one JPEG each) and `production/` (source code).

```
UNWRITTEN_3D/
├── README.md                     project overview, current state, quick start
├── UNWRITTEN_OFFICIAL_PROMPT.md  official video prompt (mascot, protagonist, loop ending)
├── UNWRITTEN_PIPELINE.md         this rule set
├── MASCOT_IDENTITY/              THE GUIDE — approved recurring mascot (model, rig, code, references)
├── 3D référence/                 approved reusable 3D assets, flat files + index (no folder per object)
├── 3D à valider/                 objects waiting for approval: ONE JPEG per object + README
├── episode_001/                  Episode 001 master (82.0 s seamless loop), contact sheet, README with loop evidence
└── production/                   production source: mascot, street, object builders, catalogue tools
```

The rest of the repository (`projects/`, `skills/`, `kit/`, `docs/`) is unrelated to
UNWRITTEN.

---

## 1. The recurring mascot — THE GUIDE (approved)

THE GUIDE is the permanent, approved recurring main visual character of UNWRITTEN.

Before any new video:

1. Locate `MASCOT_IDENTITY/` and inspect its contents.
2. Read `MASCOT_IDENTITY/README.md` and `UNWRITTEN_OFFICIAL_PROMPT.md`.
3. Reuse the original assets directly: `the_guide.blend` (rig + performance) or the
   `production/mascot.py` builder.
4. Preserve the exact visual identity: geometry, proportions, colours (`#08090D` obsidian body,
   `#F2F0EA` ivory eyes with amber iris, `#FF7417` ember orbital ring, `#D99A52` gold accents),
   inset eyes, thin 304° ring, no arms, no legs, no robot parts.
5. Never rebuild the mascot from scratch when the original model exists. Never replace it with
   a generic AI-generated character or a look-alike.

The mascot must look like the same character in every episode.

## 2. Personality and role

THE GUIDE is curious, intelligent, mysterious, observant, expressive, occasionally humorous and
emotionally engaging. It is the recurring guide and visual presenter: it opens hypothetical
scenarios, accompanies the viewer through the story and reacts to important events.

It can float through environments, observe objects, direct attention to details with its
movements, react with expressive eyes, move toward or away from the camera, appear in cinematic
establishing shots and interact with its environment when appropriate.

Use it strategically — never constantly — so each appearance stays meaningful.

## 3. A different human protagonist every episode

The mascot is permanent; the human protagonist changes with every episode. For each new
episode, define the protagonist before writing shots:

- a unique name (do not reuse Ethan Carter by default);
- an age and a profession or role;
- a detailed appearance;
- a coherent personality;
- personal goals, strengths and weaknesses;
- an emotional development arc;
- a meaningful objective inside the hypothetical scenario.

The protagonist lives the hypothetical events directly (emotions, decisions, actions).
THE GUIDE introduces and accompanies the viewer through that experience. The two roles are
distinct and must not be merged.

**Episode 001 — Ethan Carter.** Ethan Carter stays the protagonist of the
"disappearance of humanity" story. His narrative importance is preserved. THE GUIDE is the
recurring guide who introduces and accompanies the viewer through Ethan's experience; it does
not replace Ethan's emotions, decisions or actions.

## 4. Approved 3D reference folder (`3D référence/`)

A permanent collection of **approved, reusable 3D assets**: vehicles, buildings and
architectural elements, furniture, street objects, trees and vegetation, interior objects,
scientific equipment, technology and machines, everyday objects, environmental props and
special objects created for hypothetical scenarios.

Layout — **flat files, no folder per object**:

| File | Role |
|---|---|
| `<name>.blend` | Reference Blender 4.5.3 model (full procedural materials, origin at base centre, front faces −Y). |
| `<name>.glb` | glTF 2.0 exchange export (simplified PBR). |
| `<name>.jpg` | 960 × 960 studio preview of the approved object. |
| `<name>_views.jpg` | Optional 4-view sheet (face, side, back, 3/4). |
| `approved.json` | Index source: metadata of every approved object. |
| `index.json` · `README.md` | Generated index and documentation (`pipeline.py library`). |

The mascot THE GUIDE stays in its dedicated identity folder `MASCOT_IDENTITY/` and is indexed
with the other approved objects.

### Reuse rules (every new video)

1. Search `3D référence/` first.
2. Reuse approved models whenever appropriate: no regeneration, no new validation.
3. Adapt placement, lighting, materials or animation without damaging the source file.
4. Create a new model only when no approved asset fits.
5. Never overwrite an approved asset with a revised version: give it a new id and keep the old one.

**Only assets explicitly approved by the owner enter `3D référence/`.** Generated objects are
never approved automatically. Silence is not approval.

## 5. Validation folder (`3D à valider/`)

Review area for newly created reusable objects that are not approved yet. It contains
**one single JPEG per object** (`<name>.jpg`, 960 × 960 studio preview, Cycles + OIDN, neutral
grey backdrop) and its `README.md`. No sub-folders and no 3D files there.

For every new reusable object:

1. Build the object from the production code (`pending.py`): the `.blend` + `.glb` working
   files and the raw renders stay in `production/build/<name>/` (ignored by git, rebuildable
   in ~1 s), and the object's sheet is recorded in `production/pending.json` (name, category,
   description, dimensions, notes).
2. Only its preview JPEG is written into `3D à valider/<name>.jpg`; the 4 raw studio views
   stay in `production/build/<name>/raw/` for the approval sheet.
3. Wait for the owner's explicit approval. Do not assume that silence means approval.

**Approval workflow**

| Step | Action |
|---|---|
| Owner approves an object | From `production/`, run `python3 pipeline.py approve <name>`: it moves `<name>.blend` + `<name>.glb` into `../3D référence/`, moves the JPEG there as `<name>.jpg` (**deleting it from `3D à valider/`**), adds `<name>_views.jpg` when the 4 raw views exist, updates `../3D référence/approved.json`, `README.md`, `index.json`, and removes the working folder `production/build/<name>/`. If the working sources were cleaned, `approve` rebuilds them from code first (`pending.py -- <name> --source-only`). Approved ids are filtered out of `pending.py`, so a rebuild never lists them as pending again. |
| Owner rejects an object | Delete its JPEG in `3D à valider/` and its sheet in `production/pending.json`. It never enters `3D référence/`. |
| Revised version needed | Never overwrite an approved asset: give the revised asset a new id (new name) and send it through `3D à valider/` again. |

Tools (in `production/`):

```bash
# build + export .blend/.glb + render raw studio views for all pending objects (resumable)
./bl45.sh -b --factory-startup -P pending.py -- all
# composite the preview JPEGs and rewrite 3D à valider/README.md
python3 pipeline.py pending
# rewrite 3D référence/README.md + index.json from approved.json
python3 pipeline.py library
# owner approval: move one object from 3D à valider/ into 3D référence/
python3 pipeline.py approve <name>
```

Status (2026-12-30): `3D référence/` holds **16 approved assets** — THE GUIDE mascot (in
`MASCOT_IDENTITY/`), 11 street objects (3 trees, swan-neck street lamp, park bench, litter
bin, kerb bollard, Morris column, café table set, terrace planter, traffic light) and the
4 parked cars (`car_sedan_sand`, `car_hatch_crimson`, `car_suv_navy`, `car_van_cream`),
approved by the owner on 2026-12-30. `3D à valider/` is empty.

Note on buildings: the street buildings are **facade kits** (front wall with windows, shop
front and roof pieces, but no side or rear walls and no closed volume). They are set dressing
for the street and are not exported as reusable assets. A closed, reusable building shell
kit is the next recommended object to model and send through `3D à valider/`.

## 6. Official ending — seamless loop

Every Short ends with an **intentional seamless loop**, never a traditional end card.

- The ending feels like a natural continuation of the story and leaves a compelling final
  thought or question.
- Use the mascot's expression or movement when appropriate.
- Lead visually and narratively toward the opening of the video: return to a composition, camera
  movement, lighting or action that connects naturally with the first frame.
- **The final frame must match or closely connect to the first frame.** No visible jump, no
  abrupt light change, no sudden character position change.
- Audio: no abrupt music cut, no artificial silence at the end; narration and sound design must
  be compatible with the loop.
- Do not force a loop if it damages the story: prefer a natural, satisfying narrative transition.

**Loop check before delivery**

1. Compare the last frame and the first frame side by side (and as a back-to-back playback).
2. Frame-to-frame difference between last and first frame should be of the same order as the
   difference between ordinary consecutive frames (no visible cut in lighting, camera or
   position).
3. Audio at the end must join the audio at the start without a click, a gap or a cut.

## 7. No episode ending graphics

At the end of every episode:

- no "UNWRITTEN EPISODE 001", no episode number, no "EP. 001" tag;
- no credits, no generic subscription screen, no unnecessary text, no long branded outro;
- no traditional end card, no generic logo animation, no abrupt fade to black.

The final seconds stay cinematic and story-driven. Episode numbers belong in file names and
metadata only.

## 8. GitHub integration and backup

Repository: `origin` = `https://github.com/lab-py/claude-animation-skills.git`
(GitHub account `lab-py`). Work on the dedicated working branch and open a pull request to
`main`; do not rewrite shared history.

Workflow for UNWRITTEN changes:

1. Inspect `git status`, branches, remotes and the current diff.
2. Stage only UNWRITTEN project files (never other projects, never other chats' files).
3. Do not commit temporary renders, caches or huge intermediate files (see `.gitignore`:
   `production/out/`, `production/build/`, `*.log`, `*.blend1`, `__pycache__/`).
4. Keep essential assets and documentation in the repository: `3D référence/` (approved
   assets), `3D à valider/` (pending JPEGs), `MASCOT_IDENTITY/`, `production/` code.
5. Check for secrets before committing: never commit API keys, passwords, tokens, credentials,
   `.env` files or private information.
6. Commit with a meaningful message, push the branch, open/refresh the pull request.
7. If a GitHub operation fails: read the error, fix the cause, retry once if it is safe; if it
   cannot be solved safely, record the limitation, keep all local changes and continue.

## 9. Production checklist (every new episode)

- [ ] Read `UNWRITTEN_OFFICIAL_PROMPT.md` and `MASCOT_IDENTITY/README.md`; reuse `the_guide.blend` / `production/mascot.py`.
- [ ] Define the episode's new protagonist (name, age, role, look, personality, goals, arc).
- [ ] Search `3D référence/`; reuse approved assets. Never modify approved sources.
- [ ] Model missing objects; preview them as one JPEG each in `3D à valider/`.
- [ ] Ask for approval before any new object enters `3D référence/`.
- [ ] Build the short with THE GUIDE used strategically; keep the approved identity untouched.
- [ ] End on a seamless loop; no end card, no episode number, no credits, no logo outro.
- [ ] Check loop frame match and audio continuity; record measured evidence.
- [ ] Update `.gitignore`, check for secrets, commit only project files, push, open/update PR.

## 10. Error handling

When a tool, script, dependency, render or integration fails: inspect the error, find the cause,
apply a reasonable fix, verify it. If it still fails after reasonable attempts, record the
limitation, preserve completed work, switch to an alternative method, skip the blocked item if it
is not essential and continue. Never pretend an operation succeeded. Never delete working files
to solve an unrelated problem. Deliverables come before endless experimentation.

## 11. Current state (2026-12-30)

| Item | State |
|---|---|
| Mascot | THE GUIDE, approved; identity folder `MASCOT_IDENTITY/` (`the_guide.blend`, `the_guide.glb`, identity sheet, reference still, 7.0 s reference short, code, `identity.json`). |
| Reference short | `MASCOT_IDENTITY/reference_short_7s.mp4` (7.0 s, 432×768, 24 fps, H.264); no end card. |
| 3D référence | 16 approved assets: THE GUIDE (`MASCOT_IDENTITY/`) + 11 street objects (3 trees, lamp, bench, bin, bollard, Morris column, café set, planter, traffic light) + 4 parked cars (`car_sedan_sand`, `car_hatch_crimson`, `car_suv_navy`, `car_van_cream`). |
| 3D à valider | Empty: no object waiting for approval. |
| Episode 001 | **Master produced 2026-12-30, 3D animation pass (rev 13)**: `episode_001/unwritten_ep001_loop.mp4` — 82.0 s, 1080×1920, 30 fps, H.264 + AAC 48 kHz stereo, −19.7 LUFS, 75 872 009 bytes (7.27 Mbps video); title "WHAT IF EVERY HUMAN VANISHED?" at the open; no end card, no episode number, no credits, no fade to black; loop seam measured (video 10.25 vs 9.3–9.8 between ordinary frames, audio seam jump 0.0084 below the last-3 s p99.9 of 0.0112). **All pictures are 3D renders**: the four 2.5D stills (55.15 s, 67 % of the timeline) were replaced by native 1080×1920 Cycles animated shots — `anim_traffic`, `anim_dusk`, `anim_overgrown`, `anim_rooftop_wide` (camera moves, wind Displace modifiers on trees and grass, drifting leaves/papers, Ethan rig, sun swell, birds). Details and timeline: `episode_001/README.md`; source: `production/episode001.py`, `production/episode001_editor_scene.tsx`. |
| Mascot in Episode 001 | THE GUIDE (unchanged `mascot.py` build) opens the Short, appears 4 times as guide (about 12.3 s of 82 s in total) and closes on the exact opening loop (source 0 → 2.0 s twice, last frame → first frame). |
