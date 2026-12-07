# README visuals

The demo and the two illustrations in the repository README are rendered from source files
in this folder, in one theme: `studio`, the built-in look of
[diagram-skills](https://github.com/Paldom/diagram-skills). Edit the source, render again,
and commit both. The icon is its own source and keeps its own palette.

| Image | Source | Made with |
| --- | --- | --- |
| `demo/demo.gif` | `demo/demo.json` (storyboard) | `cast-storyboard`, then `cast-render` ([terminaltor](https://github.com/Paldom/terminaltor)) |
| `overview.png` | `overview.spec.json` | `illustration-draw` (diagram-skills) |
| `page-anatomy.png` | `page-anatomy.spec.json` | `illustration-draw` (diagram-skills) |
| `social-preview.png` | `social-preview.spec.json` | `illustration-draw` (diagram-skills) |
| `icon.svg` | the file is its own source | `icon-draw` ([icon-designer-skills](https://github.com/Paldom/icon-designer-skills)) |

## The demo is mocked

`demo/demo.json` is a storyboard, and compiling it executes nothing. It condenses the real
run that wrote `demo/EXPLAIN.md` from `demo/cutover-notes.md` (fictional notes): the
request, the file it wrote, the check's two output lines, and the reply in `demo/reply.md`
cut down to three sentences. `demo/EXPLAIN.md` is that run's page byte for byte, and
`demo/reply.md` its reply with a final newline added. When the skill's output changes, run `/explain` on the notes
again, replace `demo/EXPLAIN.md` and `demo/reply.md` with what it wrote, and bring the
storyboard's lines back in step.

To render it, ask your agent to compile `demo/demo.json` to `demo.cast` with
`cast-storyboard`, then render the GIF with `cast-render`. The GIF uses the illustrations'
palette. These two commands reproduce the committed file byte for byte (agg 1.9.0):

```bash
agg --theme EEEFF4,232F3E,232F3E,E8563F,2E7A3F,B7791F,2F5FA8,5B4AAE,2F5FA8,5B6472,5B6472,E8563F,2E7A3F,B7791F,2F5FA8,5B4AAE,2F5FA8,232F3E --font-size 20 --fps-cap 24 --idle-time-limit 2 --last-frame-duration 3 demo.cast demo.raw.gif
gifsicle -O3 --lossy=80 --colors 128 demo.raw.gif -o demo/demo.gif
```

## The illustrations

Ask your agent to compile each `.spec.json` with `illustration-draw` and no design-system
flag, then save the render under the same name: 1200 pixels wide for `page-anatomy` (a
`pyramid`), 1608 for `overview` (an architecture diagram, drawn at twice its natural
width). Their text and numbers come from `skills/explain/SKILL.md`: the material and the
shapes, the check, and the frame's layers and limits. Change them there first.

`overview.png` is the picture at the top of the README and `page-anatomy.png` sits under
"Features". The demo comes after the first command, as its proof. Everything else on the
page is text: tables, lists and the workflow steps.

Only the demo moves. Keep the illustrations static.

## The social card

`social-preview.png` is the repository's link preview: a three-card `flow` at 1280 by 640
pixels, the size GitHub asks for, in the same theme. GitHub has no API for it. After
rendering, upload the file by hand under Settings, General, Social preview.
