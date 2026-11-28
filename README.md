# Ксения Хлыстова — Вселенная внутри тебя

Immersive multilingual website with a real WebGL camera orbiting a full-height botanical sculpture. The 3D source scene is made with **Blender 4.5 LTS on the owner's Mac**. Russian is default; English and Uzbek Latin have localized pages and metadata.

## Run and build

```sh
npm ci
npm run dev
npm run build
npm run preview
```

Vite reports the actual local port; it advances if another project occupies 4173. Production files are in `docs/` and publish from `main:/docs` to GitHub Pages. Base path is `/ksenia-khlystova/`; change `vite.config.ts`, route generator, font asset paths and metadata for a custom domain.

## Blender sources

- `blender/inner-universe.blend`: editable full-height image-derived sculpture, individual roses/stems, forest curves, roots, fireflies, a two-turn animated camera and a full-body review camera. Textures are packed.
- `blender/build_universe.py`: reproducible local scene construction and export; uses the existing local Blender installation.
- `scripts/build-sculpture.py`: builds an approximate visual hull from the generated transparent figure. Requires Pillow and NumPy.
- `public/assets/woman-blender.glb`, `forest-blender.glb`, `roots-blender.glb`: exports actually loaded by the site.
- `public/assets/camera-path.json`: camera control points in the web coordinate system.

Rebuild the local visual hull first, then run:

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python blender/build_universe.py
npm run build
```

**Visual limitation:** this is an image-derived mesh with estimated depth and reverse side, not an anatomically sculpted or scanned human. The front texture follows the supplied reference and the generated full-body continuation. Side/back likeness is approximate. The original brief's photorealistic all-angle sculpt and optical refraction need further manual sculpting in the supplied Blender file. An external image-to-3D generation was not completed: the connected fal account had no credits. No fal upload or generation succeeded. The fallback is entirely local. Replacing the sculpture export does not require rewriting the site.

## Content and forms

- `src/content.ts`: centralized RU/EN/UZ dictionaries, editable service descriptions and configuration.
- `BRIEF.md` and `/brief.html`: 34 content questions. The web brief saves only to the visitor's own browser and downloads answers as Markdown. No server submission.
- No qualifications, prices, contact details or testimonials are invented. Proposed service areas and the sample article are explicitly marked. The sample article is excluded from the sitemap and marked noindex.
- Booking/contact forms are intentionally disabled until a real service and approved privacy wording exist. They never display fabricated success.
- Configure `config.bookingEndpoint` and `config.contactEndpoint` with HTTPS endpoints accepting JSON `{name,email,message,consent,language,kind}`. Successful service response must be HTTP 2xx and JSON `{success:true}`. Add server validation, spam protection, retention rules and notifications at the selected service. No keys belong in client code. Confirm all policies and configure contact details before opening bookings.

## Interaction and accessibility

A persistent Three.js scene uses a Catmull-Rom spiral from the face to below the feet. Scroll upward reverses the camera path. Volumetric coloured particles, flowering, butterflies, lighting and the environment respond to scroll. Compact translucent panels form a staircase with a half-panel vertical gap and open internal pages in new tabs. Menu exposes every primary page. Root footer finishes the journey.

Ambient audio is off by default and starts only by an explicit click. Reduced motion follows system preferences and has a persistent manual toggle. Browser-local language selection is remembered at the root URL. Keyboard focus, skip link, native disclosure widgets, modal Escape dismissal and WebGL fallback are supported. On small screens the pixel ratio and particle density are reduced. Petals use instancing; Blender forest exports are joined for fewer draw calls. Fonts are hosted locally.

## Deployment

`npm run build` creates 33 localized HTML routes, canonical/hreflang metadata, Open Graph image, sitemap, robots, entry redirect and 404. GitHub Pages serves `docs/`. Rebuild and commit `docs/` after content/source updates. Keep dependencies pinned with `package-lock.json`.

## Review notes

This is a published design version pending the owner's brief and a further sculpture refinement pass. The core navigation and 3D experience are implemented. Content-dependent services are explicitly unavailable until configured; this is not an open consultation booking service yet.
