@ echo off
:: set source and destination variables
set SOURCE=\\calamondin.ikn.psy.rub.de\D
set DESTINATION=\\yangmei.ikn.psy.rub.de\E\ForagingPlatformsArena_local\DataDump
:: start robocopy transfer
::robocopy %SOURCE% %DESTINATION% /MOVE /MT:100 /V /NODCOPY /A-:RASHCNET /XD "\\calamondin.ikn.psy.rub.de\D\$RECYCLE.BIN" /XD "\\calamondin.ikn.psy.rub.de\D\System Volume Information" /XF "metadata*" /XF "statuslog*" /XF "*.exe" /XF "*.bat" /XF "*.tmp" 
robocopy %SOURCE% %DESTINATION% /MOVE /S /E /R:3 /W:2 /MT:100 /TEE /ETA /V /A-:SH /XD "%SOURCE%\$RECYCLE.BIN" /XD "%SOURCE%\System Volume Information" /XF "metadata*" /XF "statuslog*" /XF "*.exe" /XF "*.bat" /XF "*.tmp"
:: report workerbee empty with status = 4
::echo 4 > \\calamondin.ikn.psy.rub.de\D\statuslog.txt
