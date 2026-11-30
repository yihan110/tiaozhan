# 在可见终端窗口内打印 C4D 本地 Ollama 真机证据，供运行截图采集。
# 全部数据来自本机实采：设备 CIM、ollama 探测、本地 API 推理。
$ErrorActionPreference = "Continue"
chcp 65001 > $null
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$agent = Split-Path -Parent $MyInvocation.MyCommand.Path
$root  = Split-Path $agent -Parent
$py    = "C:\Users\lucky\Desktop\01python\python.exe"
$exe   = "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe"

# 窗口最大化
Add-Type -Name WinMax -Namespace W -MemberDefinition '[System.Runtime.InteropServices.DllImport("user32.dll")] public static extern bool ShowWindow(System.IntPtr h,int n);'
[W.WinMax]::ShowWindow((Get-Process -Id $PID).MainWindowHandle, 3) | Out-Null

Clear-Host
Write-Host "================ C4D Local LLM Agent - Ollama Run Evidence ================" -ForegroundColor Cyan
Write-Host ("captured_at: " + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'))
Write-Host ""

$os  = Get-CimInstance Win32_OperatingSystem
$cpu = Get-CimInstance Win32_Processor
$gpu = (Get-CimInstance Win32_VideoController | ForEach-Object { $_.Name }) -join "; "
Write-Host ("OS      : " + $os.Caption)
Write-Host ("CPU     : " + $cpu.Name)
Write-Host ("Memory  : " + [math]::Round($os.TotalVisibleMemorySize/1MB,1) + " GB total / " + [math]::Round($os.FreePhysicalMemory/1MB,1) + " GB free")
Write-Host ("GPU     : " + $gpu)
Write-Host ("Ollama  : " + ((& $exe --version) 2>&1) + "  host http://127.0.0.1:11434")
Write-Host ("Models  :")
& $exe list
Write-Host ""

Push-Location $agent
Write-Host "---- doctor (local_agent.py) ----"
& $py doctor_short.py
Pop-Location

Write-Host ""
Write-Host "---- live inference (/api/generate) ----"
$body = @{ model = "gemma4:e2b"; system = "你是严谨的中文答题助手，直接给出定义，不要寒暄、不要反问、不要展开思考过程。"; prompt = "给'过拟合'下一句中文定义。"; stream = $false; options = @{ temperature = 0.2; num_predict = 512 } } | ConvertTo-Json
$r = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/generate" -Method Post -Body $body -ContentType "application/json" -TimeoutSec 240
$eval_s  = [math]::Round($r.eval_duration/1e9, 2)
$prompt_s = [math]::Round($r.prompt_eval_duration/1e9, 2)
Write-Host ("model            : " + $r.model)
Write-Host ("prompt_eval      : " + $r.prompt_eval_count + " tok / " + $prompt_s + " s = " + [math]::Round($r.prompt_eval_count/$prompt_s,1) + " tok/s")
Write-Host ("generate eval    : " + $r.eval_count + " tok / " + $eval_s + " s = " + [math]::Round($r.eval_count/$eval_s,1) + " tok/s")
Write-Host ("load_duration    : " + [math]::Round($r.load_duration/1e9,2) + " s")
Write-Host ("answer           : " + $r.response.Trim())
Write-Host "========================================================================"
Start-Sleep -Seconds 3600
