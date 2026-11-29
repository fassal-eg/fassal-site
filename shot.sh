#!/bin/bash
cd /downloads/fassal
google-chrome --headless --no-sandbox --disable-gpu --virtual-time-budget=8000 --screenshot=/downloads/fassal/eg.png --window-size=1200,900 file:///downloads/fassal/dist/index.html >/dev/null 2>&1
sed 's/let C=.EG./let C="SA"/' dist/index.html > dist/_sa.html
google-chrome --headless --no-sandbox --disable-gpu --virtual-time-budget=8000 --screenshot=/downloads/fassal/sa.png --window-size=1200,900 file:///downloads/fassal/dist/_sa.html >/dev/null 2>&1
rm dist/_sa.html
