# 一键执行：跑全部用例，并生成 HTML 报告（装了 Allure 命令行则追加生成 Allure 报告）
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

$python = "python"
if (Test-Path ".venv\Scripts\python.exe") {
    $python = ".venv\Scripts\python.exe"
}

& $python -m pytest @args
$testExitCode = $LASTEXITCODE

Write-Host ""
Write-Host "HTML 报告：report\pytest-report.html" -ForegroundColor Green

if (Test-Path "report\allure-results") {
    if (Get-Command allure -ErrorAction SilentlyContinue) {
        allure generate report\allure-results -o report\allure-report --clean
        Write-Host "Allure 报告：report\allure-report\index.html（或执行 allure open report\allure-report）" -ForegroundColor Green
    } else {
        Write-Host "未检测到 allure 命令，已保留原始结果：report\allure-results" -ForegroundColor Yellow
        Write-Host "安装后可生成图形报告：npm install -g allure-commandline" -ForegroundColor Yellow
    }
}

exit $testExitCode
