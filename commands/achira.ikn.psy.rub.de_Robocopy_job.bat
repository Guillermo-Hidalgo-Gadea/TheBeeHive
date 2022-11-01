@ echo off
:: set source and destination variables
set SOURCE=D:
set DESTINATION=\\yangmei.ikn.psy.rub.de\F
:: start robocopy transfer
robocopy %SOURCE% %DESTINATION% /E /MT:100 /TEE /ETA /V /A-:SH /XD "D:\$RECYCLE.BIN" /XF "*.tmp"
:: report workerbee empty with status = 4
echo 4 > D:statuslog.txt
