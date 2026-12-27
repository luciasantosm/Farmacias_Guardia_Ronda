#!/bin/bash
cd /home/luciasm/FARMACIA/Farmacias_Guardia_Ronda || exit 1

python3 ronda.py
python3 generar_html.py

git add farmacias.json index.html
git diff --staged --quiet || git commit -m "Actualización automática farmacias de guardia"
git push