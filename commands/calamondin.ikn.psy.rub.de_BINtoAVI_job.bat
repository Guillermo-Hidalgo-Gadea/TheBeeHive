@echo off
    D:/BINtoAVI.exe < D:\instructions.txt
    :: report workerbee ready for cleanup with status = 2
    echo 2 > D:\statuslog.txt
    