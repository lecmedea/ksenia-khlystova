# Ксения Хлыстова — Вселенная внутри тебя

Multilingual botanical website with one persistent 3D world. The revised sculpture is a continuous anatomical volume built in **Blender 4.5 LTS on the owner's Mac**, with real 3D roses, leaves and stems entirely inside it. It is not an extruded image. Russian is default; English and Uzbek Latin have localized pages and metadata.

## Run and deploy

```sh
npm ci
npm run dev
npm run build
npm run preview
```

Vite reports its actual port. Production output is `docs/`; GitHub Pages publishes `main:/docs` at `/ksenia-khlystova/`. For a custom domain adjust the base, route generator, local asset links and metadata. Rebuild and commit `docs/` after source/content changes.

## Blender source and assets

- `blender/inner-universe.blend`: packed, compressed editable scene with closed glass body, optical floral bun, separate individual internal roses/plants, forest, roots and animated spiral camera.
- `blender/build_volume.py`: shapes/poses the CC0 MakeHuman female topology; preserves front, sides and back, hands and feet. `reference_fit.py` fits measured silhouette profiles from the owner’s full-height references.
- `blender/botanical_volume.py`: creates curled 3D petals, layer vertex colors and internal plant placement. The accepted final vertices are checked against the closed body with BVH ray intersections. Intersecting placements are rejected.
- `blender/build_universe.py`: builds and exports the complete scene. Requires the local Blender app and the checked-in CC0 sources under `reference/makehuman`.
- `public/assets/woman-blender.glb`: actual runtime glass/garden geometry, compressed with Draco. The decoder is hosted locally under `public/assets/draco`, matching the installed Three.js package.
- `public/assets/botanical-volume.json`: reproducible interior dust/flower layout and containment report, including boundary/nonmanifold/outside counts.
- `blender/butterfly-packed.blend`: the user's textured butterfly rig, with a flight cycle authored on the actual wing bones.
- `blender/export_user_butterfly.py`: imports the complete user BLEND/JPEG with auto-execution disabled, excludes modelling helpers, merges the skinned insect and exports `public/assets/butterfly-user.glb`. The alternate user ZIP references an absent PNG, so it is not used as a runtime dependency.

Rebuild the 3D assets:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec --python blender/build_universe.py
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec --python blender/export_user_butterfly.py
npm run build
```

`blender/reference_face.py` places a fixed UV patch of the owner’s supplied face on the actual anatomical head. It is conventional texture mapping, not a camera-facing billboard or an identity scan. The internal 3D petals carry fixed colour detail sampled from one reference rose; the glass body itself has no floral map. The supplied source views remain local and Git-ignored under `reference/woman-views`; only measured profiles are committed. Public Blender/GLB files pack just two derived texture fragments: face 150×195 and rose 100×100. The earlier illustration remains the WebGL fallback. See ASSETS.md for provenance and licenses.

## Camera, panels and material contract

`src/Scene.ts` owns the WebGL scene, true transmissive glass, shared garden, butterfly mixers and reversible scroll camera. The body uses transmission 1, opacity 1, IOR 1.46, low roughness and environment reflections; no floral map is applied to its surface. The same opaque botanical meshes are refracted from every camera direction. Dust positions have interior clearance and only small bounded jitter.

`src/WorldPanels.ts` applies the same camera/object matrices to real HTML planes. The panels follow a helical track around the woman, with tangential orientation, perspective and back-facing/hidden interaction gating. The free-gap contract increased from 0.5× to 1× panel height; perspective depth compensation preserves that proportion at the front chapter. Projected panel area is capped at 5% of the viewport. Header and bottom controls have reserved safe areas.

Native scroll is authoritative. Exact state owns navigation; damped state owns visual interpolation. Mobile gets explicit pullback/FOV, reduced pixel ratio and fewer butterflies/particles. Reverse scroll restores the same scene and plane coordinates. Calm mode freezes ambient motion, including the user's butterfly rig. No wheel trapping or additional form submission is introduced.

See ART_DIRECTION.md for world/camera/material/interaction/budget ledgers and SKILLS_USED.md for the installed skills and primary source links.

## Editable content and forms

`src/content.ts` centralizes RU/EN/UZ text, proposed service areas and configuration. No qualifications, prices, contact details or testimonials are invented. The sample article is clearly marked, excluded from the sitemap and noindexed.

`BRIEF.md` and `/brief.html` contain 34 questions. The browser brief saves only locally and downloads Markdown answers; it sends nothing to a server.

Booking/contact forms are disabled until their real service endpoints and approved policy are configured. They never display fabricated success. Configure `config.bookingEndpoint`/`config.contactEndpoint` as HTTPS services accepting `{name,email,message,consent,language,kind}` and returning HTTP 2xx with `{success:true}` only when accepted. Server validation, spam handling, retention, notifications and legal/operator details belong to that service. Never put keys in client code.

## Checks

`npm run build` runs TypeScript and creates 33 localized routes, canonical/hreflang metadata, Open Graph, sitemap, robots, entry redirect and 404. Browser verification covers geometry/material state, supplied butterfly flight, spatial panels, area cap, reverse scroll and desktop/tablet/mobile screenshots. Functional checks cover internal routes, FAQ, hidden flower, form availability, brief persistence and fallback. Measured evidence and untested hardware limits are recorded in VALIDATION.md.
