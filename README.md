# 🎬 video-factory

الورك فلو ديالنا باش نصاوبو فيديوهات **موشن جرافيك**: **فكرة → بحث → سكريبت → فويس أوفر بالعربية (صوت Microsoft «Hamed» افتراضياً، ولا Chatterbox فـ Colab للصوت المكلوني) → storyboard → HyperFrames (+ Blender للـ 3D) → MP4**.

ما كنستعملوش صور ولا فيديو بالذكاء الاصطناعي إلا إلا طلبناهم: الفيديوهات كتتبنى بالموشن جرافيك، والصور والفيديوهات الحقيقية من Pexels و Pixabay.

كلشي محطوط فهاد الريبو: إلا تمسح الفولدر من البيسي، كتعاود `git clone` و`setup` وكيرجع الورك فلو بحال ما كان.

## الأدوات (كاملين open source / فابور)

| المرحلة | الأداة | فين خدامة |
|---|---|---|
| الترندات | Google Trends ([trendspy](https://github.com/sdil87/trendspy))، Google News RSS، Reddit | البيسي |
| تحليل الفيديوهات الفيرال | [yt-dlp](https://github.com/yt-dlp/yt-dlp)، [PySceneDetect](https://github.com/Breakthrough/PySceneDetect)، faster-whisper، contact sheets | البيسي |
| البحث فالويب | [ddgs](https://github.com/deedy5/ddgs) (بلا API key) + [trafilatura](https://github.com/adbar/trafilatura) | البيسي |
| Screenshots و scroll ديال المواقع | [Playwright](https://github.com/microsoft/playwright-python) + Chromium | البيسي |
| الصور والفيديوهات (stock) | Pexels + **Pixabay** (صور، رسومات، vectors، فيديو) + Openverse | البيسي |
| 3D و kinetic typography | **[Blender](https://www.blender.org)** + HarfBuzz (الحروف العربية مجموعين مزيان) → فيديو شفاف | البيسي |
| مراجع الموشن | [Motion Prompt](https://showheyohtaki.github.io/motion-prompt/)، HyperFrames catalog، GSAP، Codrops، Behance، Dribbble + المكتبة ديالنا `references/` | البيسي |
| Storyboard | لقطة من كل مشهد مع النص والتوقيت فصورة وحدة، قبل الـ render | البيسي |
| مكتبة SFX ديالنا | المؤثرات من Pixabay، مصنفين ومفهرسين (`library/sfx/`) | البيسي |
| (اختياري) صور بالذكاء الاصطناعي | [FLUX.1-schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell) (Apache-2.0)، ولا Pollinations | **Colab** / الويب |
| (اختياري) فيديو بالذكاء الاصطناعي | [Wan 2.1](https://github.com/Wan-Video/Wan2.1) T2V 1.3B (Apache-2.0) | **Colab** |
| تكبير الصور | [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) | **Colab** |
| حيدان الخلفية | [rembg](https://github.com/danielgatis/rembg) | البيسي |
| الأيقونات | [Iconify](https://iconify.design) (+200,000 أيقونة) | البيسي |
| الموسيقى و SFX | Openverse (CC) + [Freesound](https://freesound.org) | البيسي |
| السكريبت | Claude Code + skill `video-script` | البيسي |
| الفويس أوفر (افتراضي) | صوت Microsoft `ar-SA-HamedNeural` عبر [edge-tts](https://github.com/rany2/edge-tts) | **البيسي** (internet) |
| الفويس أوفر (صوت مكلوني) | [Chatterbox](https://github.com/resemble-ai/chatterbox) Multilingual (العربية + 22 لغة، voice cloning) | **Colab** |
| الكابشنز | من السكريبت، ولا faster-whisper | البيسي |
| المونتاج والـ render | [HyperFrames](https://github.com/heygen-com/hyperframes) (HTML/GSAP → MP4، Apache-2.0) + FFmpeg | البيسي |
| Thumbnails | HTML + Playwright بالفونتات العربية | البيسي |
| إحصائيات القناة | yt-dlp (بلا key) | البيسي |

## Setup (مرة وحدة)

**Windows، بكوموند وحدة:** حل PowerShell ولصق هادي. كتثبت Git، Python، Node، FFmpeg و Blender، كتجيب الريبو لـ `video-factory` فالـ home ديالك، وكتشغل `setup.ps1`. عاود شغلها فأي وقت باش تدير update.
```powershell
irm https://raw.githubusercontent.com/ilyasselebrik90-afk/ilyas2007/main/install.ps1 | iex
```

**Mac / Linux:**
```bash
curl -fsSL https://raw.githubusercontent.com/ilyasselebrik90-afk/ilyas2007/main/install.sh | bash
```

<details><summary>بيدك، خطوة بخطوة</summary>

1. ثبت Python 3.10+، Node.js 22.19+، FFmpeg، Git، و Blender 4.2+:
   `winget install Python.Python.3.12 OpenJS.NodeJS.LTS Gyan.FFmpeg Git.Git BlenderFoundation.Blender`
2. `git clone https://github.com/ilyasselebrik90-afk/ilyas2007.git video-factory` ومن بعد `cd video-factory`
3. Windows: `powershell -ExecutionPolicy Bypass -File setup.ps1` / Mac-Linux: `bash setup.sh`

</details>

**3. Keys فابور (اختياري) فـ `.env`:**
- `PEXELS_API_KEY`: https://www.pexels.com/api/ (الـ B-roll، مهم)
- `PIXABAY_API_KEY`: https://pixabay.com/api/docs/ (صور، رسومات وفيديوهات)
- `FREESOUND_API_KEY`: https://freesound.org/apiv2/apply (المؤثرات الصوتية)
- `POLLINATIONS_TOKEN`: https://pollinations.ai (صور AI بلا تسناية)

## كيفاش نصاوبو فيديو

**1. شغل الـ server ديال الصوت فـ Colab:**
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ilyasselebrik90-afk/ilyas2007/blob/main/colab/Chatterbox_Server.ipynb)
- Runtime → Change runtime type → **T4 GPU**
- شغل Step 1 (كيعاود يبدا بوحدو)، من بعد Step 2
- كوبي السطر `CHATTERBOX_URL=https://….gradio.live` وحطو فـ `.env`

**(اختياري) الصور والفيديو بالذكاء الاصطناعي فـ Colab:**
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ilyasselebrik90-afk/ilyas2007/blob/main/colab/Visuals_Server.ipynb)
- MODE = **Images** (FLUX + تكبير) ولا **Video** (Wan)، وحدة فوحدة
- كوبي `VISUALS_URL=…` لـ `.env`. بلا بيه، الصور كتجي من Pollinations

**2. حل Claude Code فالفولدر وطلب الفيديو:**
```bash
claude
```
مثلا: *"دير ليا short explainer على 3 طرق باش توفر الفلوس"*. Claude كيتبع الـ skill `make-video`: كيبحث، كيكتب السكريبت ويوريه ليك، كيصاوب الصوت فـ Colab، كيبني الفيديو ويديرلو render.

**ولا خطوة بخطوة بيديك:**
```bash
python tools/new_project.py "saving-tips" --type short-explainer
python tools/search.py "طرق الادخار" --region xa-ar
python tools/tts.py saving-tips
python tools/captions.py saving-tips
python tools/build_video.py saving-tips
cd projects/*saving-tips/video && npx hyperframes check && npx hyperframes render
```

## الـ Skills

| Skill | آش كتدير |
|---|---|
| `make-video` | الورك فلو كامل من الفكرة حتى الـ MP4 |
| `find-trends` | المواضيع لي طالعة دابا فالنيش ديالك، مرتبة بالأدلة |
| `analyze-viral` | كتنزل الفيديوهات الفيرال وكتحللهم (hook، إيقاع، ستروكتور، ستايل) وكتحول الدروس لـ skill |
| `channel-analytics` | شنو نجح وشنو لا فالقناة ديالك ولا ديال المنافسين |
| `web-research` | البحث والمصادر |
| `screen-capture` | screenshots و scroll ديال المواقع والأخبار الحقيقية |
| `video-script` | السكريبت مشهد بمشهد (قواعد العربية لـ Chatterbox) |
| `voiceover` | الصوت (Hamed ولا Chatterbox) + timeline + كابشنز |
| `motion-references` | المراجع: كنجمعو، كنحللو، وكنحولو المرجع لوصفة HyperFrames/Blender |
| `storyboard` | من مرجع ولا فكرة → storyboard مشهد بمشهد → صورة للموافقة قبل الـ render |
| `blender-3d` | نصوص 3D (pop، flip، slam، rise، orbit) بالعربية، شفافين |
| `visuals` | موشن جرافيك، Pexels/Pixabay، cutouts، أيقونات (AI غير إلا طلبتيه) |
| `sound-design` | موسيقى و SFX مع الليسانس |
| `render-video` | HyperFrames: البناء، الستايل، check، render |
| `thumbnails` | Thumbnails و covers بالعربية |
| `new-video-type` | نوع جديد ديال الفيديو، ولا تحديث نوع بالدروس |

## الأنواع ديال الفيديوهات = Skills

كل نوع ديال الفيديو عندو skill فـ `.claude/skills/type-<name>/` فيها: الفورما، الطول، الستروكتور، إعدادات الصوت، الستايل، والدروس لي تعلمنا. هي المرجع ديالنا لكل فيديو جاي.

- كاين دابا:
  - `type-short-explainer`: فيديو عمودي 30–60 ثانية للـ TikTok/Reels/Shorts
  - `type-kinetic-typography`: الكلمات هوما الفيديو، متزامنين مع الصوت، مع كلمات 3D من Blender
  - `type-documentary`: وثائقي بصور وفيديوهات حقيقية، خرائط، تواريخ، Ken Burns
- كل نوع كيخدم عمودي ولا أفقي: `--format portrait` ولا `--format landscape`.
- نوع جديد؟ قول لـ Claude *"زيد نوع جديد ديال الفيديو: …"* (skill `new-video-type`)، ولا كوبي `templates/video-type/SKILL.md`.
- من بعد كل فيديو، Claude كيزيد الدروس للـ skill وكيدير commit + push.

## الستروكتور

```
.claude/skills/   الورك فلو (make-video, web-research, video-script, voiceover, render-video, new-video-type, type-*) + skills ديال HyperFrames
tools/            السكريبتات (بحث، ترندات، تحليل، ميديا، صوت، render، thumbnails…)، كل وحدة عندها --help
colab/            Chatterbox_Server.ipynb (الصوت) + Visuals_Server.ipynb (صور/فيديو AI) + Chatterbox_Manual.ipynb
research/         ملاحظات النيش، الترندات، التحاليل (الفيديوهات المنزلة ما كتطلعش لـ GitHub)
references/       مصادر الإلهام + المراجع لي حللنا (notes، contact sheets)
library/sfx/      مكتبة المؤثرات الصوتية ديالنا (الفهرس فـ GitHub، الملفات فالبيسي)
projects/         فولدر لكل فيديو
voices/           الأصوات لي كنكلونيو (غير لي عندنا الحق فيهم)
templates/        الفونتات العربية (Cairo, Tajawal) + template ديال نوع جديد
```

## ملاحظات
- **الموديلات التقال ما كيتخدموش فالبيسي** (الصوت، صور وفيديو AI، التكبير): كيتخدمو فـ Colab. اللينك ديال `gradio.live` كيتبدل كل مرة كتعاود تشغل Colab.
- الفيديوهات ديال الناس غير للتحليل: كناخدو الأفكار والإيقاع، ماشي اللقطات ولا الصوت.
- Pixabay ما عندوش API للأصوات: كتنزل الـ SFX من pixabay.com/sound-effects وكتزيدهم بـ `python tools/sfx_library.py add …`. الملفات كيبقاو فالبيسي (الليسانس ما كيسمحش نشاركوهم فريبو public)، والفهرس كيطلع لـ GitHub.
- Colab الفابور كيطفى إلا بقى مدة بلا خدمة: عاود شغل Step 2 وبدل اللينك فـ `.env`.
- Chatterbox كيزيد watermark ما كيتسمعش (Perth) فالصوت.
- استعمل غير الأصوات لي عندك الحق فيهم، وذكر مصدر الصور/الفيديوهات (`assets/credits.json`).
