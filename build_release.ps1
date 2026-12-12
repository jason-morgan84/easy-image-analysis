# builds standard release from python API and flutter UI

$ErrorActionPreference = "Stop"

# sets location as root project directory (in case currently in another directory)
Set-Location $PSScriptRoot

# moves working location to backend
Push-Location backend

# gets list of modules to collect from permitted_imports in constants.py
$collectFlags = python -c "from core.constants import permitted_imports, other_imports; imports = permitted_imports | other_imports; pkgs = sorted({v for v in imports.values() if v}); print(' '.join(f'--collect-all {p}' for p in pkgs))"
$flagArray = $collectFlags -split " "

# builds Python backend with PyInstaller (--onedir)
pyinstaller --onedir --noconsole --name backend_server `
    --exclude-module image_operations `
    --add-data "${tifffileDir}:tifffile" `
    @flagArray main.py
Pop-Location

# moves working location to frontend and builds flutter windows release
Push-Location frontend
flutter build windows --release
Pop-Location

# puts together final EasyImageAnalysis release folder
$releaseDir = "dist_release\EasyImageAnalysis"
if (Test-Path $releaseDir) { Remove-Item -Recurse -Force $releaseDir }
New-Item -ItemType Directory -Path "$releaseDir\backend" | Out-Null

# copy Flutter runner files
Copy-Item -Recurse "frontend\build\windows\x64\runner\Release\*" $releaseDir

# copy PyInstaller backend output & external image_operations folder, excluding test folders
Copy-Item -Recurse "backend\dist\backend_server\*" "$releaseDir\backend"
robocopy "backend\image_operations" "$releaseDir\backend\image_operations" /E /XD "__pycache__" "image_operation_test_output" "testing" | Out-Null
robocopy "backend\luts" "$releaseDir\backend\luts" /E /XD "test_luts" | Out-Null
robocopy "backend\images" "$releaseDir\backend\images" /E /XD "test_luts" | Out-Null


# removes unnecessary files and folders from image_operations

Write-Host "Build complete! Output at: $releaseDir" -ForegroundColor Green