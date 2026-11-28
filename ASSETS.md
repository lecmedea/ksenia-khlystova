# Visual assets

Built-in image generation tool was used for both raster assets. No fal upload or generation succeeded. Both results are copied into this project; the site does not depend on private generated-image paths.

## Full-height sculpture

Saved as `public/assets/sculpture.png` and `public/assets/sculpture.webp`.

Prompt: “Create a website sculpture asset from the supplied reference: the same elegant adult woman sculpture made of clear optical glass filled with lush pink and crimson roses, tiny green leaves and botanical stems. Keep the same face, nose, lips, glass bun hairstyle, proportions, posture and 3/4 profile looking left. Extend the cropped figure into a complete full body, head to both feet and toes, standing upright gracefully with arms down, legs together, no pedestal. Botanical flowers densely cover torso and pelvis; nonsexual fine-art sculpture, no anatomical explicitness. Photorealistic optical glass with bright cyan edge reflections and realistic refraction. Entirely transparent background, isolated cutout, no forest, no text, no watermark. Tall portrait composition.”

The generated front image is the texture and silhouette source for the local Blender model. Depth and the reverse side are estimated. The original reference and PDF are not published in the repository.

## Forest

Saved as `public/assets/forest.webp`; a resized Open Graph image is `public/assets/og.jpg`.

Prompt: “Original enchanted ancient forest at blue hour, enormous twisting tree trunks framing a luminous turquoise clearing, bioluminescent ferns, tiny pink flowers, hanging roots and vines, glowing white butterflies and fireflies, atmospheric silver mist, soft god rays, a distant waterfall, dark emerald and teal with delicate rose and champagne glows. Photorealistic fantasy film environment, rich natural organic details, layered depth, no people, no sculpture, no writing, no watermark. Very wide landscape composition, calm spacious center, dark edges.”

## 3D assets

`public/assets/woman-blender.glb` `forest-blender.glb` and `roots-blender.glb` are created by local Blender scripts. `blender/inner-universe.blend` contains the editable original scene. No external third-party mesh was downloaded.

## Fonts

Cormorant Garamond and Manrope, downloaded from Google Fonts and hosted locally. Both are distributed under the SIL Open Font License. Their source projects are https://github.com/CatharsisFonts/Cormorant and https://github.com/sharanda/manrope .
