param([switch]$SkipRender)
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$name='RedPitaya_65-16_Clock_DIO_Breakout'   # file names; independent of the checkout folder name
$tools=Join-Path $root 'tools'
$bin=if ($env:KICAD_BIN) { $env:KICAD_BIN } else { Join-Path $env:LOCALAPPDATA 'Programs/KiCad/10.0/bin' }
$cli=Join-Path $bin 'kicad-cli.exe'
$python=Join-Path $bin 'python.exe'
$hw=Join-Path $root 'hardware'
$pcb=Join-Path $hw "$name.kicad_pcb"
$sch=Join-Path $hw "$name.kicad_sch"
$fab=Join-Path $root 'fab'
$docs=Join-Path $root 'docs'
function Run-Checked([string]$exe,[string[]]$arguments) {
    & $exe @arguments
    if ($LASTEXITCODE -ne 0) { throw "Failed ($LASTEXITCODE): $exe $arguments" }
}
New-Item -ItemType Directory -Force -Path $fab,$docs,(Join-Path $docs 'img') | Out-Null

# scripts/ is the source of truth: regenerate the native KiCad files from it.
Run-Checked $python @((Join-Path $root 'scripts/gen_footprints.py'))
Run-Checked $python @((Join-Path $root 'scripts/symbols.py'),(Join-Path $hw 'RPBNC.kicad_sym'))
Run-Checked $python @((Join-Path $root 'scripts/gen_schematic.py'),$sch)
Run-Checked $python @((Join-Path $root 'scripts/gen_pcb.py'),$pcb)

& (Join-Path $tools 'kicad/validate.ps1') -Project $root -Name $name
Run-Checked $python @((Join-Path $root 'scripts/check_design.py'))

# JLCPCB assembles every SMT part, the 2x13 sockets (bottom side), the 2x3/1x2
# headers and the fan connector. The seven BNCs are hand-fitted through the front
# panel (design.HAND_FIT); the three jumper shunts are loose parts.
$hand=(& $python -c "import sys; sys.path.insert(0, r'$root/scripts'); import design; print(','.join(design.HAND_FIT))").Trim()
$geometry=Join-Path $docs 'board_geometry.json'
Run-Checked $python @((Join-Path $tools 'kicad/export_board.py'),$pcb,$fab,$geometry,'--group-bom','--hand-fit',$hand)
Run-Checked $python @((Join-Path $root 'scripts/check_cpl.py'))
Run-Checked $python @((Join-Path $tools 'jlcpcb/audit_bom.py'),$geometry,(Join-Path $fab 'BOM_jlcpcb.csv'),(Join-Path $fab 'CPL_jlcpcb.csv'),(Join-Path $fab 'hand_fit.csv'),(Join-Path $fab 'assembly_audit.json'))

if ($SkipRender) {
    & (Join-Path $tools 'kicad/export_release.ps1') -Project $root -Name $name -SkipRender
} else {
    & (Join-Path $tools 'kicad/export_release.ps1') -Project $root -Name $name
}
Write-Output 'Build complete: generated KiCad sources, ERC/DRC, design assertions, BOM/CPL audit, verified fabrication release.'
