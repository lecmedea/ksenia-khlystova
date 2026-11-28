# The Inner Universe — revision world bible

The screen is a scroll-controlled journey around a glass woman, with one botanical volume and small spatial navigation panels.

## World and assets

- Units: the woman is 8 world units tall; Blender Z becomes Three.js Y. Normalized native scroll `p` is reversible and deterministic.
- Woman: CC0 MakeHuman adult female topology, shaped and posed in local Blender. Continuous front, sides and back, fitted to the owner’s measured front/back/profile silhouettes. A fixed facial UV patch supplies the reference skin/eyes/lips on the real head; no flat visual hull. Packed Blender source retains actual volume.
- Surface: clear dielectric glass, IOR 1.46, low roughness, transmission 1, opacity 1, restrained aqua absorption, environment highlights. No floral surface texture.
- Interior: one static set of 3D roses, small curved leaves and stems, including the closed glass bun. Petal geometry carries fixed colour detail from the reference rose, with crimson and pink albedo variants. Each flower's bounding sphere fits inside the body with a margin, and every exported botanical vertex is checked against the closed mesh. World positions never swap with camera direction.
- Butterflies: user's animated butterfly source, supplied as glTF/BLEND/FBX variants. Export one packed GLB in Blender and use its real clips in AnimationMixer. No replacement sphere wings.
- Environment: existing emerald forest and turquoise reflections; rose/champagne accents. Existing Cormorant Garamond and Manrope typography.

## Chapters and camera

| Chapter | p | Focus |
| --- | ---: | --- |
| Awakening | 0–.12 | Face, glass highlights and botanical head interior |
| About | .14–.28 | Shoulders, first orbiting navigation panel |
| Emotions | .28–.44 | Heart and the same interior roses seen from another angle |
| Path | .44–.60 | Waist, increasing dust/light |
| Trust | .60–.76 | Legs and continued spiral |
| New beginning | .76–.88 | Feet and final panel |
| Roots | .88–1 | Separate luminous root network below the feet |

Camera and DOM planes share the same camera matrix. Native document scroll owns exact navigation; a damped value owns visual interpolation. Portrait viewports get an explicit camera pullback and FOV override. No wheel trapping.

## Panels and spacing

Panels are real 3D DOM planes, transformed with Three.js camera/object matrices. Their centers follow a helical track around the woman's vertical axis. Plane tangent, perspective, facing and depth affect the visible plane. The world pitch compensates for the next plane’s projection depth so a front chapter retains the intended visible gap. HTML links remain semantic and open in a new tab.

Previous free gap: 0.5 panel height. Revised free gap: 1 panel height, so center pitch is 2 panel heights. This is the explicit 2× gap contract; the spiral step and world-space pitch use it, instead of unrelated CSS left/top offsets. Desktop width ≤310px, mobile ≤210px, with a projected area cap of 5% of the viewport. Header and bottom controls have reserved safe areas.

## Interactions and failures

Real panel links support keyboard focus and pointer activation; reverse scroll restores the same positions. Hidden/back-facing panels cannot intercept clicks. Reduced motion stops ambient clips and uses stable chapter views. WebGL failure retains the illustrated poster and normal HTML navigation. No external submission is introduced.

## Budgets and QA

Target ≤300k visible triangles on mobile and ≤90 draw calls. Separate shader compilation/loading from steady frame timing. Validate 1440×900, 768×1024 and 390×844; front, quarter, side, back and roots; slow/fast/reverse, resize and reload at depth. Check internal flower containment, watertight body, zero floral surface maps, actual butterfly clips, 2× panel gap constants, readable controls and zero JS exceptions. Record measured results and remaining visual differences in VALIDATION.md.
