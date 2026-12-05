# 🌸 Lilies — 3D Botanical Animation & Python Tutorial

A procedural 3D botanical animation of a bouquet of Oriental lilies, created purely with Python — plus a step-by-step guide that teaches Python using this very project.

## ✨ The Animation

- 🌸 Procedurally constructed 3D lily flowers
- 🌿 Detailed petals, stems, leaves, stamens, and pistils
- 🎬 Animated flower construction and reveal
- 📱 Vertical 1080 × 1920 video format
- 🐍 Python-based animation generation

### 🛠️ Technologies

- Python 3
- NumPy
- OpenCV

### 🚀 Running the Animation

```bash
pip install numpy opencv-python
python3 generate_lily_animation.py
```

The script renders a 13-second vertical lily animation to video.

## 📚 The Python Tutorial

**Learn Python by reading the code that draws a lily** — an eight-page interactive guide, each page teaching one concept with its own hands-on piece:

| Page | Concept | Interactive piece |
|------|---------|-------------------|
| i | Constants | Live frame resizer — set `WIDTH`/`HEIGHT`, watch the canvas reframe |
| ii | Variables | FPS/DURATION simulator — walk the track at the speed you set |
| iii | Strings | Specimen-label builder — compose a museum label word by word |
| iv | Lists | Press-a-specimen row with live indices + RGB list colour mixing |
| v | Functions | Pegboard — call `draw_petal(k)`, `grow_stem()`, `add_light()`, watch the lily answer |
| vi | Classes | One blueprint, many objects — each spawning with its own data |
| vii | Run it | Field notes glossary + the command that makes it all move |
| viii | Finish | Pressed-specimen certificate |

**→ [Read the guide](https://coldwistler.github.io/Lilies-python-tut/)** (GitHub Pages)

Or open `docs/index.html` locally in any browser.

### Practice Files

The tutorial works alongside seven companion Python files, each isolating one stage of the project:

- `Part_1_Python_Fundamentals.py` — imports, constants, data types
- `Part_2_Mathematical_Foundations.py` — NumPy, trigonometry, easing functions
- `Part_3_Functions_Structures.py` — functions, dictionaries, composition
- `Part_4_OOP.py` — the `BotanicalElement` class
- `Part_5_3D_Geometry.py` — Bezier curves, Bishop frames, parametric surfaces
- `Part_6_Scene_Assembly.py` — building the bouquet from modular parts
- `Part_7_Rendering.py` — camera projection, lighting, frame rendering

## 📁 Project Structure

```text
Lilies/
├── generate_lily_animation.py   # the full animation
├── Part_1..7_*.py               # tutorial practice files
├── docs/                        # the interactive guide (GitHub Pages source)
│   ├── index.html               # start here
│   ├── constants.html … classes.html
│   ├── practice.html, complete.html
│   └── shared.css, shared.js
├── preview_*.png                # frames from the animation
└── lily_3d_botanical_animation.mp4
```

## 📄 License

[MIT](LICENSE) © Soggy Genus