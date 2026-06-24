@echo off
echo ========================================
echo    Depression Detector - Standalone
echo ========================================
echo.
echo اختر طريقة التشغيل:
echo 1. Docker (موصى به)
echo 2. Python مباشرة
echo 3. خروج
echo.
set /p choice="اختر رقم (1-3): "

if "%choice%"=="1" goto docker
if "%choice%"=="2" goto python
if "%choice%"=="3" goto exit
goto invalid

:docker
echo.
echo 🐳 تشغيل باستخدام Docker...
echo بناء الصورة...
docker build -t depression-standalone .
if errorlevel 1 (
    echo ❌ فشل في بناء الصورة
    pause
    goto menu
)

echo تشغيل التطبيق...
docker run -d -p 5000:5000 --name depression-standalone-app depression-standalone
if errorlevel 1 (
    echo ❌ فشل في تشغيل الحاوية
    pause
    goto menu
)

echo.
echo ✅ تم تشغيل التطبيق بنجاح!
echo 🌐 افتح المتصفح على: http://localhost:5000
echo.
echo للإيقاف: docker stop depression-standalone-app
pause
goto exit

:python
echo.
echo 🐍 تشغيل باستخدام Python...
echo تثبيت المتطلبات...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ فشل في تثبيت المتطلبات
    pause
    goto menu
)

echo تشغيل التطبيق...
echo.
echo ✅ سيتم تشغيل التطبيق...
echo 🌐 افتح المتصفح على: http://localhost:5000
echo 🛑 للإيقاف اضغط Ctrl+C
echo.
python app.py
pause
goto exit

:invalid
echo.
echo ❌ اختيار غير صحيح
pause
goto menu

:exit
echo.
echo 👋 شكراً لاستخدام التطبيق!
pause
