@echo off
rem Kurye Tycoon - Toplu simulasyon (Windows). Mac surumu: Tools/toplu_test.sh (ayni Unity yontemi, ayni rapor).
rem Unity KAPALIYKEN cift tikla ya da komut satirindan:
rem   toplu_test.bat                 hepsi, 32x (denge onayi), Klasik 60 gun
rem   toplu_test.bat 64 tohum 120    hiz, secim (hepsi / tohum / senaryo), gun
rem   Unity icinden: Kurye Tycoon > Toplu test baslat (Unity kapanir)  ->  toplu_test.bat 32 hepsi 60 bekle
rem Rapor: <proje>\TopluTest\toplu_TARIH\toplu_ozet.txt. Hepsi birkac saat surer; bilgisayar uyumasin.
chcp 65001 >nul
setlocal EnableDelayedExpansion

set "HIZ=%~1"
if "%HIZ%"=="" set "HIZ=32"
set "SEC=%~2"
if "%SEC%"=="" set "SEC=hepsi"
set "GUN=%~3"
if "%GUN%"=="" set "GUN=60"
set /a ZAMAN_ASIMI=360
if %GUN% GTR 60 set /a ZAMAN_ASIMI=360*%GUN%/60

rem 1) Proje koku: bu dosya <proje>\Assets\KuryeTycoon\Tools icinde
for %%I in ("%~dp0..\..\..") do set "PROJE=%%~fI"
if not exist "%PROJE%\ProjectSettings\ProjectVersion.txt" (
  echo HATA: Unity projesi bulunamadi: %PROJE%
  pause & exit /b 2
)

rem 2) Unity yolu: UNITY_PATH ya da Hub'da projenin surumu
set "UNITY=%UNITY_PATH%"
if "%UNITY%"=="" (
  for /f "tokens=2" %%V in ('findstr /b "m_EditorVersion:" "%PROJE%\ProjectSettings\ProjectVersion.txt"') do set "SURUM=%%V"
  set "UNITY=C:\Program Files\Unity\Hub\Editor\!SURUM!\Editor\Unity.exe"
)
if not exist "%UNITY%" (
  echo HATA: Unity bulunamadi: %UNITY%
  echo UNITY_PATH ortam degiskeniyle Unity.exe yolunu ver.
  pause & exit /b 2
)

rem 3) Bu proje Unity'de acik mi (ayni proje iki kez acilamaz). u160: surec adina degil projenin kilit dosyasina bakilir
rem    (Temp\UnityLockfile, acik editor kilitli tutar): baska projede acik Unity ya da kapanirken artakalan yardimci
rem    Unity.exe surecleri engellemez. 4. arguman "bekle" ise (Unity menusunden baslatildi) en cok 3 dakika beklenir.
set "KILIT=%PROJE%\Temp\UnityLockfile"
set "SAY=0"
:kilit
set "ACIK="
if exist "%KILIT%" (
  2>nul ( >>"%KILIT%" (call ) ) || set "ACIK=1"
)
if defined ACIK (
  if /i "%~4"=="bekle" if !SAY! LSS 36 (
    set /a SAY+=1
    timeout /t 5 /nobreak >nul
    goto kilit
  )
  echo HATA: Proje Unity'de acik. Once Unity editorunu kapat, sonra yeniden calistir.
  pause & exit /b 2
)

rem 4) Calistir. u154: -nographics yok: Windows'ta grafik aygiti olmadan kameralar goruntu hedefi kuramiyor, Unity
rem    parcacik ciziminde cokuyordu. Ekran kartiyla batchmode da pencere acmaz.
for /f %%T in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set "ZAMAN=%%T"
set "CIKTI=%PROJE%\TopluTest\toplu_%ZAMAN%"
mkdir "%CIKTI%" 2>nul
set "LOG=%CIKTI%\unity.log"
echo ==^> Proje: %PROJE%
echo ==^> Unity: %UNITY%
echo ==^> Koşular: %SEC% · Klasik %GUN% gün · hız %HIZ%x · zaman aşımı %ZAMAN_ASIMI% dk
echo ==^> Rapor: %CIKTI%
echo Bu pencereyi kapatma. İlerleme için: %LOG%
echo.
"%UNITY%" -batchmode -projectPath "%PROJE%" -executeMethod KuryeTycoon.EditorTools.TopluTest.Calistir -logFile "%LOG%" -topluCikti "%CIKTI%" -topluHiz %HIZ% -topluSec %SEC% -topluGun %GUN% -topluZamanAsimi %ZAMAN_ASIMI%
set KOD=%ERRORLEVEL%

echo.
if exist "%CIKTI%\toplu_ozet.txt" (
  type "%CIKTI%\toplu_ozet.txt"
) else (
  echo toplu_ozet.txt oluşmadı. Unity logunun sonu:
  powershell -NoProfile -Command "Get-Content -Path '%LOG%' -Tail 30"
)
echo.
if "%KOD%"=="0" (echo BAŞARILI ^(çıkış kodu 0^)) else (echo BAŞARISIZ ^(çıkış kodu %KOD%^))
echo Rapor klasörü: %CIKTI%
start "" "%CIKTI%"
pause
exit /b %KOD%
