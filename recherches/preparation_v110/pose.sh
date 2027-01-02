# pose.sh : construit ~/n110 à partir de la v108 + patch v109 (en attendant le dossier v109)
set -e; rm -rf ~/n110; B="/mnt/project-files/projet auber circu v109"
if [ -d "$B" ]; then cp -r "$B" ~/n110; rm -f ~/n110/simulateur_v109.html; else cp -r "/mnt/project-files/projet auber circu v108" ~/n110; rm -f ~/n110/simulateur_v108.html; python3 /mnt/project-files/preparation_comptages/patch109.py ~/n110 | tail -1; fi
cd ~/p; python3 patch110.py ~/n110; cd ~/n110; bash sources/construire.sh simulateur_v110.html 2>&1 | tail -4; ls -la ~/n110/*.html
