# Universal Analysis Engine

خدمة FastAPI لعرض قائمة مكتبات التحليل والتحقق من وجودها. لا توفر الخدمة endpoint لتنفيذ Python أوامر عشوائية.

## الملفات والتثبيت

البيئة تستهدف Python 3.11 وLinux x86_64/CPU. ثبّت المجموعات بهذا الترتيب:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-all.txt
python verify_all.py
```

`requirements-core.txt` للخدمة ومكتبات التحليل الأساسية، و`requirements-optional.txt` و`requirements-ai.txt` و`requirements-media.txt` للمجموعات الأخرى. القائمة الكاملة ثقيلة جداً؛ ملفات AI والوسائط قد تحتاج مساحة وتنزيلاً كبيرين. graph-tool مكتبة نظام مترجمة ولا تتوفر كحزمة pip عامة موثوقة؛ راجع `compatibility_report.json`. لا يعد وجود الاسم في ملف المتطلبات إثباتاً على نجاح الاستيراد.

## التشغيل محلياً

```bash
uvicorn app:app --host 0.0.0.0 --port 7860
```

المسارات: `/health`، `/libraries`، `/libraries/status`، `/system/info`، وتوثيق Swagger على `/docs`.

## النشر المجاني

ملف `render.yaml` يعرّف خدمة Render بخطة مجانية وتشغيل Python مباشر باستخدام Uvicorn وFastAPI. اربط مستودع GitHub بـ Render ثم اختر Blueprint من هذا المستودع. Render المجاني يوقف الخدمة بعد 15 دقيقة من الخمول، ويستخدم قرصًا مؤقتًا؛ الكود يبقى محفوظًا في Git. أما Hugging Face Space الحالي فهو نسخة ملفات ثابتة ولا يشغّل FastAPI.

## إعادة البناء

استنسخ المستودع، ثم نفّذ خطوات البيئة أو اربطه بخدمة Render عبر `render.yaml`. راجع `installation_report.json` بعد تشغيل `verify_all.py`؛ التقرير يُكتب بنتيجة كل استيراد واختبار أساسي.
