# Validation — 2026-11-28, full-height reference revision

## Geometry and assets
- Closed Blender body: 53514 vertices, 53512 faces, 0 boundary and 0 nonmanifold edges.
- 338 retained 3D roses; 236830 final botanical vertices checked against the body/bun; 0 outside. Rejected placements are recorded in botanical-volume.json.
- No floral map on the glass body. A separate fixed facial UV patch uses the supplied reference; internal 3D petals carry fixed rose-colour detail. Live material uses transmission 1, opacity 1 and IOR 1.46.
- Draco-compressed live sculpture: 2351412 bytes; local matching decoder.
- The user’s native butterfly mesh/UV/JPEG/rig is used; a flight cycle is authored on its actual wing bones. Hidden modelling helpers are excluded.

## Browser evidence

| Viewport | Maximum render calls | Maximum submitted triangles* | Maximum visible panel area |
| --- | ---: | ---: | ---: |
| 1440×900 | 39 | ≈0.82M | 3.20% |
| 768×1024 | 30 | ≈0.81M | 4.81% |
| 390×844 | 30 | ≈0.81M | 4.80% |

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
- The body is fitted from the supplied front/back/profile silhouettes, with a fixed facial UV patch on actual 3D head geometry. Visual matching is approximate: the anatomical head/hand shapes, glass bun and internal flower arrangement still differ from the references. This is not an identity scan. The new scene was tested in Chrome via Playwright; the actual Samsung phone was not remotely controlled; its viewport and reported problem were reproduced in browser tests.
- Public credentials, contacts, prices, service integration and final policy still await the existing brief. Booking submissions remain disabled.

The denser garden increases submitted triangles above the earlier revision. Physical Samsung Browser performance has not been measured. Full-height front/side/back and face look-development renders were inspected before deployment; numeric containment checks do not establish exact visual fidelity.

Public GLB embedded-image audit: only face 150×195 and rose 100×100 fragments. Full source PNGs are Git-ignored and absent from the deployment; editable public Blender file likewise packs only the two fragments plus the authored forest environment.
