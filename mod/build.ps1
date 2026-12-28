# Builds Silksong100Map.dll with the .NET Framework C# compiler (no SDK needed).
param([string]$Game = "C:\Program Files (x86)\Steam\steamapps\common\Hollow Knight Silksong")
$ErrorActionPreference = "Stop"
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$m = "$Game\Hollow Knight Silksong_Data\Managed"
$out = "$PSScriptRoot\bin"; New-Item -ItemType Directory -Force $out | Out-Null
$bep = "$Game\BepInEx\core\BepInEx.dll"
if (-not (Test-Path $bep)) {
    $bep = "$out\obj\BepInEx.dll"; New-Item -ItemType Directory -Force "$out\obj" | Out-Null
    & $csc /nologo /noconfig /nostdlib /target:library /out:$bep "/r:$m\mscorlib.dll" "/r:$m\netstandard.dll" "/r:$m\UnityEngine.CoreModule.dll" "$PSScriptRoot\BepInExStub.cs"
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
}
$refs = "mscorlib","netstandard","System","System.Core","UnityEngine","UnityEngine.CoreModule","UnityEngine.InputLegacyModule","UnityEngine.IMGUIModule","UnityEngine.ImageConversionModule","UnityEngine.Physics2DModule","TeamCherry.SharedUtils","TeamCherry.Localization","Assembly-CSharp" | % { "/r:$m\$_.dll" }
& $csc /nologo /noconfig /nostdlib /optimize /target:library /out:"$out\Silksong100Map.dll" @refs "/r:$bep" "/r:$Game\BepInEx\core\0Harmony.dll" "$PSScriptRoot\Silksong100Map.cs"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
Copy-Item "$PSScriptRoot\items.tsv","$PSScriptRoot\areas.tsv","$PSScriptRoot\texts.tsv","$PSScriptRoot\graph.tsv","$PSScriptRoot\README.txt" $out
# the web's icons, for markers whose item has no sprite in the game
New-Item -ItemType Directory -Force "$out\icons" | Out-Null
Copy-Item "$PSScriptRoot\..\web\img\icons\*.png" "$out\icons" -Force
Write-Host "OK -> $out"
