---
name: american-action-comic
description: Build original cinematic American action-comic visual designs across websites, mobile App UI, game art, character sprites, illustrations, poster campaigns, slide decks, infographics, video and motion storyboards. Use for 美式漫畫畫風、美式運動漫畫、電影化動態漫畫、網站風格、App 原型、UI/UX、海報、圖片、角色與遊戲美術、PPT、資訊圖表、動態分鏡、風格蒸餾、設計檢查. Transfer inked contours, dimensional cel shadows, perspective, material and graphic action effects without copying characters, branding, exact compositions or source footage.
---

# American Action Comic v2.0

Use as a cross-media design harness. Read [visual-dna.md](references/visual-dna.md), [production-workflow.md](references/production-workflow.md), [style-profile.json](assets/style-profile.json) and, when useful, inspect assets/reference-board.jpg privately. The reference's original production technique is unknown. Transfer visual principles rather than reproducing its exact contents or watermark.

## Route and run
1. State the brief: subject, goal, audience, medium, original assets, device/format, expected output, and missing details. Reply in the user's language. Consult user/brand assets with permission. Use a concrete real or generated illustration when artwork is central.
2. Explore six directions, select three distinct designs, use [assets/examples/directions.json](assets/examples/directions.json) and `python scripts/check_directions.py cards.json --out check.json`. Show actual thumbnails when capable. Pause for selection except when the user asks for immediate execution or approved direction already exists. Avoid six recolors; vary structure, typography, light, subject staging and asset strategy. Respect brand and factual content.
3. Load only the relevant medium guide:

| Medium | Guide | Production and testing |
|---|---|---|
| Websites | [web-design.md](references/web-design.md) | build_layout.py web spec; lint_static.py; audit_layout.py |
| App UI / prototypes | [app-design.md](references/app-design.md) | build_layout.py app; keyboard/click and viewport checks |
| Illustration / campaign / poster | [prompt-playbook.md](references/prompt-playbook.md) | build_image.py, image generation tool, optional build_layout.py poster |
| Motion / video | [motion-grammar.md](references/motion-grammar.md) | build_shots.py, actual available video provider or render_animatic.py for silent still animatic |
| Game and character assets | [game-art.md](references/game-art.md) | build_game_pack.py, actual original art, check_assets.py, pack_atlas.py |
| PPTX and HTML deck | [presentation-design.md](references/presentation-design.md) | build_layout.py deck; build_pptx.mjs editable draft + preview; use platform Presentations workflow for final |
| Infographic | [infographic-design.md](references/infographic-design.md) | build_layout.py infographic; literal data, source line, table |

4. Use assets/design-tokens.json and assets/templates/comic-theme.css for HTML primitives. Keep real labels, buttons, responsive layout and user actions; no image containing the entire interface. See assets/examples/*.json for valid inputs. All scripts print or save concrete outputs; image/video prompt compilers do not generate artwork themselves. Tool capability check first.
5. Generate actual original images with the available image tool. Do not draw an illustration via code or reuse the private reference board in deliverables. Use authorized original materials. If no video generator exists return prompts or a clearly labelled still animatic, never claim full animation. Do not add unrequested audio; use authorized Sound generation if requested.

## Verification gate
- Use [review-rubric.md](references/review-rubric.md); compare to style and project aim; separate visual critique from automated measurable checks. Fix the top three defects and rerender; inspect all screens/frames/slides, not only the best.
- For raster/video: `python scripts/style_metrics.py INPUT --out metrics.json` with optional normalized crop and --baseline assets/reference-metrics.json for source-like scenes only. Metrics are diagnostic, not style similarity or beauty.
- For HTML: `python scripts/lint_static.py output.html --out static.json`, then `python scripts/audit_layout.py output.html --out qa`; --pdf for deck; browser runtime required. Static tests cannot prove actual visual rendering. Check console, interactions, contrast and overflow, then visually inspect.
- For generated game assets, check per-output manifest and actual art; verify alignment and source attribution. For native slides inspect each rendered preview and verify the saved file, chart values and slide count. For video verify durations/resolution/audio and temporal continuity. Record actual passed tests and skipped tests explicitly.
- Run regression suite `python -m unittest discover -s tests -v` before changing workflow. Use `python scripts/taste_memory.py list --scope PROJECT` optionally; add explicit scoped preferences with consent only. No telemetry.
