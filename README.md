### Hi, I'm Parth 👋

CS undergrad at IIT Patna. I like training neural nets, but I like it more when I've written the thing underneath too — so a lot of what's here is me rebuilding stuff from scratch (a tensor library, an assembler, a NumPy-only MNIST net) just to see how it actually works.

Lately I've been splitting time between **CortexCPP** (my C++ deep learning library) and **truthvis** (poking at why vision-language models make things up).

[Resume](https://drive.google.com/file/d/1YVgRysO-1A9xkLi3WpDnNoOQrYjPOfuO/view?usp=sharing) · [LinkedIn](https://www.linkedin.com/in/parth-tomar-88b648298/) · [Codeforces](https://codeforces.com/profile/couder)

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="dark_mode.svg" />
  <source media="(prefers-color-scheme: light)" srcset="light_mode.svg" />
  <img alt="parth@couder-04" src="dark_mode.svg" width="100%" />
</picture>

### What I'm working on

- Getting CortexCPP's CNN training to be less slow (and adding more layers than just the basics)
- Building a proper eval set for truthvis so the hallucination numbers actually mean something
- Codeforces, on and off — mostly off during exams

### Recently pushed

<!-- recent:start -->
- [truthvis](https://github.com/couder-04/truthvis) <sub>Python · Dec 05, 2026</sub>
- [CortexCPP](https://github.com/couder-04/CortexCPP) — A modular deep learning framework in C++ featuring a custom tensor runtime, dynamic... <sub>C++ · Nov 29, 2026</sub>
- [CrossFlow](https://github.com/couder-04/CrossFlow) — City-scale traffic intelligence: ANPR sensing, flow analytics and fuel-aware adaptive... <sub>Python · Nov 27, 2026</sub>
- [AMU_EMU](https://github.com/couder-04/AMU_EMU) — Two-pass assembler and cycle-accurate emulator for the custom processor, written in... <sub>HTML · Nov 27, 2026</sub>
- [ai-ml-playground](https://github.com/couder-04/ai-ml-playground) — Interactive AI/ML learning playground (Streamlit) — classical ML → CV → GenAI → tooling <sub>Jupyter Notebook · Oct 19, 2026</sub>
<!-- recent:end -->

<sub>↑ updated daily by a small script in this repo</sub>

### A few things in motion

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/couder-04/XtraFlow"><img src="assets/demos/xtraflow.gif" alt="XtraFlow demo" /></a>
      <br /><sub><b>XtraFlow</b> — same traffic, fixed timer vs. fuel-weighted signals. Less idling on the right.</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/couder-04/mario-game"><img src="assets/demos/mario.gif" alt="mario-game neuroevolution" /></a>
      <br /><sub><b>mario-game</b> — 10 agents per generation, this is around gen 354. Most of them still die early.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/couder-04/CrossSight"><img src="assets/demos/crosssight.jpg" alt="CrossSight dashboard" /></a>
      <br /><sub><b>CrossSight</b> — live view of the control-room dashboard: camera health, plate reads, alerts.</sub>
    </td>
    <td width="50%" valign="top" align="center">
      <a href="https://github.com/couder-04/NeuroSketch"><img src="assets/demos/neurosketch.png" alt="NeuroSketch canvas" width="62%" /></a>
      <br /><sub><b>NeuroSketch</b> — draw a digit, a NumPy-only net guesses it (97.6% on MNIST test).</sub>
    </td>
  </tr>
</table>

### Projects

<a href="https://github.com/couder-04/CortexCPP"><img src="https://raw.githubusercontent.com/couder-04/CortexCPP/main/assets/logo/cortexcpp-social-preview.png" alt="CortexCPP" width="420" /></a>

**From scratch / systems**

- **[CortexCPP](https://github.com/couder-04/CortexCPP)** — deep learning library in C++17. Own tensor runtime, shape inference, model validation, and end-to-end CNN training. `C++`
- **[AMU_EMU](https://github.com/couder-04/AMU_EMU)** — two-pass assembler + cycle-accurate emulator for a custom ISA, no dependencies. `C++11`
- **[circuit-vault](https://github.com/couder-04/circuit-vault)** — CLI to version and lock Logisim `.circ` circuits, with Git sync and generate-from-prompt. Made it because I kept breaking my lab circuits. `Python`

**Vision & ML**

- **[CrossSight](https://github.com/couder-04/CrossSight)** — ANPR for Indian number plates: plate OCR, trajectory reconstruction across cameras, and a map dashboard. `YOLO` `PostGIS` `Next.js`
- **[CrossFlow](https://github.com/couder-04/CrossFlow)** & **[XtraFlow](https://github.com/couder-04/XtraFlow)** — traffic signals that weigh queues by idle fuel burn instead of just car count, tested in SUMO. `SUMO` `YOLO`
- **[truthvis](https://github.com/couder-04/truthvis)** — scene-graph harness to check what a VLM claims against what's actually in the image. `PyTorch`
- **[NeuralAuth](https://github.com/couder-04/NeuralAuth)** — multi-task model for transaction risk scoring and behavioral authentication. `PyTorch`
- **[nemo](https://github.com/couder-04/nemo)** — local memory engine that answers with sources, built on SQLite FTS5. `SQLite`

<details>
<summary>Smaller experiments & benchmarks</summary>

<br />

- **[VisionBench](https://github.com/couder-04/VisionBench)** — cat vs dog, six ways: Logistic Regression → SVM → CNN → ResNet-34 → EfficientNet → ViT.
- **[NeuroSketch](https://github.com/couder-04/NeuroSketch)** — MNIST with nothing but NumPy, plus a canvas to draw digits on.
- **[Next_token_predictor_RNN](https://github.com/couder-04/Next_token_predictor_RNN)** — a vanilla RNN, written by hand.
- **[mario-game](https://github.com/couder-04/mario-game)** — Mario played by networks that evolve, no backprop.
- **[Mono3DBench](https://github.com/couder-04/Mono3DBench)** — monocular 3D detection models vs. a plain geometric cuboid estimate.
- **[ModelShrinker](https://github.com/couder-04/Hello-FOSS-26_ModelShrinker)** — PyTorch pruning + quantization with latency/FLOPs targets.
- **[GeoVision](https://github.com/couder-04/GeoVision)** — satellite imagery land-use classification and change detection.
- **[TranscriptMind](https://github.com/couder-04/TranscriptMind)** — comparing TextRank, BART, PEGASUS and T5 on long transcripts.
- **[ai-ml-playground](https://github.com/couder-04/ai-ml-playground)** — Streamlit notes-to-self, from classical ML up to GenAI.
- **[UNIHELP](https://github.com/couder-04/UNIHELP)** — agent-based campus helpdesk, config-driven for multiple campuses.
- **[RepoRelic](https://github.com/couder-04/RepoRelic)** — analyzes a repo's architecture and dependencies.
- **[Drive_auth_edge](https://github.com/couder-04/Drive_auth_edge)** — offline transaction signing for in-car payments.

</details>

### Stack

<a href="https://skillicons.dev"><img src="https://skillicons.dev/icons?i=py,cpp,ts,postgres,pytorch,opencv,fastapi,nextjs,docker,linux,git&theme=dark" alt="stack icons" /></a>

- **Languages:** Python, C++, TypeScript, SQL
- **ML & Vision:** PyTorch, NumPy, OpenCV, YOLO, Hugging Face
- **Backend & Sim:** FastAPI, Next.js, ClickHouse, PostGIS, SUMO, Docker

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/couder-04/couder-04/output/snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/couder-04/couder-04/output/snake.svg" />
  <img alt="contribution snake" src="https://raw.githubusercontent.com/couder-04/couder-04/output/snake.svg" />
</picture>

If something here is broken or you want to talk about any of it, open an issue on the repo or reach me on LinkedIn.
