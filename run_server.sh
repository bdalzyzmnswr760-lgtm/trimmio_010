#!/bin/bash

# تفعيل البيئة الافتراضية
source .venv/bin/activate

# التأكد من وجود المجلدات المطلوبة
mkdir -p static

echo "🚀 بدء تشغيل خادم Trimmio..."
echo "📍 الموقع سيكون متاح على: http://localhost:5001"
echo "⏹️  لإيقاف الخادم، اضغط Ctrl+C"
echo ""

# تشغيل الخادم
python app.py