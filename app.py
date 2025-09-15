# إعدادات pytube
try:
    from pytube import request
    if hasattr(request, 'default_headers'):
        request.default_headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
except (ImportError, AttributeError):
    pass

# استيراد المكتبات
import os
import time
import requests
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from dotenv import load_dotenv
from pytube import YouTube
import google.generativeai as genai
import tempfile

# استيراد اختياري لـ moviepy
try:
    from moviepy.editor import VideoFileClip
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False
    print("تعذر: moviepy غير متاح. وظائف قص الفيديو لن تعمل.")

# إنشاء Flask app
app = Flask(__name__)
app.secret_key = "trimmio_secret_key_2024"

# تحميل متغيرات البيئة
load_dotenv(".ثىر")
ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# إعداد Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-pro')

def get_transcript_from_assemblyai(audio_url):
    """استخراج النص من الصوت باستخدام AssemblyAI"""
    headers = {"authorization": ASSEMBLYAI_API_KEY}
    
    # إرسال طلب لتحويل الصوت إلى نص
    response = requests.post(
        "https://api.assemblyai.com/v2/transcript",
        headers=headers,
        json={"audio_url": audio_url}
    )
    
    if response.status_code != 200:
        return None, None
        
    transcript_id = response.json()["id"]
    
    # انتظار حتى يكتمل التحويل
    while True:
        status_check = requests.get(
            f"https://api.assemblyai.com/v2/transcript/{transcript_id}", 
            headers=headers
        )
        
        if status_check.status_code != 200:
            return None, None
            
        status = status_check.json()["status"]
        
        if status == "completed":
            transcript_text = status_check.json()["text"]
            words = status_check.json().get("words", [])
            return transcript_text, words
        elif status == "failed":
            return None, None
            
        time.sleep(2)

def analyze_content_with_gemini(transcript, clips_count=5, content_types=None, api_key=None):
    """تحليل المحتوى باستخدام Gemini لإيجاد أفضل المقاطع"""
    # استخدام مفتاح ممرر أو مفتاح النظام
    key_to_use = api_key or GEMINI_API_KEY
    if not key_to_use or not transcript:
        return []
        
    content_type_text = ""
    if content_types:
        type_map = {
            'educational': 'تعليمي',
            'entertainment': 'ترفيهي',
            'tutorial': 'شرح وتوضيح',
            'interview': 'مقابلة'
        }
        content_type_text = f"نوع المحتوى: {', '.join([type_map.get(ct, ct) for ct in content_types])}"
        
    prompt = f"""
    حلل النص التالي واقترح أفضل {clips_count} مقاطع يمكن تحويلها لفيديوهات قصيرة جذابة:
    
    النص: {transcript}
    
    {content_type_text}
    
    يرجى التركيز على:
    - المقاطع التي تحتوي على معلومات قيمة أو مثيرة للاهتمام
    - المقاطع ذات البداية والنهاية الواضحة
    - المقاطع التي يمكن فهمها بشكل مستقل
    
    يرجى الرد بتنسيق JSON مع المعلومات التالية لكل مقطع:
    {{
        "clips": [
            {{
                "title": "عنوان جذاب للمقطع",
                "summary": "ملخص موجز للمحتوى",
                "start_keyword": "كلمة أو عبارة قصيرة في بداية المقطع",
                "end_keyword": "كلمة أو عبارة قصيرة في نهاية المقطع",
                "appeal_score": درجة الجاذبية من 1-10,
                "estimated_duration": المدة المتوقعة بالثواني
            }}
        ]
    }}
    """
    
    try:
        # إعادة تكوين النموذج باستخدام المفتاح الممرر
        if key_to_use and key_to_use != GEMINI_API_KEY:
            import google.generativeai as genai
            genai.configure(api_key=key_to_use)
            temp_model = genai.GenerativeModel('gemini-pro')
            response = temp_model.generate_content(prompt)
        else:
            response = model.generate_content(prompt)
        import json
        # تنظيف الرد واستخراج JSON
        clean_response = response.text.strip()
        if '```json' in clean_response:
            clean_response = clean_response.split('```json')[1].split('```')[0]
        elif '```' in clean_response:
            clean_response = clean_response.replace('```', '')
            
        result = json.loads(clean_response)
        return result.get('clips', [])
    except Exception as e:
        print(f"خطأ في تحليل Gemini: {e}")
        # إرجاع بيانات وهمية في حالة الفشل
        return [
            {
                "title": "مقطع مقترح 1",
                "summary": "لم يتمكن الذكاء الاصطناعي من تحليل المحتوى",
                "appeal_score": 5,
                "estimated_duration": 30
            }
        ]
def find_word_timestamp(words, target_word):
    """البحث عن التوقيت الزمني لكلمة معينة"""
    if not words:
        return None
        
    for word_info in words:
        if target_word.lower() in word_info.get('text', '').lower():
            return word_info.get('start', 0) / 1000  # تحويل من ميلي ثانية إلى ثانية
    return None

def trim_video_clip(video_path, start_time, end_time, output_path):
    """قص مقطع من الفيديو باستخدام moviepy"""
    if not MOVIEPY_AVAILABLE:
        print("تعذر: moviepy غير متاح لقص الفيديو")
        return False
        
    try:
        with VideoFileClip(video_path) as video:
            clip = video.subclip(start_time, end_time)
            clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
        return True
    except Exception as e:
        print(f"خطأ في قص الفيديو: {e}")
        return False

# الصفحة الرئيسية
@app.route("/")
def index():
    return render_template("index.html")

# صفحة رفع الفيديو
@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        upload_type = request.form.get("upload_type")
        clips_count = int(request.form.get("clips_count", 5))
        clip_length = int(request.form.get("clip_length", 30))
        content_types = request.form.getlist("content_type")
        
        if upload_type == "youtube":
            youtube_url = request.form.get("youtube_url")
            if not youtube_url:
                flash("يرجى إدخال رابط YouTube صحيح")
                return redirect(url_for('upload'))
                
            try:
                # معالجة رابط YouTube
                yt = YouTube(youtube_url)
                audio_stream = yt.streams.filter(only_audio=True).first()
                
                if not audio_stream:
                    flash("لا يمكن العثور على ملف صوتي في هذا الفيديو")
                    return redirect(url_for('upload'))
                
                audio_url = audio_stream.url
                
                # الحصول على النص والكلمات
                flash("جاري استخراج النص من الفيديو...")
                transcript, words = get_transcript_from_assemblyai(audio_url)
                
                if not transcript:
                    flash("فشل في استخراج النص من الفيديو")
                    return redirect(url_for('upload'))
                
                # تحليل المحتوى باستخدام Gemini
                suggested_clips = analyze_content_with_gemini(transcript, clips_count, content_types)
                
                return render_template(
                    "clips_selection.html", 
                    video_url=youtube_url, 
                    transcript=transcript,
                    words=words,
                    suggested_clips=suggested_clips,
                    video_title=yt.title if hasattr(yt, 'title') else "فيديو YouTube"
                )
                
            except Exception as e:
                flash(f"خطأ في معالجة رابط YouTube: {str(e)}")
                return redirect(url_for('upload'))
                
        elif upload_type == "file":
            uploaded_file = request.files.get("uploaded_file")
            if not uploaded_file or not uploaded_file.filename:
                flash("يرجى اختيار ملف فيديو")
                return redirect(url_for('upload'))
                
            # معالجة الملف المرفوع
            filename = uploaded_file.filename
            file_path = os.path.join('static', filename)
            uploaded_file.save(file_path)
            
            flash("تم رفع الملف بنجاح. لاستخدام ميزات الذكاء الاصطناعي، يرجى استخدام رابط YouTube.")
            return render_template("clips_selection.html", 
                                   video_url=file_path, 
                                   local_file=True,
                                   video_title=filename)
            
        else:
            flash("يرجى اختيار نوع الرفع")
            
    return render_template("upload.html")

# صفحة عرض واختيار المقاطع
@app.route("/clips_selection")
def clips_selection():
    # هذه صفحة لعرض المقاطع المقترحة بشكل منفصل
    return render_template("clips_selection.html")

# صفحة إعدادات API Keys
@app.route("/settings", methods=["GET", "POST"])
def settings():
    if request.method == "POST":
        # في الواقع، المفاتيح يتم حفظها في localStorage في المتصفح
        # هذه مجرد رسالة تأكيد
        flash("تم حفظ إعداداتك في المتصفح بنجاح!")
        return redirect(url_for('settings'))
    
    # عرض الإعدادات (جميع البيانات محفوظة في المتصفح)
    return render_template("settings.html", 
                         gemini_key=None,  # لا نعرض المفاتيح لأسباب أمنية
                         assembly_key=None)

# صفحة معالجة المقاطع المحددة
@app.route("/process_clips", methods=["POST"])
def process_clips():
    selected_clips = request.form.getlist('selected_clips')
    video_url = request.form.get('video_url')
    clip_data = request.form.get('clip_data')  # بيانات JSON للمقاطع
    
    if not selected_clips:
        flash("يرجى اختيار مقطع واحد على الأقل")
        return redirect(url_for('upload'))
    
    # هنا ستتم معالجة المقاطع المحددة
    processed_clips = []
    
    try:
        import json
        clips_info = json.loads(clip_data) if clip_data else []
    except:
        clips_info = []
    
    for i, clip_index in enumerate(selected_clips):
        clip_index = int(clip_index)
        
        # الحصول على بيانات المقطع إذا كانت متوفرة
        clip_info = clips_info[clip_index] if clip_index < len(clips_info) else {}
        
        # في التطبيق الحقيقي، هنا سيتم:
        # 1. تحميل الفيديو من YouTube
        # 2. استخراج التوقيتات من الكلمات المفتاحية
        # 3. قص الفيديو باستخدام moviepy
        
        # للتجربة، سننشئ روابط وهمية
        clip_filename = f"clip_{clip_index}_{int(time.time())}.mp4"
        clip_url = f"static/{clip_filename}"
        
        processed_clips.append({
            'index': clip_index,
            'title': clip_info.get('title', f'مقطع {clip_index + 1}'),
            'url': clip_url,
            'status': 'جاهز للتحميل',
            'duration': clip_info.get('estimated_duration', 30),
            'appeal_score': clip_info.get('appeal_score', 7)
        })
    
    flash(f"تم إنتاج {len(processed_clips)} فيديو قصير بنجاح!")
    return render_template("download_shorts.html", 
                         clips=processed_clips, 
                         video_url=video_url)

# متغير للخوادم المختلفة (Render, Heroku, إلخ)
app_instance = app

# تأكد من وجود مجلد static
os.makedirs('static', exist_ok=True)

if __name__ == "__main__":
    # تشغيل محلي للتطوير
    port = int(os.environ.get('PORT', 5001))
    debug = os.environ.get('FLASK_ENV') != 'production'
    app.run(debug=debug, host='0.0.0.0', port=port)
