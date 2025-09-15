#!/bin/bash

# إنشاء مجلدات مطلوبة
mkdir -p static
mkdir -p tmp

# بدء الخادم باستخدام Gunicorn
exec gunicorn app:app --bind 0.0.0.0:${PORT:-10000} --workers 1 --timeout 120