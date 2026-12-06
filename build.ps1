#requires -version 5
<#
Rebuilds the Simplified Chinese (zh-CN) language pack for
The Legend of Zelda: The Wind Waker HD (USA, 0005000010143500).

Outputs three packages under out\:
  1. ZLD-TWW-HD-zhCN-<Version>.zip             (Wii U / Loadiine / extracted game overlay)
  2. TWWHD_zhCN_CemuGraphicPack-<Version>.zip  (Cemu Graphic Pack)
  3. TWWHD_zhCN_SwitchWakerHD-<Version>.wwhdmod (SwitchWakerHD / ZeldaWWHDRecomp content mod)

Prerequisites:
  - Python 3.11+ venv at .venv with pillow, numpy, libyaz0, zstandard, texture2ddecoder
  - Upstream v1.0.2 language pack extracted to work\pack102\release\
  - Retail USA English pack unpacked to work\tree_en\ (via tools\extract_wua_packs.py + tools\expand_tree.py)
#>
param(
    [string]$Upstream = "work\pack102\release",
    [string]$Ttf = "C:\Windows\Fonts\NotoSansSC-VF.ttf",
    [string]$Version = "v1.1.0"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$py = ".\.venv\Scripts\python.exe"

$srcPack = "$Upstream\content\Common\Pack\permanent_2d_UsEnglish.pack"
$srcTitle = "$Upstream\content\Common\Layout\Title_00.szs"
foreach ($f in $py, $srcPack, $srcTitle, $Ttf) {
    if (-not (Test-Path $f)) { throw "missing required input: $f" }
}

$outPack = "out\release\content\Common\Pack\permanent_2d_UsEnglish.pack"
$outTitle = "out\release\content\Common\Layout\Title_00.szs"
$origFonts = "work\tree_v102\permanent_2d_UsEnglish"
New-Item -ItemType Directory -Force out, work\out_font, (Split-Path $outPack), (Split-Path $outTitle) | Out-Null

function Step($n, $msg) { Write-Host "`n=== [$n] $msg" -ForegroundColor Cyan }

Step 1 "unpack v1.0.2 baseline pack"
if (-not (Test-Path "$origFonts\CKingMsg_bffnt.szs\CKingMsg.bffnt")) {
    & $py tools\expand_tree.py $srcPack work\tree_v102 out\inventory_v102.txt
    if ($LASTEXITCODE -ne 0) { throw "expand_tree failed" }
}

Step 2 "copy MSBT tree and apply all 4 zh-CN correction passes"
& $py -c "import os, shutil; shutil.rmtree('work/tree_final', ignore_errors=True); [shutil.copy2(os.path.join(r,f), os.path.join('work/tree_final', os.path.relpath(r,'work/tree_v102'), f)) for r,_,fs in os.walk('work/tree_v102') for f in fs if f.endswith('.msbt') and (os.makedirs(os.path.join('work/tree_final', os.path.relpath(r,'work/tree_v102')), exist_ok=True) or True)]"
foreach ($pass in "text\pass1_technical.json", "text\pass2_terminology.json", "text\pass3_semantic_polish.json", "text\pass4_consistency.json") {
    & $py tools\apply_overrides.py work\tree_final $pass
    if ($LASTEXITCODE -ne 0) { throw "$pass failed to apply cleanly" }
}

Step 3 "run bilingual alignment, Simplified Chinese QA, and MSBT round-trip validation"
& $py tools\align_en.py work\tree_en work\tree_final --tsv out\bilingual.tsv --flagged out\review_flagged.txt --glossary out\glossary.txt
if ($LASTEXITCODE -ne 0) { throw "align_en failed" }
& $py tools\qa_align.py out\bilingual.tsv out\qa_report.txt
if ($LASTEXITCODE -ne 0) { throw "blocking QA checks failed" }
& $py tools\validate_msbt.py work\tree_final
if ($LASTEXITCODE -ne 0) { throw "MSBT structural validation failed" }

Step 4 "build enlarged (~1.2x, size=43) NotoSansSC-VF (weight 500) fonts and verify glyphs"
& $py tools\menu_chars.py "$origFonts\CKingMain_bffnt.szs\CKingMain.bffnt" work\tree_v102 work\tree_final out\menu_chars.txt
if ($LASTEXITCODE -ne 0) { throw "menu_chars failed" }
& $py tools\build_font.py "$origFonts\CKingMsg_bffnt.szs\CKingMsg.bffnt" work\out_font\CKingMsg_appended.bffnt --text-root work\tree_final --ttf $Ttf --variation 500 --report out\font_build_msg.json
if ($LASTEXITCODE -ne 0) { throw "CKingMsg append failed" }
& $py tools\redraw_han_font.py work\out_font\CKingMsg_appended.bffnt work\out_font\CKingMsg.bffnt --text-root work\tree_final --ttf $Ttf --variation 500 --size 43 --dx 0 --dy 2 --outline 2 --blur 0.5 --report out\font_redraw_msg.json
if ($LASTEXITCODE -ne 0) { throw "CKingMsg redraw failed" }
Remove-Item work\out_font\CKingMsg_appended.bffnt -Force
foreach ($f in "CKingMain", "CKingMainL") {
    & $py tools\build_font.py "$origFonts\${f}_bffnt.szs\$f.bffnt" "work\out_font\${f}_s1.bffnt" --chars-file out\menu_chars.txt --ttf $Ttf --variation 500 --report "out\font_build_$f.json"
    if ($LASTEXITCODE -ne 0) { throw "$f font build failed" }
    & $py tools\menu_chars.py "work\out_font\${f}_s1.bffnt" work\tree_v102 work\tree_final out\menu_chars_topup.txt
    if ((Get-Item out\menu_chars_topup.txt).Length -gt 0) {
        & $py tools\build_font.py "work\out_font\${f}_s1.bffnt" "work\out_font\${f}_s2.bffnt" --chars-file out\menu_chars_topup.txt --ttf $Ttf --variation 500 --report "out\font_build_${f}_topup.json"
        if ($LASTEXITCODE -ne 0) { throw "$f topup failed" }
    } else {
        Copy-Item "work\out_font\${f}_s1.bffnt" "work\out_font\${f}_s2.bffnt" -Force
    }
    & $py -c "import sys; sys.path.insert(0,'tools'); import bffnt; f=bffnt.parse(open('work/out_font/${f}_s2.bffnt','rb').read()); open('work/out_font/${f}_han.txt','w',encoding='utf-8').write(''.join(chr(c) for c in sorted(f.charmap) if 0x3400<=c<=0x9FFF or 0xF900<=c<=0xFAFF))"
    & $py tools\redraw_han_font.py "work\out_font\${f}_s2.bffnt" "work\out_font\$f.bffnt" --chars-file "work\out_font\${f}_han.txt" --ttf $Ttf --variation 500 --size 43 --dx 0 --dy 2 --outline 2 --blur 0.5 --report "out\font_redraw_$f.json"
    if ($LASTEXITCODE -ne 0) { throw "$f redraw failed" }
    Remove-Item "work\out_font\${f}_s1.bffnt", "work\out_font\${f}_s2.bffnt", "work\out_font\${f}_han.txt" -Force
}

Step 5 "repack permanent_2d_UsEnglish.pack and copy v1.0.2 Title_00.szs"
& $py tools\repack.py $srcPack $outPack --msbt-root work\tree_final --font-dir work\out_font
if ($LASTEXITCODE -ne 0) { throw "repack failed" }
Copy-Item $srcTitle $outTitle -Force

Step 6 "verify rebuilt language pack"
& $py tools\verify_release.py $outPack out\verify_release.txt
if ($LASTEXITCODE -ne 0) { throw "verify_release failed" }

Step 7 "package Wii U loose files, Cemu Graphic Pack, and SwitchWakerHD .wwhdmod"
Copy-Item release-README.txt out\release\README.txt -Force
$looseZip = "out\ZLD-TWW-HD-zhCN-$Version.zip"
Remove-Item $looseZip -ErrorAction SilentlyContinue
Compress-Archive -Path out\release\* -DestinationPath $looseZip -CompressionLevel Optimal

$gp = "out\cemu\TWWHD_zhCN"
Remove-Item -Recurse -Force $gp -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $gp | Out-Null
Copy-Item cemu-rules.txt "$gp\rules.txt"
Copy-Item release-README.txt "$gp\README.txt"
Copy-Item -Recurse out\release\content "$gp\content"
$gpZip = "out\TWWHD_zhCN_CemuGraphicPack-$Version.zip"
Remove-Item $gpZip -ErrorAction SilentlyContinue
Compress-Archive -Path $gp -DestinationPath $gpZip -CompressionLevel Optimal

$sw = "out\switchwakerhd_stage"
Remove-Item -Recurse -Force $sw -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $sw | Out-Null
Copy-Item switchwakerhd-manifest.json "$sw\manifest.json"
Copy-Item release-README.txt "$sw\README.txt"
Copy-Item -Recurse out\release\content "$sw\content"
$swZip = "out\TWWHD_zhCN_SwitchWakerHD-$Version.zip"
$swMod = "out\TWWHD_zhCN_SwitchWakerHD-$Version.wwhdmod"
Remove-Item $swZip, $swMod -ErrorAction SilentlyContinue
Compress-Archive -Path "$sw\*" -DestinationPath $swZip -CompressionLevel Optimal
Move-Item $swZip $swMod -Force

Write-Host "`nDone!" -ForegroundColor Green
Write-Host "  Wii U loose files : $looseZip"
Write-Host "  Cemu graphic pack : $gpZip"
Write-Host "  SwitchWakerHD mod : $swMod"
