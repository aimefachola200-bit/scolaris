@echo off
chcp 65001 >nul
REM Conception : Maitre Aime FACHOLA
REM Autorise les tablettes et telephones du Wi-Fi a joindre le serveur (a lancer UNE SEULE FOIS).
net session >nul 2>&1
if %errorlevel% neq 0 (
  echo Demande des droits administrateur...
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
netsh advfirewall firewall delete rule name="Serveur ecole (tablettes)" >nul 2>&1
netsh advfirewall firewall add rule name="Serveur ecole (tablettes)" dir=in action=allow protocol=TCP localport=5000-5110 profile=any
echo.
echo  OK : les tablettes peuvent maintenant se connecter sans attendre.
echo.
pause
