# Motion references

Where we look for motion-graphics ideas, and our own library of references we've studied.

## Our library (`references/library/`, index in `index.json`)
```bash
python tools/references.py add <url | video | images…> --name <slug> --tags "kinetic,3d,arabic"
python tools/references.py list --tag kinetic
```
Each entry: notes.md (what to copy + the recipe), contact.jpg, hook.jpg, analysis.json.
Downloaded videos stay on the PC (git-ignored).

## Inspiration sources (browse, pick, add the best to the library)

| Source | What it's good for |
|---|---|
| [Motion Prompt gallery](https://showheyohtaki.github.io/motion-prompt/) | 264 named moves (motion graphics, camera moves, transitions, diagrams), each with a moving sample, exact timings/easing and code (MIT). Our shared vocabulary: refer to moves by number, e.g. "#012". Optional skill: `npx skills add showheyohtaki/motion-prompt` |
| [HyperFrames catalog](https://hyperframes.heygen.com/catalog/blocks/data-chart) · `npx hyperframes catalog` | ~450 ready blocks we can install directly: kinetic type, transitions, captions, charts, maps, 3D, overlays |
| [HyperFrames examples](https://hyperframes.heygen.com/examples) | full films made with our renderer |
| [GSAP showcase](https://gsap.com/showcase/) | web animation craft (same engine as HyperFrames) |
| [Codrops](https://tympanus.net/codrops/) | text effects, transitions, WebGL ideas with code |
| [LottieFiles](https://lottiefiles.com/) | icon/illustration animations (HyperFrames plays Lottie) |
| [Behance – Motion](https://www.behance.net/galleries/motion) | full motion-design case studies, style frames |
| [Dribbble – motion graphics](https://dribbble.com/tags/motion-graphics) | short loops, UI motion, kinetic type |
| [Motionographer](https://motionographer.com/) | top-tier motion design studios and films |
| YouTube styles | documentary/explainer looks (map animations, archival photo parallax, newspaper "real UI", data races): analyze examples with `tools/analyze_video.py` |

Only *study* other people's work: we copy timings, structure and techniques, never their
footage, illustrations, music or exact designs.
