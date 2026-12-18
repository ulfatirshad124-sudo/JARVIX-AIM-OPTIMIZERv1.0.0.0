@echo off
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m PyInstaller --noconfirm --clean --onefile --windowed --name AimOptimizer app.py
echo.
echo Build complete: dist\AimOptimizer.exe
pause
