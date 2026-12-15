# Universal Analysis Engine

خدمة FastAPI لعرض فهرس مكتبات التحليل وحالة تثبيتها. لا توفر endpoint لتنفيذ أوامر Python عشوائية.

## المسارات العامة

- API: https://universal-analysis-engine.onrender.com
- الصحة: https://universal-analysis-engine.onrender.com/health
- Swagger: https://universal-analysis-engine.onrender.com/docs
- المكتبات: https://universal-analysis-engine.onrender.com/libraries
- حالة المكتبات: https://universal-analysis-engine.onrender.com/libraries/status
- معلومات النظام: https://universal-analysis-engine.onrender.com/system/info

## تشغيل الخدمة

تعمل الخدمة على Render بخطة Free باستخدام Python وFastAPI وUvicorn دون Docker. قد تدخل الخدمة في السكون بعد فترة خمول، فيتأخر أول طلب. تم التحقق من /health وSwagger.

نسخة الاستضافة خفيفة وتثبت FastAPI وUvicorn فقط. تعرض قائمة الـ69 مكتبة، لكن مجموعة التحليل الكاملة غير مثبتة على الخدمة. يعرض /libraries/status ما هو موجود في الخادم؛ وجود مكتبة لا يعني أن استيرادها اختُبر أو أنها جاهزة. ملفات المتطلبات الكاملة محفوظة لإعادة بناء البيئة محلياً.

نسخة Hugging Face نسخة ملفات ثابتة ولا تشغّل FastAPI.

## تثبيت المجموعات محلياً

البيئة المستهدفة Python 3.11 وLinux x86_64/CPU. أنشئ بيئة افتراضية ثم ثبت المجموعات:

~~~bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-all.txt
python verify_all.py
~~~

requirements-core.txt للمكتبات الأساسية، وrequirements-optional.txt وrequirements-ai.txt وrequirements-media.txt للمجموعات الأخرى. بعض مكتبات الذكاء الاصطناعي والوسائط كبيرة. graph-tool تعتمد على مكتبات نظام وليست متاحة كحزمة PyPI عامة متوافقة مع كل الأنظمة؛ راجع compatibility_report.json.

## التحقق المحلي

على Windows x64 وPython 3.11 نجح الاستيراد والاختبار الأساسي لـ68 من 69 مكتبة. تعذر تثبيت graph-tool على Windows. حجم البيئة المحلية يقارب 4.72 GiB. هذه نتائج الجهاز المحلي وليست إثباتاً لحالة خادم Render.

## إعادة البناء

استنسخ مستودع GitHub وثبت ملفات المتطلبات المناسبة. راجع installation_report.json بعد تشغيل verify_all.py؛ لا تعتبر اسم الحزمة وحده دليلاً على جاهزيتها.
