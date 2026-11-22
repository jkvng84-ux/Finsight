$ErrorActionPreference = "Stop"
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m PyInstaller --noconfirm --clean --windowed --name FinSight --add-data "resources;resources" main.py
Write-Host "Build completed. Application folder: dist\FinSight"
