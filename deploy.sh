#!/bin/bash

echo "🚀 بدء نشر Trimmio على Vercel..."

# التحقق من وجود Git
if [ ! -d ".git" ]; then
    echo "📝 إنشاء Git repository..."
    git init
    git add .
    git commit -m "Initial commit - Trimmio AI Video Shorts Generator"
    echo "✅ تم إنشاء Git repository"
fi

# التحقق من تثبيت Vercel CLI
if ! command -v vercel &> /dev/null; then
    echo "❌ Vercel CLI غير مثبت"
    echo "📦 تثبيت Vercel CLI..."
    echo "قم بتشغيل: npm install -g vercel"
    echo "أو قم بزيارة: https://vercel.com/cli"
    exit 1
fi

echo "🌐 نشر على Vercel..."
vercel

echo ""
echo "🎉 تم النشر بنجاح!"
echo ""
echo "📋 الخطوات التالية:"
echo "1. أضف API keys في Vercel Dashboard:"
echo "   - GEMINI_API_KEY"
echo "   - ASSEMBLYAI_API_KEY"
echo "   - FLASK_ENV=production"
echo ""
echo "2. اختبر الموقع على الرابط الذي ظهر أعلاه"
echo ""
echo "3. شارك الرابط مع الآخرين!"
echo ""
echo "📖 للمزيد من التفاصيل، راجع ملف DEPLOYMENT_GUIDE.md"