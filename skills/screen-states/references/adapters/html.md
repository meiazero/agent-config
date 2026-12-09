# Adapter: HTML/CSS and app code (and the fallback for any tool without an adapter)

| Skill verb | In HTML |
|---|---|
| Read the design system | The project's CSS custom properties, component CSS and guide pages |
| Read exact values | From the CSS source, never from a screenshot |
| Create a board | One HTML file per board, named after the board: `3.1-orders-default.html`, `3.1-orders-offline.html` |
| Build a section | Semantic HTML; every color, size, and radius via `var(--token)` from a shared `tokens.css` |
| Reuse a piece | Shared CSS classes in one stylesheet; copy existing component markup |
| State sheet | One file showing only changed parts, each captioned |
| Look at it | Render with a headless browser at desktop and phone widths in **one plain command** (no `cd`, no `&&`), writing screenshots inside the working directory (e.g., `"<chrome>" --headless=new --screenshot=board-1280.png --window-size=1280,900 file://$PWD/board.html`, or Playwright). Headless Chrome enforces a 500px minimum width (cropping 390px captures), so check phone widths via Playwright/device emulation or note it went unchecked. If unable to render, list unchecked boards |
| Index of boards | `index.html` linking every board in canvas order (main, other states, sheets) |
| Running app | When the UI is a running app, render its route at the dev server's URL. Never start the server yourself: if none is running, print the command for the person |

For tools without their own adapter (other canvases, screenshot-only workflows), follow these verbs and tell the person which ones you mapped by hand.
