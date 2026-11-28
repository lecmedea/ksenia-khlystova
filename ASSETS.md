# Visual assets

Built-in image generation tool was used for both raster assets. No fal upload or generation succeeded. Both results are copied into this project; the site does not depend on private generated-image paths.

## Full-height sculpture

Saved as `public/assets/sculpture.png` and `public/assets/sculpture.webp`.

Prompt: “Create a website sculpture asset from the supplied reference: the same elegant adult woman sculpture made of clear optical glass filled with lush pink and crimson roses, tiny green leaves and botanical stems. Keep the same face, nose, lips, glass bun hairstyle, proportions, posture and 3/4 profile looking left. Extend the cropped figure into a complete full body, head to both feet and toes, standing upright gracefully with arms down, legs together, no pedestal. Botanical flowers densely cover torso and pelvis; nonsexual fine-art sculpture, no anatomical explicitness. Photorealistic optical glass with bright cyan edge reflections and realistic refraction. Entirely transparent background, isolated cutout, no forest, no text, no watermark. Tall portrait composition.”

The initial prototype used this front image as its silhouette/texture source. That approach was replaced by the revised continuous volume described below. The image now serves only as a lightweight fallback/editorial illustration. The original PDF is not published in the repository. The owner’s later full-body references remain local and Git-ignored under `reference/woman-views`. Only the required derived face/rose fragments are packed in the public model; full source PNGs are excluded.

## Forest

Saved as `public/assets/forest.webp`; a resized Open Graph image is `public/assets/og.jpg`.

Prompt: “Original enchanted ancient forest at blue hour, enormous twisting tree trunks framing a luminous turquoise clearing, bioluminescent ferns, tiny pink flowers, hanging roots and vines, glowing white butterflies and fireflies, atmospheric silver mist, soft god rays, a distant waterfall, dark emerald and teal with delicate rose and champagne glows. Photorealistic fantasy film environment, rich natural organic details, layered depth, no people, no sculpture, no writing, no watermark. Very wide landscape composition, calm spacious center, dark edges.”

## 3D assets

`public/assets/woman-blender.glb` `forest-blender.glb` and `roots-blender.glb` are created by local Blender scripts. `blender/inner-universe.blend` contains the editable original scene. The first prototype used an image-derived hull; the current revision uses the explicitly CC0 MakeHuman topology described below.

## Fonts

Cormorant Garamond and Manrope, downloaded from Google Fonts and hosted locally. Both are distributed under the SIL Open Font License. Their source projects are https://github.com/CatharsisFonts/Cormorant and https://github.com/sharanda/manrope .

## Revised live volume (supersedes the first image-derived hull)

The live glass body no longer uses a floral surface map or the old image-derived GLB. MakeHuman's official `base.obj` and adult-female morph targets were downloaded from https://github.com/makehumancommunity/makehuman and shaped/posed/subdivided in local Blender. Their headers explicitly release them under CC0; the complete text is `reference/makehuman/LICENSE.ASSETS.md`. The full-height views supplied on 2026-11-28 guide silhouette fitting. View 09 supplies a fixed facial UV patch on the actual head and a small rose-colour UV region on internal 3D petals. These textures are stationary relative to their geometry; the garden is never swapped with camera direction. This is not an identity scan.

`blender/botanical_volume.py` creates the actual curled rose geometry, rose-layer vertex shading, leaves, stems and optical hair/bun. The body is tested for boundary/nonmanifold edges and the retained botanical vertices are tested against the closed body. `public/assets/botanical-volume.json` records the result. One 3D garden is rendered through glass from every side. `public/assets/woman-blender.glb` is Draco-compressed; the matching official Three.js decoder is self-hosted.

The user's `butterflyBLEND.rar` plus `Texture/Alas mariposa.jpg` are the live butterfly source. `blender/export_user_butterfly.py` keeps the genuine rig/mesh/UV texture, removes modelling helpers, merges skinned pieces and authors a flight cycle on `wing.001` and `wing.003`. The original ZIP references a missing PNG, so the complete native BLEND/JPEG variant is used. No synthetic replacement butterfly is used. The resulting `butterfly-user.glb` and packed editable BLEND are included.
