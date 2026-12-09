# 一键跑本仓库的全部校验，并把真实输出写进 docs/checks/。
# 用法（仓库根目录）: powershell -NoProfile -File scripts/run-checks.ps1
# 兼容 Windows PowerShell 5.1 与 PowerShell 7；日志统一写 UTF-8 无 BOM。
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$demo = Join-Path $root 'scripts/activity-demo'
$logs = Join-Path $root 'docs/checks'
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$env:PYTHONIOENCODING = 'utf-8'
$utf8 = New-Object System.Text.UTF8Encoding($false)

function SaveLog($path, $text) {
    [System.IO.File]::WriteAllText($path, [string]$text, $utf8)
}

function ReadUtf8($path) {
    return [System.IO.File]::ReadAllText($path, [System.Text.Encoding]::UTF8)
}

function Section($name) {
    Write-Output ('=' * 70)
    Write-Output ('[{0}] {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $name)
    Write-Output ('=' * 70)
}

# 1. 结构验收：期望打印 SCRIPT_CHECK_OK 且退出码 0
Section 'AC1-AC4 结构验收 verify_script.py'
Push-Location $demo
$out = & python verify_script.py 2>&1 | Out-String
$code = $LASTEXITCODE
Pop-Location
$out
Write-Output ('exit_code={0}' -f $code)
SaveLog (Join-Path $logs 'verify.log') ($out + ('exit_code={0}' -f $code) + "`r`n")
if ($code -ne 0) { throw 'verify_script.py 失败' }

# 2. 反向用例：在临时副本上改坏时长、清空一格、删一行报名者，期望非 0 退出
Section '反向用例：改坏副本必须报错'
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ('activity-demo-neg-' + [guid]::NewGuid().ToString('N'))
Copy-Item -Recurse $demo $tmp
$seg1 = Join-Path $tmp 'segment-01.md'
$t = ReadUtf8 $seg1
$t = $t.Replace('| 入口：活动菜单 | 18 |', '| 入口：活动菜单 | 300 |')
$t = $t.Replace('| 1-2 | 活动列表页，顶部是搜索框与状态筛选，下方是卡片式活动列表，右上角蓝色「新建活动」按钮 |', '| 1-2 |  |')
SaveLog $seg1 $t
$demo2 = Join-Path $tmp 'demo-data.md'
$t2 = ReadUtf8 $demo2
$idx = $t2.IndexOf('| demo=true | 报名者 | P-12')
if ($idx -ge 0) {
    $end = $t2.IndexOf("`n", $idx)
    $t2 = $t2.Substring(0, $idx) + $t2.Substring($end + 1)
}
SaveLog $demo2 $t2
Push-Location $tmp
$neg = & python verify_script.py 2>&1 | Out-String
$negCode = $LASTEXITCODE
Pop-Location
$neg
Write-Output ('exit_code={0}' -f $negCode)
SaveLog (Join-Path $logs 'verify-negative.log') ($neg + ('exit_code={0}' -f $negCode) + "`r`n")
Remove-Item -Recurse -Force $tmp
if ($negCode -eq 0) { throw '反向用例未被拦下' }

# 3. 同源导出：Markdown -> DOCX -> PDF
Section '同源导出 export_docs.py'
Push-Location $demo
$exp = & python export_docs.py 2>&1 | Out-String
$expCode = $LASTEXITCODE
Pop-Location
$exp
Write-Output ('exit_code={0}' -f $expCode)
SaveLog (Join-Path $logs 'export.log') ($exp + ('exit_code={0}' -f $expCode) + "`r`n")
if ($expCode -ne 0) { throw 'export_docs.py 失败' }

# 4. 实测值：文件字节数、Markdown 总字符数、PDF 页数
Section '实测值'
$rows = New-Object System.Collections.ArrayList
[void]$rows.Add('item,value')
Get-ChildItem $demo -Filter *.md | Sort-Object Name | ForEach-Object {
    [void]$rows.Add(('scripts/activity-demo/{0},{1}' -f $_.Name, $_.Length))
}
foreach ($f in @('docs/exports/activity-demo.docx', 'docs/exports/activity-demo.pdf')) {
    $p = Join-Path $root $f
    [void]$rows.Add(('{0},{1}' -f $f, (Get-Item $p).Length))
}
$sum = 0
Get-ChildItem $demo -Filter *.md | ForEach-Object { $sum += (ReadUtf8 $_.FullName).Length }
[void]$rows.Add(('markdown_total_chars,{0}' -f $sum))
Push-Location $demo
$pages = & python -c "import fitz; d=fitz.open(r'../../docs/exports/activity-demo.pdf'); print('pdf_pages,%d' % d.page_count)" 2>&1 | Out-String
Pop-Location
[void]$rows.Add($pages.Trim())
$rows | ForEach-Object { Write-Output $_ }
SaveLog (Join-Path $logs 'counts.log') (($rows -join "`r`n") + "`r`n")

Write-Output ('全部检查通过 {0}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'))
