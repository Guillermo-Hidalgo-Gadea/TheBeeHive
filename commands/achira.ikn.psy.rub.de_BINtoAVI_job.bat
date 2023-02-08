@echo off
    :: report workerbee on task with status = 2
    echo 2 > D:\statuslog.txt
    D:/BINtoAVI.exe < D:\instructions.txt
    :: report workerbee ready for cleanup with status = 3
    echo 3 > D:\statuslog.txt
    