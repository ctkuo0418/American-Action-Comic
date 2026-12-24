# Website design and reusable components
Start with site goal, real content, routes and user actions before style. Use content-led structure: editorial narrative, immersive art hero, or functional product layout. Arena-noir uses split composition and strong perspective, pulp-kinetic favors stacked panels and high energy, grounded-daylight favors quiet editorial whitespace. Avoid making every interface a comic strip. Use the image as illustration, never rasterize navigation, text, buttons or forms.

## Build
Create spec based on assets/examples/web.json. Use a real user-owned or newly generated hero image with meaningful alt text; absent imagery is acceptable for intentionally typographic sites, never pretend a placeholder is finished. Run:
```
python scripts/build_layout.py assets/examples/web.json --out project/index.html
python scripts/lint_static.py project/index.html --out project/static.json
python scripts/audit_layout.py project/index.html --out project/qa
```
The HTML embeds local PNG/JPEG/WebP etc and CSS, no CDN. Route/site starter is static; add real backend, authentication and functional forms separately when required by the user. Never invent endpoints, collections, reviews or metrics. For multi-page apps keep native framework structure and import design tokens/CSS, adapt navigation and test actual routes, loading/error/empty states.
- Type: bold condensed headlines are reserved for display, body >=16px default, use CJK fallback where necessary, avoid illegible fonts and uncontrolled uppercase.
- Use 8px spacing rhythm, thin ink rules for information division, hard offset shadow selectively on interactive elements, differentiated section layouts. Avoid decorative badge spam, fake dashboard numbers and constant diagonal effects.
- Hero image crop keeps subject and action visible at 1280, 768 and 390px; mobile stacks text plus art; no horizontal overflow. Use a skip link in longer sites; maintain logical heading levels, keyboard focus and contrast. Links must lead somewhere real.
- Read assets/design-tokens.json and assets/templates/comic-theme.css. For bespoke pages change choreography, structure and hierarchy rather than applying a color swap. Inspect all browser screenshots, correct three largest issues and rerender.
