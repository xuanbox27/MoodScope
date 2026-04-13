@echo off
chcp 936 >nul
chcp 65001 >nul
cls
echo ==============================
echo ���������� - �����ű�
echo ==============================
echo.
echo [1] ������˷��� (Flask)
echo [2] ����ǰ�˿��������� (Vue)
echo [3] ͬʱ����ǰ���
echo [4] ��װ����
echo [5] �˳�
echo.

set /p choice=������ѡ�� (1-5):

if "%choice%"=="1" goto backend
if "%choice%"=="2" goto frontend
if "%choice%"=="3" goto both
if "%choice%"=="4" goto install
if "%choice%"=="5" exit

:backend
echo.
echo ����������˷���...
cd backend
python api/app.py
pause
exit

:frontend
echo.
echo ��������ǰ�˿���������...
cd frontend
npm run dev
pause
exit

:both
echo.
echo ����������˷��� (�´���)...
start "����������-���" cmd /k "cd /d %CD%\backend && python api/app.py"
timeout /t 2 /nobreak >nul
echo.
echo ��������ǰ�˷��� (�´���)...
start "����������-ǰ��" cmd /k "cd /d %CD%\frontend && npm run dev"
echo.
echo ==============================
echo �������!
echo ���API: http://localhost:5000
echo ǰ��ҳ��: http://localhost:3000
echo.
echo �뱣�����������ڿ�����
echo ��Ҫֹͣ������ֱ�ر����ǡ�
echo ==============================
pause
exit

:install
echo.
echo ���ڰ�װ�������...
cd backend
pip install -r requirements.txt
echo.
echo ���ڰ�װǰ������...
cd ..\frontend
npm install
echo.
echo ������װ��ɣ�
pause
exit