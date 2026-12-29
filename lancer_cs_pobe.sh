#!/bin/sh
# Circonscription scolaire de Pobe : application autonome prete a l'emploi.
cd "$(dirname "$0")"
GESCOL_EDITION=cs GESCOL_CS_POBE=1 exec ./lancer.sh
