// إدارة مفاتيح API في localStorage
class ApiKeyManager {
    constructor() {
        this.storageKey = 'trimmio_settings';
    }

    // حفظ الإعدادات
    saveSettings(settings) {
        localStorage.setItem(this.storageKey, JSON.stringify(settings));
    }

    // تحميل الإعدادات
    loadSettings() {
        const saved = localStorage.getItem(this.storageKey);
        return saved ? JSON.parse(saved) : {};
    }

    // الحصول على مفتاح محدد
    getApiKey(service) {
        const settings = this.loadSettings();
        const keyMap = {
            'gemini': 'gemini_api_key',
            'assembly': 'assembly_api_key'
        };
        return settings[keyMap[service]] || null;
    }

    // التحقق من توفر المفاتيح
    hasValidKeys() {
        const settings = this.loadSettings();
        return !!(settings.gemini_api_key && settings.assembly_api_key);
    }

    // مسح الإعدادات
    clearSettings() {
        localStorage.removeItem(this.storageKey);
    }

    // إضافة المفاتيح للطلبات
    addKeysToFormData(formData) {
        const settings = this.loadSettings();
        if (settings.gemini_api_key) {
            formData.append('user_gemini_key', settings.gemini_api_key);
        }
        if (settings.assembly_api_key) {
            formData.append('user_assembly_key', settings.assembly_api_key);
        }
        return formData;
    }

    // إضافة المفاتيح كـ headers
    addKeysToHeaders(headers = {}) {
        const settings = this.loadSettings();
        if (settings.gemini_api_key) {
            headers['X-Gemini-Key'] = settings.gemini_api_key;
        }
        if (settings.assembly_api_key) {
            headers['X-Assembly-Key'] = settings.assembly_api_key;
        }
        return headers;
    }

    // تحديث واجهة المستخدم بناءً على حالة المفاتيح
    updateUI() {
        const hasKeys = this.hasValidKeys();
        
        // إضافة تنبيه إذا لم تكن المفاتيح موجودة
        const existingAlert = document.querySelector('.api-keys-alert');
        if (existingAlert) {
            existingAlert.remove();
        }

        if (!hasKeys && !window.location.pathname.includes('/settings')) {
            const alert = document.createElement('div');
            alert.className = 'api-keys-alert';
            alert.style.cssText = `
                background: #fff3cd;
                border: 1px solid #ffeaa7;
                color: #856404;
                padding: 1rem;
                margin: 1rem 0;
                border-radius: 10px;
                text-align: center;
            `;
            alert.innerHTML = `
                <i class="fas fa-exclamation-triangle"></i>
                <strong>تنبيه:</strong> لاستخدام جميع الميزات، يجب إعداد مفاتيح API أولاً.
                <a href="/settings" style="color: #667eea; text-decoration: underline; margin-right: 10px;">
                    إعداد المفاتيح الآن
                </a>
            `;

            // إدراج التنبيه في بداية المحتوى
            const mainContent = document.querySelector('.main-content .container');
            if (mainContent) {
                mainContent.insertBefore(alert, mainContent.firstChild);
            }
        }
    }

    // عرض حالة المفاتيح في شريط التنقل
    showKeyStatus() {
        const hasKeys = this.hasValidKeys();
        const settingsLink = document.querySelector('a[href="/settings"]');
        
        if (settingsLink) {
            const statusIcon = hasKeys ? '🟢' : '🔴';
            const originalText = settingsLink.innerHTML.replace(/🟢|🔴/, '').trim();
            settingsLink.innerHTML = `${statusIcon} ${originalText}`;
        }
    }
}

// إنشاء مثيل عام
const apiManager = new ApiKeyManager();

// تشغيل تحديثات الواجهة عند تحميل الصفحة
document.addEventListener('DOMContentLoaded', function() {
    apiManager.updateUI();
    apiManager.showKeyStatus();
});

// تحديث النماذج لتتضمن المفاتيح
document.addEventListener('submit', function(e) {
    const form = e.target;
    
    // تحقق من أن النموذج يحتاج مفاتيح API
    if (form.action.includes('/upload') || form.action.includes('/process')) {
        const settings = apiManager.loadSettings();
        
        // إضافة مفاتيح كحقول مخفية
        if (settings.gemini_api_key) {
            const geminiInput = document.createElement('input');
            geminiInput.type = 'hidden';
            geminiInput.name = 'user_gemini_key';
            geminiInput.value = settings.gemini_api_key;
            form.appendChild(geminiInput);
        }
        
        if (settings.assembly_api_key) {
            const assemblyInput = document.createElement('input');
            assemblyInput.type = 'hidden';
            assemblyInput.name = 'user_assembly_key';
            assemblyInput.value = settings.assembly_api_key;
            form.appendChild(assemblyInput);
        }
    }
});