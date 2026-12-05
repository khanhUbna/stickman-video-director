# Final independent visual re-review

Reviewed 2026-12-05. **PASS for the previously visible torso/leg attachment defect in the corrected encoded samples. No newly introduced blocker found in the final samples reviewed.** This supersedes the visual rejection of the earlier candidate; retain `independent-visual-review-v1.md` as that candidate's record.

Target: `deliveries/hide-excitement-full-hd-v1/why-you-hide-things-1080p-en.mp4`.

SHA-256 at this review: `625cd8dc7e6d4776f677784acaeea96d9c7b853c77fd69166ec68d7f0b73cbc0`.

`ffprobe` confirms the corrected file remains H.264 **1920×1080, 30 fps, 241.000 seconds**, with an AAC audio stream. This review did not edit rendering or source files and made no paid calls.

## Native encoded samples

Viewed each supplied final 1920×1080 decoded JPEG separately. Also independently decoded 191.47s and 231.50s from the current MP4 to native PNGs and inspected them. The old 69-shot contact sheets belonged to the earlier candidate and are not substituted for a complete review of this revision.

| Sample | Verdict | Visible evidence |
|---|---|---|
| `reports/draw-fixed.jpg`, **191.47s**, plus independently decoded PNG | **PASS — old defect fixed** | Both upper legs now enter the tilted blue garment hem. The strips of background between torso and leg roots seen in v1 are gone. Sleeve-to-arm, hand-to-pencil and pencil-to-page relationships remain legible. The formerly comb-like limb edges are now continuous. The upper-face crop is the intended desk close-up; it does not expose a new attachment defect. |
| `reports/ending-fixed.jpg`, **228.17s** | **PASS — old ending seam fixed** | Upper legs meet the shirt hem without the earlier left-side gap. Head meets the collar area, shoulders meet arms, and the right hand reaches the blue-backed phone resting at the lower edge of the open blank sketchbook. |
| `reports/face-fixed.jpg`, **8.70s** | **PASS — new face/neck fit** | The larger worried face retains the recognizable gray hair, round face and shaded painted appearance. The head overlaps the collar area without a detached gap or stray neck strip. The drawing and both grips remain readable. No newly introduced face-fit blocker is visible. |
| `reports/send-confirmation.jpg`, **219.00s** | **PASS — send resolves** | The same tree/bird photo is visible and the phone plainly reads **“Invitation sent.”** |
| Independently decoded native PNG, **231.50s** | **PASS — pickup and hip coverage** | The phone remains down in the same location; the right hand holds the pencil above the blank page. Both legs remain visually connected to the shirt. The relieved expression meets the collar without a new visible gap. |
| `reports/final-pencil.jpg`, **240.30s** | **PASS — final image** | Pencil/arm is connected in the insert, and the first small mark appears on the otherwise blank page. No extra prop, text corruption or conspicuous encoding damage is visible. |

Bright blue wardrobe and the sunny cream/oak/blue studio remain consistent in these corrected samples. The final stills preserve the invitation → phone down → pencil/page payoff. The five supplied final JPEG files were checked to be **1920×1080**, rather than the earlier 480×270 preview size.

## Resolution audit recheck

Read `checks/source-resolution.json`, checked the current sprite-selection code and package transforms, and opened the actual source files to verify dimensions. The earlier enlarged-head limitation is resolved for the used views:

| Head | Source dimensions | Maximum used raster factor in audit | Assessment |
|---|---|---|---|
| Hero normal | 1339×1174 | 0.410284 | Reduced from source |
| Hero worried | 1254×1254 | 0.440000 | Reduced from source |
| Hero relieved | 369×323 | 0.992683 | At or below source size |
| Friend normal | 415×371 | 0.902265 | Reduced from source |

The factors agree with the package scales and cameras selected for these expressions. The source still contains a smaller relieved face, but it is used only within its source-size limit. No need to describe the final used head sprites as enlarged.

Background plates remain **1672×941**, placed at **1:1** within a **1920×1080** composition with newly drawn architectural side framing and lower floor. Therefore the accurate distinction remains: **Full HD output composition, with original-size 1672×941 painted room plates inside an output-size surround.** Do not describe every generated source painting as native 1920×1080. The master is not an enlargement of the 720p preview.

## Scope and remaining limitations

This is a final **sampled still re-review**, including targeted native decoding of the corrected master. It clears the specific defect that caused the v1 rejection and finds no new blocker in these inspected states. It does **not** certify all 7,230 frames by visual observation.

The producer's full-frame physical assertions and zero grip/stance drift reports are supporting automated checks. They do not prove natural movement, painted-sprite coverage at every time, convincing pickup/phone-turning motion, or smooth cuts. This reviewer did not perform full continuous playback or human listening; audio intelligibility, mix, timing and sync remain outside this review's findings. User audiovisual acceptance remains separate.

Independent native PNG evidence: `/tmp/hide-fullhd-final-independently-decoded.png` (191.47s) and `/tmp/hide-fullhd-final-pickup.png` (231.50s).
