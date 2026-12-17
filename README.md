# 🎬 video-factory

الورك فلو ديالنا باش نصاوبو الفيديوهات: **فكرة → بحث فالويب → سكريبت → فويس أوفر بالعربية (Chatterbox فـ Google Colab) → render بـ HyperFrames → MP4**.

كلشي محطوط فهاد الريبو: إلا تمسح الفولدر من البيسي، كتعاود `git clone` و`setup` وكيرجع الورك فلو بحال ما كان.

## الأدوات (كاملين open source / فابور)

| المرحلة | الأداة | فين خدامة |
|---|---|---|
| الترندات | Google Trends ([trendspy](https://github.com/sdil87/trendspy))، Google News RSS، Reddit | البيسي |
| تحليل الفيديوهات الفيرال | [yt-dlp](https://github.com/yt-dlp/yt-dlp)، [PySceneDetect](https://github.com/Breakthrough/PySceneDetect)، faster-whisper، contact sheets | البيسي |
| البحث فالويب | [ddgs](https://github.com/deedy5/ddgs) (بلا API key) + [trafilatura](https://github.com/adbar/trafilatura) | البيسي |
| Screenshots و scroll ديال المواقع | [Playwright](https://github.com/microsoft/playwright-python) + Chromium | البيسي |
| الصور والفيديوهات (stock) | Pexels API (فابور) + Openverse | البيسي |
| صور بالذكاء الاصطناعي | [FLUX.1-schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell) (Apache-2.0)، ولا Pollinations | **Colab** / الويب |
| فيديو بالذكاء الاصطناعي | [Wan 2.1](https://github.com/Wan-Video/Wan2.1) T2V 1.3B (Apache-2.0) | **Colab** |
| تكبير الصور | [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) | **Colab** |
| حيدان الخلفية | [rembg](https://github.com/danielgatis/rembg) | البيسي |
| الأيقونات | [Iconify](https://iconify.design) (+200,000 أيقونة) | البيسي |
| الموسيقى و SFX | Openverse (CC) + [Freesound](https://freesound.org) | البيسي |
| السكريبت | Claude Code + skill `video-script` | البيسي |
| الفويس أوفر | [Chatterbox](https://github.com/resemble-ai/chatterbox) Multilingual (العربية + 22 لغة، voice cloning) | **Colab** |
| الكابشنز | من السكريبت، ولا faster-whisper | البيسي |
| المونتاج والـ render | [HyperFrames](https://github.com/heygen-com/hyperframes) (HTML/GSAP → MP4، Apache-2.0) + FFmpeg | البيسي |
| Thumbnails | HTML + Playwright بالفونتات العربية | البيسي |
| إحصائيات القناة | yt-dlp (بلا key) | البيسي |

## Setup (مرة وحدة)

**1. ثبت الأدوات:** Python 3.10+، Node.js 22.19+، FFmpeg، Git.

Windows:
```powershell
winget install Python.Python.3.12 OpenJS.NodeJS.LTS Gyan.FFmpeg Git.Git
```

**2. جيب الريبو وشغل setup:**
```bash
git clone https://github.com/ilyasselebrik90-afk/ilyas2007.git video-factory
```
```bash
cd video-factory
```
Windows:
```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```
Mac / Linux:
```bash
bash setup.sh
```

**3. Keys فابور (اختياري) فـ `.env`:**
- `PEXELS_API_KEY`: https://www.pexels.com/api/ (الـ B-roll، مهم)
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
| `voiceover` | الصوت فـ Colab + timeline + كابشنز |
| `visuals` | stock، صور وفيديو AI، تكبير، cutouts، أيقونات |
| `sound-design` | موسيقى و SFX مع الليسانس |
| `render-video` | HyperFrames: البناء، الستايل، check، render |
| `thumbnails` | Thumbnails و covers بالعربية |
| `new-video-type` | نوع جديد ديال الفيديو، ولا تحديث نوع بالدروس |

## الأنواع ديال الفيديوهات = Skills

كل نوع ديال الفيديو عندو skill فـ `.claude/skills/type-<name>/` فيها: الفورما، الطول، الستروكتور، إعدادات الصوت، الستايل، والدروس لي تعلمنا. هي المرجع ديالنا لكل فيديو جاي.

- كاين دابا: `type-short-explainer` (فيديو عمودي 30–60 ثانية للـ TikTok/Reels/Shorts)
- نوع جديد؟ قول لـ Claude *"زيد نوع جديد ديال الفيديو: …"* (skill `new-video-type`)، ولا كوبي `templates/video-type/SKILL.md`.
- من بعد كل فيديو، Claude كيزيد الدروس للـ skill وكيدير commit + push.

## الستروكتور

```
.claude/skills/   الورك فلو (make-video, web-research, video-script, voiceover, render-video, new-video-type, type-*) + skills ديال HyperFrames
tools/            السكريبتات (بحث، ترندات، تحليل، ميديا، صوت، render، thumbnails…)، كل وحدة عندها --help
colab/            Chatterbox_Server.ipynb (الصوت) + Visuals_Server.ipynb (صور/فيديو AI) + Chatterbox_Manual.ipynb
research/         ملاحظات النيش، الترندات، التحاليل (الفيديوهات المنزلة ما كتطلعش لـ GitHub)
projects/         فولدر لكل فيديو
voices/           الأصوات لي كنكلونيو (غير لي عندنا الحق فيهم)
templates/        الفونتات العربية (Cairo, Tajawal) + template ديال نوع جديد
```

## ملاحظات
- **الموديلات التقال ما كيتخدموش فالبيسي** (الصوت، صور وفيديو AI، التكبير): كيتخدمو فـ Colab. اللينك ديال `gradio.live` كيتبدل كل مرة كتعاود تشغل Colab.
- الفيديوهات ديال الناس غير للتحليل: كناخدو الأفكار والإيقاع، ماشي اللقطات ولا الصوت.
- Colab الفابور كيطفى إلا بقى مدة بلا خدمة: عاود شغل Step 2 وبدل اللينك فـ `.env`.
- Chatterbox كيزيد watermark ما كيتسمعش (Perth) فالصوت.
- استعمل غير الأصوات لي عندك الحق فيهم، وذكر مصدر الصور/الفيديوهات (`assets/credits.json`).
