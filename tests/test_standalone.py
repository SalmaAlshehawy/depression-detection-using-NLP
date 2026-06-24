#!/usr/bin/env python3
"""
🧪 اختبار النسخة المستقلة لتطبيق كشف الاكتئاب
Test script for Depression Detection Standalone App
"""

import requests
import time
import json

def test_standalone_app():
    """اختبار جميع وظائف التطبيق المستقل"""
    base_url = "http://localhost:5000"
    
    print("🧪 اختبار تطبيق كشف الاكتئاب - النسخة المستقلة")
    print("=" * 60)
    
    # اختبار 1: الصفحة الرئيسية
    print("\n1️⃣ اختبار الصفحة الرئيسية...")
    try:
        response = requests.get(f"{base_url}/", timeout=10)
        if response.status_code == 200:
            print("   ✅ الصفحة الرئيسية تعمل")
        else:
            print(f"   ❌ خطأ في الصفحة الرئيسية: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ لا يمكن الوصول للتطبيق: {e}")
        print("   💡 تأكد من تشغيل التطبيق أولاً")
        return False
    
    # اختبار 2: اختيار اللغة
    print("\n2️⃣ اختبار اختيار اللغة...")
    try:
        session = requests.Session()
        response = session.post(f"{base_url}/set_language", 
                              data={'language': 'arabic'}, timeout=10)
        if response.status_code == 302:  # إعادة توجيه متوقعة
            print("   ✅ اختيار اللغة العربية يعمل")
        else:
            print(f"   ❌ خطأ في اختيار اللغة: {response.status_code}")
    except Exception as e:
        print(f"   ❌ خطأ في اختيار اللغة: {e}")
    
    # اختبار 3: لوحة التحكم
    print("\n3️⃣ اختبار لوحة التحكم...")
    try:
        response = session.get(f"{base_url}/dashboard", timeout=10)
        if response.status_code == 200:
            print("   ✅ لوحة التحكم تعمل")
        else:
            print(f"   ❌ خطأ في لوحة التحكم: {response.status_code}")
    except Exception as e:
        print(f"   ❌ خطأ في لوحة التحكم: {e}")
    
    # اختبار 4: صفحة تحليل تويتر
    print("\n4️⃣ اختبار صفحة تحليل تويتر...")
    try:
        response = session.get(f"{base_url}/twitter_analysis", timeout=10)
        if response.status_code == 200:
            print("   ✅ صفحة تحليل تويتر تعمل")
        else:
            print(f"   ❌ خطأ في صفحة تحليل تويتر: {response.status_code}")
    except Exception as e:
        print(f"   ❌ خطأ في صفحة تحليل تويتر: {e}")
    
    # اختبار 5: تحليل تويتر (وضع التجريب)
    print("\n5️⃣ اختبار تحليل تويتر (وضع التجريب)...")
    try:
        response = session.post(f"{base_url}/analyze_twitter", 
                              data={'username': 'test_user'}, timeout=15)
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("   ✅ تحليل تويتر يعمل (وضع التجريب)")
                print(f"      📊 النتيجة: اكتئاب = {result.get('result', {}).get('is_depressed', 'غير محدد')}")
            else:
                print(f"   ⚠️ تحليل تويتر لا يعمل: {result}")
        else:
            print(f"   ❌ خطأ في تحليل تويتر: {response.status_code}")
    except Exception as e:
        print(f"   ❌ خطأ في تحليل تويتر: {e}")
    
    # اختبار 6: الاستبيان التفاعلي
    print("\n6️⃣ اختبار الاستبيان التفاعلي...")
    try:
        response = session.get(f"{base_url}/chatbot", timeout=10)
        if response.status_code == 200:
            print("   ✅ صفحة الاستبيان تعمل")
            
            # اختبار إرسال إجابات
            print("   🤖 اختبار إرسال الإجابات...")
            answers_sent = 0
            for i in range(10):  # 10 أسئلة
                answer = f"أشعر بحالة جيدة اليوم - إجابة تجريبية رقم {i+1}"
                response = session.post(f"{base_url}/submit_answer", 
                                      data={'answer': answer}, timeout=10)
                if response.status_code == 200:
                    result = response.json()
                    answers_sent += 1
                    if result.get('completed'):
                        print(f"   ✅ تم إكمال الاستبيان بعد {answers_sent} إجابات")
                        print(f"      📊 النتيجة: اكتئاب = {result.get('result', {}).get('is_depressed', 'غير محدد')}")
                        break
                else:
                    print(f"   ❌ خطأ في الإجابة {i+1}: {response.status_code}")
                    break
            
            if answers_sent == 10:
                print("   ⚠️ تم إرسال جميع الإجابات بدون إكمال")
                
        else:
            print(f"   ❌ خطأ في صفحة الاستبيان: {response.status_code}")
    except Exception as e:
        print(f"   ❌ خطأ في الاستبيان: {e}")
    
    # اختبار 7: صفحة النتائج
    print("\n7️⃣ اختبار صفحة النتائج...")
    try:
        response = session.get(f"{base_url}/results", timeout=10)
        if response.status_code == 200:
            print("   ✅ صفحة النتائج تعمل")
        elif response.status_code == 302:
            print("   ⚠️ إعادة توجيه من صفحة النتائج (طبيعي)")
        else:
            print(f"   ❌ خطأ في صفحة النتائج: {response.status_code}")
    except Exception as e:
        print(f"   ❌ خطأ في صفحة النتائج: {e}")
    
    # اختبار 8: صفحة التوصيات
    print("\n8️⃣ اختبار صفحة التوصيات...")
    try:
        response = session.get(f"{base_url}/recommendations", timeout=10)
        if response.status_code == 200:
            print("   ✅ صفحة التوصيات تعمل")
        else:
            print(f"   ❌ خطأ في صفحة التوصيات: {response.status_code}")
    except Exception as e:
        print(f"   ❌ خطأ في صفحة التوصيات: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 انتهى الاختبار!")
    print("\n📋 ملخص:")
    print("✅ إذا رأيت معظم العلامات خضراء، فالتطبيق يعمل بشكل صحيح")
    print("❌ إذا رأيت علامات حمراء، تحقق من:")
    print("   - تشغيل التطبيق على http://localhost:5000")
    print("   - تثبيت جميع المتطلبات")
    print("   - عدم استخدام البورت 5000 من تطبيق آخر")
    
    print(f"\n🌐 لاختبار يدوي، افتح: {base_url}")
    return True

if __name__ == "__main__":
    print("🚀 بدء اختبار النسخة المستقلة...")
    print("📝 تأكد من تشغيل التطبيق قبل البدء")
    input("📥 اضغط Enter للمتابعة...")
    test_standalone_app()
