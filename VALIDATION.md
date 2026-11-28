# Validation — 2026-11-28, volumetric revision

## Geometry and assets
- Closed Blender body: 53514 vertices, 53512 faces, 0 boundary and 0 nonmanifold edges.
- 184 retained 3D roses; 115286 final botanical vertices checked against the body; 0 outside. Rejected placements are recorded in botanical-volume.json.
- No floral/portrait map on the glass surface. Live material uses transmission 1, opacity 1 and IOR 1.46.
- Draco-compressed live sculpture: 923868 bytes; local matching decoder.
- The user’s native butterfly mesh/UV/JPEG/rig is used; a flight cycle is authored on its actual wing bones. Hidden modelling helpers are excluded.

## Browser evidence

| Viewport | Maximum render calls | Maximum submitted triangles* | Maximum visible panel area |
| --- | ---: | ---: | ---: |
| 1440×900 | 39 | 520416 | 3.20% |
| 768×1024 | 29 | 515916 | 4.81% |
| 390×844 | 29 | 515916 | 4.80% |

*The renderer counter includes the opaque transmission/refraction capture pass as well as the final pass; it is not a unique scene-triangle count. These are Chrome on the local Mac measurements, not physical Samsung Browser GPU measurements.

- TypeScript and production build pass.
- Six camera states per viewport tested: 0, .125, .25, .43, .65 and 1.
- True-volume marker, zero surface maps/outside plants and actual butterfly flight clip checked in the browser.
- Real CSS3D camera/object matrices, ≤5% projected area, 2× clear-gap contract and reverse world-coordinate restoration checked.
- No horizontal overflow or JavaScript exceptions in the tested desktop, tablet and mobile layouts.
- 30 localized internal routes, FAQ, hidden flower/Escape, disabled unconfigured form fields, 34-field brief persistence, mobile menu and WebGL fallback pass.
- Codex in-app browser also used to inspect the optical material and activate the spatial chapter links.

## Source and scope
- One stationary 3D garden is refracted from every camera angle; image-derived relief and synthetic sphere butterflies are removed from the live experience.
- The face is an artistic anatomical sculpture inspired by the reference, not an identity scan. The actual Samsung phone was not remotely controlled; its viewport and reported problem were reproduced in browser tests.
- Public credentials, contacts, prices, service integration and final policy still await the existing brief. Booking submissions remain disabled.
