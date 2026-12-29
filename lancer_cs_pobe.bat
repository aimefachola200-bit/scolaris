@echo off
REM Circonscription scolaire de Pobe : application autonome prete a l'emploi (donnees de Pobe deja chargees).
cd /d "%~dp0"
set GESCOL_EDITION=cs
set GESCOL_CS_POBE=1
call lancer.bat
