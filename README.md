# CareerMatch AI

<div dir="rtl"><strong>تحليل توافق السيرة الذاتية مع الوصف الوظيفي</strong></div>

**[Source code · كود التطبيق](app.py)** · [Sample job description · مثال للوصف الوظيفي](sample_job_description.txt)

Python · Streamlit · PyPDF · TF-IDF · Scikit-learn

---

<details>
<summary><strong>🇬🇧 English — Click to expand</strong></summary>

<div dir="ltr">

CareerMatch AI compares a résumé with a job description, highlights missing skills and keywords, and checks how the résumé is structured.

## What the app helps you do

Job seekers can see which requirements their résumé already addresses and where they could give clearer evidence of relevant experience. The app suggests a prioritized list of edits before they apply.

## My role and recognition

I built CareerMatch AI independently and entered it in the Kenz AI Hackathon (هاكاثون كنز للذكاء الاصطناعي), where it earned a **silver medal**.

## Features

- Upload a text-based PDF résumé and paste a full job description, with an optional job title.
- Get a weighted score for skill coverage, content similarity and résumé structure.
- Review matched, missing and additional skills and suggested keywords.
- Check for core sections, measurable achievements and action verbs.
- Follow a prioritized improvement plan.
- Export a CSV report or print the HTML report and save it as a PDF.
- Use a responsive Arabic interface without a paid API key.

## How it works

1. Add a résumé and job description.
2. The app extracts the text, compares skills and vocabulary, and checks résumé structure.
3. Review the score and suggested edits, then export the report if needed.

## How the score is calculated

- **45% skill coverage** measures the share of skills detected in the job description that also appear in the résumé.
- **35% text similarity** uses TF-IDF and cosine similarity. The app adjusts the score and caps it at 100%.
- **20% résumé structure** checks for contact details, education, skills and measurable achievements.

If the app recognizes no skills from its list in the job description, it assigns a default skill score of 50%. The weights are specific to this project. The score is intended for personal review only.

## Tools

Python powers the application, Streamlit provides the interface, PyPDF extracts text, Pandas organizes the reports, and Scikit-learn compares the documents.

## Run locally

```bash
python -m venv .venv
```

### Windows

```bash
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

### macOS / Linux

```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Project files

- [`app.py`](app.py)
- [`requirements.txt`](requirements.txt)
- [`README.md`](README.md)
- [`sample_job_description.txt`](sample_job_description.txt)

## Scope and limitations

- Use a text-based PDF for reliable extraction. Scanned images may produce incomplete text.
- The score offers guidance and cannot guarantee acceptance or reproduce a specific applicant tracking system.
- The predefined skill list and synonyms can miss relevant wording. Keyword suggestions currently focus on English.
- Only add skills and experience you genuinely have.
- Processing takes place during the session. The app has no database for storing uploaded files.

</div>

</details>

<details>
<summary><strong>🇸🇦 العربية — اضغط لاستعراض التفاصيل</strong></summary>

<div dir="rtl">

تطبيق تفاعلي لتحليل توافق السيرة الذاتية مع الوصف الوظيفي، واكتشاف فجوات المهارات والكلمات المفتاحية، وفحص جودة بنية السيرة قبل التقديم.

## نبذة وهدف المشروع

يواجه بعض الباحثين عن عمل صعوبة في تحديد مدى توافق سيرتهم الذاتية مع متطلبات الوظيفة ومعرفة الجوانب التي تحتاج إلى تحسين. يساعد المشروع في مقارنة السيرة بالوصف الوظيفي وعرض مؤشرات وتوصيات إرشادية لتخصيصها.

## دوري والإنجاز

طورت هذا المشروع بشكل فردي وشاركت به في هاكاثون كنز للذكاء الاصطناعي، وحصل المشروع على الميدالية الفضية.

## المميزات

- رفع السيرة الذاتية بصيغة PDF.
- إدخال الوصف الوظيفي الكامل، مع إمكانية إضافة المسمى الوظيفي اختياريًا.
- نتيجة توافق موزونة تجمع بين ثلاثة جوانب.
  - تغطية المهارات.
  - توافق الكلمات والمحتوى.
  - جودة بنية السيرة الذاتية.
- اكتشاف المهارات المتطابقة والناقصة والإضافية.
- اقتراح كلمات مفتاحية غير ظاهرة في السيرة.
- فحص أقسام السيرة الأساسية والإنجازات الرقمية وأفعال الإنجاز.
- خطة تحسين مرتبة وقابلة للتطبيق.
- تحميل تقرير CSV.
- تحميل تقرير HTML احترافي قابل للطباعة أو التحويل إلى PDF.
- واجهة عربية حديثة ومتجاوبة.
- لا يحتاج إلى مفتاح API مدفوع.

## منهجية العمل

1. يرفع المستخدم سيرة ذاتية بصيغة PDF نصية ويضيف الوصف الوظيفي، ويمكنه كتابة المسمى الوظيفي اختياريًا.
2. يستخرج التطبيق النص ويقارن المهارات والكلمات مع الوصف الوظيفي، ويفحص عناصر بنية السيرة.
3. يعرض نتيجة إرشادية وتفاصيل المهارات والكلمات المقترحة وخطة تحسين، مع إمكانية تحميل التقرير.

## طريقة احتساب النتيجة

تجمع النتيجة الإجمالية بين ثلاثة مؤشرات موزونة.

- **45٪ تغطية المهارات** — نسبة المهارات المكتشفة في الوصف الوظيفي والموجودة في السيرة.
- **35٪ توافق الكلمات والمحتوى** — مؤشر يعتمد على تشابه النصوص باستخدام TF-IDF وCosine Similarity، مع تعديل المؤشر وتحديده بحد أقصى 100٪.
- **20٪ جودة بنية السيرة** — فحص عناصر مثل التواصل والتعليم والمهارات والإنجازات الرقمية.

إذا لم تُكتشف مهارات من القائمة في الوصف الوظيفي، يستخدم التطبيق قيمة افتراضية تبلغ 50٪ لمؤشر المهارات. هذه الأوزان وقواعد الفحص خاصة بالمشروع، والنتيجة ليست تقييمًا معتمدًا من جهة توظيف.

## الأدوات والتقنيات

- **Python** لبناء منطق التطبيق.
- **Streamlit** لإنشاء الواجهة التفاعلية.
- **PyPDF** لاستخراج النص من ملفات PDF.
- **Pandas** لتنظيم البيانات والتقارير.
- **Scikit-learn** لمقارنة النصوص باستخدام TF-IDF وCosine Similarity.

## التشغيل محليًا

```bash
python -m venv .venv
```

### Windows

```bash
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

### macOS / Linux

```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## بنية المشروع

- [`app.py`](app.py)
- [`requirements.txt`](requirements.txt)
- [`README.md`](README.md)
- [`sample_job_description.txt`](sample_job_description.txt)

## نطاق المشروع

- يفضّل استخدام سيرة PDF نصية، وليس صورة ممسوحة ضوئيًا.
- النتيجة إرشادية وليست ضمانًا للقبول أو محاكاة دقيقة لنظام ATS محدد.
- يعتمد اكتشاف المهارات على قائمة محددة من المهارات ومرادفاتها. لذلك قد لا يتعرف على جميع المهارات أو الصيغ.
- اقتراح الكلمات المفتاحية في النسخة الحالية يركز على الكلمات الإنجليزية.
- لا تضف مهارة أو خبرة لا تمتلكها فعلًا.
- تتم المعالجة خلال جلسة التطبيق، ولا توجد قاعدة بيانات لحفظ الملفات.

</div>

</details>
