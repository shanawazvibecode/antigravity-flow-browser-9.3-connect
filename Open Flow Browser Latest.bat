@echo off
setlocal
powershell -NoProfile -Command "Get-Process | Where-Object { $_.ProcessName -like 'Flow Browser*' } | Stop-Process -Force -ErrorAction SilentlyContinue"
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='msedgewebview2.exe'\" | Where-Object { $_.CommandLine -like '*FlowCreator*' -or $_.CommandLine -like '*Flow Browser*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
timeout /t 2 /nobreak >nul
set "WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS=--remote-debugging-port=9333"
powershell -NoProfile -Command "$exe = Get-ChildItem 'D:\Flow Browser 8.0.18\Flow Browser *.exe' | Sort-Object Name -Descending | Select-Object -First 1; if ($exe) { Start-Process -FilePath $exe.FullName -WorkingDirectory 'D:\Flow Browser 8.0.18' }"
