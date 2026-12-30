# UNWRITTEN — Official 3D Production Pipeline

Version 1.1 · 2026-12-30 · Applies to every future UNWRITTEN episode and Short.

This document is the operating rule set of the UNWRITTEN 3D production system. It works
together with `MASCOT_IDENTITY/` (the approved mascot), `3D_REFERENCE_LIBRARY/` (approved
assets only), `3D a valider/` (objects waiting for approval) and `production/` (source code).

```
UNWRITTEN_3D/
├── README.md                  project overview, current state, quick start
├── UNWRITTEN_PIPELINE.md      this rule set
├── MASCOT_IDENTITY/           THE GUIDE — approved recurring mascot (model, rig, code, references)
├── 3D_REFERENCE_LIBRARY/      approved reusable 3D assets only (+ index)
├── 3D a valider/              pending objects: preview JPGs + source models + index
└── production/                production source: mascot, street, object builders, catalogue tools
```

The rest of the repository (`projects/`, `skills/`, `kit/`, `docs/`) is unrelated to
UNWRITTEN.

---

## 1. The recurring mascot — THE GUIDE (approved)

THE GUIDE is the permanent, approved recurring main visual character of UNWRITTEN.

Before any new video:

1. Locate `MASCOT_IDENTITY/` and inspect its contents.
2. Read `MASCOT_IDENTITY/README.md`.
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

## 4. 3D asset reference library (`3D_REFERENCE_LIBRARY/`)

A permanent collection of **approved** reusable 3D assets: vehicles, buildings and architectural
elements, furniture, street objects, trees and vegetation, interior objects, scientific
equipment, technology and machines, everyday objects, environmental props and special objects
created for hypothetical scenarios.

For every approved object keep, when available: original model, `.blend`, `.glb`, textures,
materials, associated assets, preview JPG, a short description and modelling/rendering notes.
Organise by category folders; one clear unique name per object; no unnecessary duplicates.

### Reuse rules (every new video)

1. Search the approved library first.
2. Identify existing assets that match the new scene.
3. Reuse approved models whenever appropriate.
4. Adapt placement, lighting, materials or animation without damaging the source asset.
5. Create a new model only when no approved asset fits.

**Only assets explicitly approved by the owner may enter the library.** Generated objects are
never approved automatically. Silence is not approval.

## 5. Pending validation area (`3D a valider/`)

Review area for newly created reusable objects that are not approved yet.

For every new reusable object:

1. Create the object from the production code.
2. Render a clean studio preview JPG: neutral background, good lighting, readable geometry and
   materials, useful camera angle, 960 × 960, Cycles + OIDN. Add a 4-view sheet (front, side,
   back, three-quarter) when useful.
3. Name previews consistently with the asset: `<asset_name>_preview.jpg`,
   `<asset_name>_views.jpg`. Use the library category folder name as the object category
   (`02_vehicles`, `04_street_objects`, `05_furniture`, `06_trees_vegetation`,
   `11_environmental_props`, ...).
4. Place the preview in `3D a valider/`.
5. Preserve the source model in `3D a valider/_sources/<asset_name>/` (`.blend` + `.glb` + raw
   renders), traceable from the preview.
6. Keep the index `3D a valider/README.md` (and `_sources/manifest.json`) up to date: object
   name, preview file, source model location, formats, date created, validation status.
7. Wait for the owner's explicit approval. Do not assume that silence means approval.

**Approval workflow**

| Step | Action |
|---|---|
| Owner approves an object | Run `python3 pipeline.py approve <asset_name>` from `production/` (or do the same steps by hand): it copies the source asset and previews to `../3D_REFERENCE_LIBRARY/<category_folder>/<asset_name>/`, adds the entry to `../3D_REFERENCE_LIBRARY/approved.json`, removes the object from `3D a valider/` and regenerates both indexes. Approved ids are filtered out of `pending.py`, so a rebuild never lists them as pending again. |
| Owner rejects an object | Do not add it to the library. Keep or remove the pending files as instructed. |
| Revised version needed | Never overwrite an approved asset: give the revised asset a new id (for example a new name) and keep the old version, then send the new version through `3D a valider/` again. |

Tools (in `production/`):

```bash
# build + export .blend/.glb + render raw studio views for all pending assets (resumable)
./bl45.sh -b --factory-startup -P pending.py -- all
# composite previews/sheets and rewrite 3D a valider/README.md
python3 pipeline.py pending
# rewrite 3D_REFERENCE_LIBRARY/README.md + index.json + category READMEs from approved.json
python3 pipeline.py library
```

Status (2026-12-30): the library holds **12 approved assets** — THE GUIDE mascot (in
`MASCOT_IDENTITY/`) and 11 street objects: the 3 trees, swan-neck street lamp, park bench,
litter bin, kerb bollard, Morris column, café table set, terrace planter and traffic light.
The current pending catalogue is the 4 parked cars (`car_sedan_sand`, `car_hatch_crimson`,
`car_suv_navy`, `car_van_cream`), awaiting approval, in `3D a valider/README.md`.

Note on buildings: the street buildings are **facade kits** (front wall with windows, shop
front and roof pieces, but no side or rear walls and no closed volume). They are set dressing
for the street and are not exported as reusable assets. A closed, reusable building shell
kit is the next recommended object to model and send through `3D a valider/`.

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
   `production/out/`, `*.log`, `*.blend1`, `raw/`, `views/`, `__pycache__/`).
4. Keep essential assets and documentation in the repository.
5. Check for secrets before committing: never commit API keys, passwords, tokens, credentials,
   `.env` files or private information.
6. Commit with a meaningful message, push the branch, open/refresh the pull request.
7. If a GitHub operation fails: read the error, fix the cause, retry once if it is safe; if it
   cannot be solved safely, record the limitation, keep all local changes and continue.

## 9. Production checklist (every new episode)

- [ ] Read `MASCOT_IDENTITY/README.md`; reuse `the_guide.blend` / `production/mascot.py`.
- [ ] Define the episode's new protagonist (name, age, role, look, personality, goals, arc).
- [ ] Search `3D_REFERENCE_LIBRARY/`; reuse approved assets. Never modify approved sources.
- [ ] Model missing objects; preview them into `3D a valider/` with sources and index row.
- [ ] Ask for approval before any new object enters the library.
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
| Approved library | 12 assets: THE GUIDE (`MASCOT_IDENTITY/`, indexed in `3D_REFERENCE_LIBRARY/01_mascot/`) + 11 street objects (3 trees, lamp, bench, bin, bollard, Morris column, café set, planter, traffic light). |
| Pending review | 4 parked cars (`car_sedan_sand`, `car_hatch_crimson`, `car_suv_navy`, `car_van_cream`) in `3D a valider/`: previews, 4-view sheets, sources, index; awaiting owner approval. |
| Episode 001 | Ethan Carter remains protagonist; no full episode master is stored in this folder. |
| Mascot in Episode 001 | Role fixed (guide/presenter); integration into an Episode 001 render is the next production step. |
