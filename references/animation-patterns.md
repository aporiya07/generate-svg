# SVG animation patterns

## Standalone images

An SVG loaded through Markdown or an HTML `<img>` is in image mode. Keep styles inside the SVG and use local fragment references, embedded data, or system font fallbacks. JavaScript and loading external resources can be restricted in this mode. Always test the actual embed rather than relying on an inline SVG preview alone. [SVG as an image](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_as_an_image)

For SVG used inline in a page, namespace IDs and keyframe names when the same asset might appear beside other SVGs. Use outer groups for layout and inner groups for animated transforms so a CSS transform does not replace the SVG transform that places the object. Use `transform-box: fill-box` with an explicit `transform-origin` when rotating or scaling around an object's own bounds.

## A long loop

Start with a storyboard and use CSS percentages to schedule each track. For example, a 24-second animation could use these beats.

| Time | Position on timeline | Action |
| --- | --- | --- |
| 0–6 s | 0–25% | Read the introductory state |
| 6–8 s | 25–33.333% | Move toward the second state |
| 8–16 s | 33.333–66.667% | Hold the second state |
| 16–18 s | 66.667–75% | Return to the opening state |
| 18–24 s | 75–100% | Hold before repeating |

Duplicate property values at both ends of a hold. Use `linear` or per-segment easing for smooth travel. Use `step-end` or `steps()` for timed visibility changes and sprite-like updates. Give new text and its background the same visibility track so they switch together. Check that text still reads when the animation is off. [CSS keyframes](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@keyframes)

For an authored motion path, use SVG `<animateMotion>` with a local `<mpath>` or a `path` attribute. Use `<animate>` for attribute changes or `<animateTransform>` for transforms when they simplify the file. Keep compatible commands when morphing paths and test the intended viewers. A CSS `animation: none` rule stops CSS animations only. [SVG animateMotion](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/animateMotion)

## Stroke draw-on

Set `pathLength="1"` on the stroked path so its length is normalized, then animate `stroke-dashoffset` from `1` to `0` with `stroke-dasharray: 1`. This needs no measured length or JavaScript, so it works in image mode. Draw-on affects strokes only: use `fill="none"` paths, not filled outlines. The stroke draws in the path's point order; reverse the path data if it runs backwards. In the reduced-motion rule, set `stroke-dashoffset: 0` so the finished line shows.

```css
.sig { stroke-dasharray: 1; stroke-dashoffset: 1; animation: sig-draw 4s ease-in-out infinite; }
@keyframes sig-draw { 0% { stroke-dashoffset: 1; } 50%, 100% { stroke-dashoffset: 0; } }
@media (prefers-reduced-motion: reduce) { .sig { animation: none; stroke-dashoffset: 0; } }
```

## Checking exact frames

Run `python3 scripts/make_preview.py path/to/art.svg --width 640px`. It writes `art.preview.html` showing the SVG as an `<img>` (the real embed, playing) and as an inline copy. Open it with `?t=SECONDS` to freeze the inline copy at that time. Seeking covers CSS animations through `document.getAnimations()` and native SVG animation through `pauseAnimations()` and `setCurrentTime()`. Capture the opening, each beat, and a moment just before the loop wraps, for example `?t=0`, `?t=7`, `?t=23.9`. With a headless browser, `npx playwright screenshot "http://localhost:8000/art.preview.html?t=7" frame-7.png` works; serve the folder over HTTP when a browser blocks `file://` pages. Use the browser's reduced-motion emulation to check the static state.

## Optimizing without breaking animation

When running SVGO, keep the `viewBox` and IDs that CSS, `href`, or `aria-labelledby` reference. Disable `removeViewBox`, `cleanupIds`, and `removeTitle`/`removeDesc`, and disable `mergePaths`, `convertShapeToPath`, and `collapseGroups` when individual shapes or groups are animated. Run `scripts/check_svg.py` again after optimizing.

## GitHub light and dark themes

An SVG in an `<img>` can respond to `@media (prefers-color-scheme: dark)` in its own `<style>`, which follows the viewer's system setting. To follow GitHub's theme selection, ship two files and use a `<picture>` element in the README:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" alt="Descriptive text">
</picture>
```

README images can be cached, so an updated SVG may take a while to appear; a hard refresh or a new filename shows the change. Keep the file small and avoid embedded raster data when vector shapes will do.

## Preview and delivery

Open the file directly and embed it with `![Descriptive text](assets/diagram.svg)` in a README or `<img src="assets/diagram.svg" alt="Descriptive text">` on a page. Use the asset at its real display width, switch on reduced motion, and watch at least one loop boundary. For long autoplaying loops on a website, use a pause control when the page requires it, or offer a static graphic with an opt-in motion preview. Preserve CSS, IDs, animation elements, and accessible text when optimizing the asset. The bundled checker validates common structure and embed issues, and warns about missing accessible names and reduced-motion handling. It does not render the graphic or parse the entire CSS grammar.
