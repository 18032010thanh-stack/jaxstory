# Reused assets and rights

These entries apply to Slipper S01–03 only. Other than the specific terms below, this handoff does not make a new license grant for inputs.

| Input | Creator, license and exact public source | Changes in Slipper |
|---|---|---|
| Flip flops | Poly by Google, [Flip flops](https://poly.pizza/m/aIMn3mC1FJ-), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Donor: assets/special/flip-flops.glb (SHA-256 a2a7e6d59d6aba30ebff334d26b2a3628e05b3661f514af633f342b83d426e6f). | Kept a sole and strap, centered/rescaled, recolored blue/mint and attached to a persistent hand contact point. |
| Juice Carton / Tumbler | Grab3D, [model](https://grab3d.com/models/food/juice-carton/), [CC0 1.0 asset license](https://grab3d.com/dl/juice-carton/LICENSE.txt). Donor: assets/special/juice/juice-carton.glb (SHA-256 e2ad42568cb82693568c45eb34bcd8310e2f643a1038fa504c9403626503c715). | Used the glass portion only, changed scale and attachment, authored a tiny cyan garnish. |
| Low Poly Toothbrushes | Hoplite Game Dev, [OpenGameArt listing](https://opengameart.org/content/low-poly-toothbrushes), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Donor files 3toothbrushes.fbx and Gradient.png in assets/special/toothbrush/. | Used one red brush, changed its presentation scale/material, authored its display backing. |
| DejaVu Serif Book | DejaVu Fonts, [DejaVu license](https://dejavu-fonts.github.io/License.html). Unmodified font and copyright notice in assets/special/fonts/. | Used for authored spa typography. |

## Pinned source dependencies, not duplicated

The production actor identities and original donor rigs came from the [user-designated jaxstory actor source](https://github.com/18032010thanh-stack/jaxstory/tree/80a4d152e7f34c38513b5b0d8279552b41dc468f) (branch studio/jax-storytime). This handoff preserves the actor hierarchy and exact existing geometry; it does not relicense the original models or cosmetics. The original MISC image pixels, original hair source images and their embedded derivatives are **not** duplicated in these Blender files. Restore them locally from the existing canonical checkout, not from a new stock model or redrawn face. The [upstream exporter](https://github.com/mr-xen0/rbx-faceanim-exporter/tree/773bc81e50af6a38f2b73e044a0192e07b2cff16) license is GPL-3.0; **this does not establish a license for the MISC texture artwork**. See canonical handoff/face/README.md before reusing these materials outside the project.
