# نشر مشروع Trimmio على Render

## خطوات النشر على Render:

### 1. إنشاء حساب على Render
- اذهب إلى [render.com](https://render.com)
- أنشئ حساب جديد أو سجل الدخول

### 2. ربط مستودع GitHub
- تأكد من رفع المشروع على GitHub
- في لوحة تحكم Render، اضغط "New +"
- اختر "Web Service"
- اربط مستودع GitHub الخاص بك

### 3. إعدادات النشر
- **Name**: trimmio
- **Environment**: Python 3
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn app:app`

### 4. متغيرات البيئة المطلوبة
أضف المتغيرات التالية في قسم Environment Variables:

```
FLASK_ENV=production
PYTHONUNBUFFERED=1
ASSEMBLYAI_API_KEY=your_assemblyai_key
GEMINI_API_KEY=your_gemini_key
YOUTUBE_API_KEY=your_youtube_key
OPENAI_API_KEY=your_openai_key
```

### 5. إعدادات إضافية
- **Region**: اختر المنطقة الأقرب لك
- **Plan**: Free tier كافي للبداية
- **Auto-Deploy**: تمكين النشر التلقائي عند تحديث الكود

## الملفات المهمة للنشر:

- `render.yaml` - ملف تكوين Render
- `Procfile` - أمر بدء الخادم
- `requirements.txt` - متطلبات Python
- `start.sh` - سكريبت بدء التشغيل (اختياري)

## ملاحظات مهمة:

1. **الذاكرة**: Render قد يحتاج ذاكرة أكثر من Vercel لمعالجة الفيديو
2. **التخزين**: الملفات المؤقتة تُحذف عند إعادة التشغيل
3. **الأمان**: لا تنس إضافة متغيرات البيئة للمفاتيح السرية

## اختبار النشر:
بعد النشر، تأكد من:
- [ ] الصفحة الرئيسية تعمل
- [ ] رفع الملفات يعمل
- [ ] معالجة YouTube تعمل (إذا كانت المفاتيح صحيحة)

## استكشاف الأخطاء:
- راجع سجلات Render في حالة وجود أخطاء
- تأكد من أن جميع التبعيات موجودة في requirements.txt
- راجع متغيرات البيئة