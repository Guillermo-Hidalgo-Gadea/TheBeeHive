@ echo off
:: report workerbee busy
echo 9 > \\yangmei.ikn.psy.rub.de\\E\statuslog.txt
:: start video compression
call C:/Users/hidalggc/Anaconda3/Scripts/activate.bat C:/Users/hidalggc/Anaconda3
call python E:/videobatch.py
:: report workerbee done and ready
echo 3 > \\yangmei.ikn.psy.rub.de\\E\statuslog.txt
pause
