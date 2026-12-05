# Independent visual review — encoded master samples

Reviewed 2026-12-05. Reviewer did not render this film. Target: `deliveries/hide-excitement-full-hd-v1/why-you-hide-things-1080p-en.mp4`. Read `timeline.json`, relevant drawing/ending/background sections of `film.py`, and actor attachment/sprite transforms in `rig.py`.

**Result: one visible attachment defect requires correction before claiming a polished visual pass.** There is a torso-to-upper-leg gap in the tilted drawing pose, most conspicuous in the desk close-up at **191.47s**. Resolution descriptions should also distinguish the output canvas, background plates and resampled raster head sprites.

## What was actually reviewed

- Viewed decoded sheets **1, 2, 3 one at a time**, covering all 69 shot midpoint samples. Their labels run 00–68. The individual `decoded-01.jpg` through `decoded-69.jpg` files are 480×270 previews, not native-size inspection evidence.
- Extracted fresh **1920×1080 decoded frames from the actual MP4**, without resizing, at 8.87, 191.47, 219.00, 228.17, 231.50 and 240.20 seconds. Inspected each enlarged output frame separately with `view_image`.
- `ffprobe` confirms H.264 **1920×1080**, **30 fps**, **241.000 seconds**; an AAC 48 kHz mono stream is present. Stream presence does not verify intelligibility, mix quality or synchronization.
- This is a **sampled still review**, not full continuous playback and not human listening. It cannot establish natural movement, absence of all between-sample artifacts, speech quality, or the comfort of the entire cut sequence. Bone/grip numeric checks do not settle sprite attachment or perceived motion quality.

## Findings

| Area | Visible evidence | Assessment / action |
|---|---|---|
| Blue wardrobe | All three sheets; native 8.87s, 191.47s, 228.17s, 231.50s | Protagonist consistently wears a bright blue short-sleeved collared shirt. No sampled return to the old outfit or sudden wardrobe change. Friend remains visually distinct in ochre. |
| New bright rooms | Studio and living-room shots across all sheets | Daylight, cream walls, large windows, plants, warm oak floors and blue architectural accents remain coherent. Both sets are visibly bright. No blank/missing plate or obvious corruption in the inspected samples. The architectural side surround and added lower floor are visible design components; they are not native 1920×1080 generated paintings. |
| Head / neck | Native 8.87s; drawing and ending native frames | Head meets the blue collar/neck area without a visible detached-head gap in these samples. Some enlarged desk views intentionally crop the upper head. Do not infer all head rotations are cleared from these stills. |
| Shoulder / elbow / hand / pencil | Native 191.47s and 231.50s | Stick arms leave the sleeves and reach their grips; the drawing pencil and pickup pencil meet the end of the right arm. No extra hand/arm or loose pencil is visible in these inspected frames. The angular black limbs are a stylized choice, not evidence of natural anatomical motion. |
| **Torso / hip attachment** | **Native 191.47s**, shot 56 `draw_free`, desk camera; smaller left-side seam also at native 228.17s and 231.50s | **Needs correction.** Both leg strokes begin visibly below the tilted shirt hem in the drawing close-up, with approximately 15–30 pixels of room background showing between the body and upper legs. Ending poses show a smaller gap on the left. This reads as detached legs. The geometric rig can have zero bone-length error while the painted body fails to cover the leg roots; sprite-coverage contact needs its own visual check. Fix the torso/leg-root overlap for leaning/crouching poses, then recheck the encoded affected shots and ending. |
| Sketchbook / artwork | Hold, drawing and phone samples on all sheets | Tree and potato-like bird remain recognizable across held artwork, open sketchbook and photo inserts. Open sketchbook is stylized as an upright drawing page with a lower leaf; the repeated teal border helps identify it. Still samples do not prove that every book-to-drawer contact or page transition is continuous. |
| Invitation / send | Sheet 3 shots 60/63; native **219.00s** | Invitation text is visible in the draft, and the late encoded frame clearly shows **“Invitation sent”** with the same drawing. This resolves the send action, which is not yet visible at the midpoint of shot 63. The simplified interface confirms sending with text; it does not depict a realistic send-button tap. |
| Phone down / pencil / ending | Native **228.17s**, **231.50s**, **240.20s** | At 228.17s the blue phone back lies at the lower edge of the open blank sketchbook, with the hand reaching it. At 231.50s the phone remains in the same place while the hand holds the pencil. At 240.20s the final blank page has a first small pencil mark. This makes the intended phone-to-pencil payoff legible in sampled states. No claim is made that the turning-over motion or pickup is natural throughout. |
| Text / subtitles | All sheets and six native frames | No burned-in narration subtitles are visible in the samples. Story text appears on props, including “IMAGINED,” shop labels, timer and invitation. No obvious garbled lettering in the native phone confirmation. Sampling cannot certify every displayed letter or an entire subtitle-free master. |

## Source-resolution honesty

Actual files `art/studio-day.png` and `art/living-day.png` are **1672×941**. `film.py:background()` places each plate at its original dimensions centered in a 1920×1080 composition, then draws architectural side framing and additional lower flooring. It does not upscale the complete 720p preview or stretch these background plates.

The foreground shapes/text/props are drawn at output coordinates, but raster character parts have their own source limits. The protagonist's normal head PNG is **369×323**. Its `image_to_local` scale is 0.487804878; multiplied by actor scale 1.1 and face-camera scale 2.65, the resulting sprite scale is approximately **1.422×**, or **525×459** before rotation. At the desk camera (2.7) it is approximately **1.449×**, or **535×469**. This does not mean the whole frame is enlarged, but it does mean “all artwork native 1080p” or “no enlargement anywhere” would be inaccurate. The 1254×1254 protagonist body sprite is reduced, not enlarged, at those views.

Suitable delivery description: **“1920×1080 master composed directly at output resolution; painted 1672×941 room plates retained at 1:1 within a new architectural surround, with some raster character head sprites resampled for close-ups.”** Full HD output dimensions are verified; native Full HD source artwork for every element is not claimed.

The current `render.json` note correctly identifies plate dimensions and no upscale of the 720p preview. Its phrase “native ... actor” should not be reused to imply every raster actor element has native output pixel detail. This is a disclosure correction, not a reason to replace the approved character or room art.

## Follow-up gate

1. Correct visible torso/leg-root coverage in tilted drawing and ending poses. Re-extract affected native encoded samples after rendering. This independent review does not authorize editing; no rendering or source files were changed by the reviewer.
2. Keep resolution disclosure precise as above.
3. A later continuous audiovisual review must separately assess movement, cut timing, contact through transitions, voice/mix quality and sync. This report is not a full playback approval or a claim of human listening.

Native decoded inspection files (temporary workspace evidence): `/tmp/hide-fullhd-review-neck.png`, `/tmp/hide-fullhd-review-draw.png`, `/tmp/hide-fullhd-review-invitation-sent.png`, `/tmp/hide-fullhd-review-phone-down.png`, `/tmp/hide-fullhd-review-pencil-pickup.png`, `/tmp/hide-fullhd-review-last-page.png`.
