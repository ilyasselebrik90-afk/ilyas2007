# 🎬 video-factory

الورك فلو ديالنا باش نصاوبو الفيديوهات: **فكرة → بحث فالويب → سكريبت → فويس أوفر بالعربية (Chatterbox فـ Google Colab) → render بـ HyperFrames → MP4**.

كلشي محطوط فهاد الريبو: إلا تمسح الفولدر من البيسي، كتعاود `git clone` و`setup` وكيرجع الورك فلو بحال ما كان.

## الأدوات (كاملين open source / فابور)

| المرحلة | الأداة | فين خدامة |
|---|---|---|
| البحث فالويب | [ddgs](https://github.com/deedy5/ddgs) (DuckDuckGo, Bing, Brave… بلا API key) + [trafilatura](https://github.com/adbar/trafilatura) | البيسي |
| الصور والفيديوهات | Pexels API (فابور) + Openverse (بلا key) | البيسي |
| السكريبت | Claude Code + skill `video-script` | البيسي |
| الفويس أوفر | [Chatterbox](https://github.com/resemble-ai/chatterbox) Multilingual (العربية + 22 لغة، voice cloning) | **Google Colab** (GPU فابور) |
| الكابشنز | من السكريبت، ولا [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | البيسي |
| المونتاج والـ render | [HyperFrames](https://github.com/heygen-com/hyperframes) (HTML/GSAP → MP4، Apache-2.0) + FFmpeg | البيسي |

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

**3. (اختياري) Pexels:** خود key فابور من https://www.pexels.com/api/ وحطو فـ `.env` → `PEXELS_API_KEY=`.

## كيفاش نصاوبو فيديو

**1. شغل الـ server ديال الصوت فـ Colab:**
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ilyasselebrik90-afk/ilyas2007/blob/main/colab/Chatterbox_Server.ipynb)
- Runtime → Change runtime type → **T4 GPU**
- شغل Step 1 (كيعاود يبدا بوحدو)، من بعد Step 2
- كوبي السطر `CHATTERBOX_URL=https://….gradio.live` وحطو فـ `.env`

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

## الأنواع ديال الفيديوهات = Skills

كل نوع ديال الفيديو عندو skill فـ `.claude/skills/type-<name>/` فيها: الفورما، الطول، الستروكتور، إعدادات الصوت، الستايل، والدروس لي تعلمنا. هي المرجع ديالنا لكل فيديو جاي.

- كاين دابا: `type-short-explainer` (فيديو عمودي 30–60 ثانية للـ TikTok/Reels/Shorts)
- نوع جديد؟ قول لـ Claude *"زيد نوع جديد ديال الفيديو: …"* (skill `new-video-type`)، ولا كوبي `templates/video-type/SKILL.md`.
- من بعد كل فيديو، Claude كيزيد الدروس للـ skill وكيدير commit + push.

## الستروكتور

```
.claude/skills/   الورك فلو (make-video, web-research, video-script, voiceover, render-video, new-video-type, type-*) + skills ديال HyperFrames
tools/            السكريبتات (search, fetch_page, stock_media, new_project, tts, captions, build_video, mux)
colab/            Chatterbox_Server.ipynb (server للـ tts.py) + Chatterbox_Manual.ipynb (بيديك)
projects/         فولدر لكل فيديو
voices/           الأصوات لي كنكلونيو (غير لي عندنا الحق فيهم)
templates/        الفونتات العربية (Cairo, Tajawal) + template ديال نوع جديد
```

## ملاحظات
- **الصوت ما كيتخدمش فالبيسي**: كيتخدم فـ Colab. اللينك ديال `gradio.live` كيتبدل كل مرة كتعاود تشغل Colab.
- Colab الفابور كيطفى إلا بقى مدة بلا خدمة: عاود شغل Step 2 وبدل اللينك فـ `.env`.
- Chatterbox كيزيد watermark ما كيتسمعش (Perth) فالصوت.
- استعمل غير الأصوات لي عندك الحق فيهم، وذكر مصدر الصور/الفيديوهات (`assets/credits.json`).
