param([Parameter(Mandatory)][ValidatePattern('^[\w-]+$')][string]$Song,
      [ValidateSet('check','decode','stems','pitch','score')][string]$Stage='check',
      [string]$Audio)
$ErrorActionPreference='Stop'
$lab=Join-Path (Split-Path $PSScriptRoot) 'MusicLab'
$env:MUSICLAB=$lab
$env:SONG=Join-Path $PSScriptRoot $Song
$env:FFMPEG="$lab\bin\ffmpeg.exe"
$env:TORCH_HOME="$lab\models"
$env:PYTHONPATH="$lab\lib;$lab\torch;$lab\third;$PSScriptRoot\src"
$env:PYTHONUTF8='1'
$env:OPENBLAS_NUM_THREADS='2'
$env:OMP_NUM_THREADS='4'
$py="$lab\python\bin\python.exe"
$work="$env:SONG\_work"
function Invoke-AnalysisStep {
    & $py @args
    if ($LASTEXITCODE) {throw "MusicLab step failed ($LASTEXITCODE)"}
}
switch($Stage){
    check {
        if (!(Test-Path -LiteralPath $env:FFMPEG)){throw 'Missing FFmpeg'}
        Invoke-AnalysisStep -c "import torch,demucs,scipy,numpy,onnxruntime,mido;print(torch.__version__,scipy.__version__,onnxruntime.__version__)"
        $models=@{"$lab\models\5c90dfd2-34c22ccb.th"='34c22ccb381c6f9fdbf324f04e1e2fe21aaaf293f5ded163a162697ff9a02ddd';"$lab\models\piano_crnn.onnx"='743cf9fc88d1c24e5d4cc7a47ba55abd5c52c8623274355d79a981955fbbea99'}
        foreach($path in $models.Keys){if((Get-FileHash -LiteralPath $path).Hash -ne $models[$path]){throw $path}}
        Get-FileHash -LiteralPath "$lab\lib\basic_pitch\saved_models\icassp_2022\nmp.onnx"
    }
    decode {
        $inputFile=(Get-Item -LiteralPath $Audio).FullName
        New-Item -ItemType Directory -Force $work | Out-Null
        $digest=(Get-FileHash -LiteralPath $inputFile).Hash
        if ((Test-Path "$work\source.sha256") -and (Get-Content "$work\source.sha256") -ne $digest){throw 'Choose a new song folder for a different source.'}
        & $env:FFMPEG -v error -n -i $inputFile -vn -ar 44100 -ac 2 -f f32le "$work\original.f32"
        if($LASTEXITCODE){throw 'Decode failed or existing file'}
        Set-Content "$work\source.sha256" $digest -Encoding ascii
    }
    stems {Invoke-AnalysisStep "$PSScriptRoot\src\separate.py" 0}
    pitch {
        Invoke-AnalysisStep "$PSScriptRoot\src\listen.py" bp original side clean piano
        if(Test-Path "$env:SONG\render4.py"){Invoke-AnalysisStep "$PSScriptRoot\src\listen.py" bp bass guitar}
        Invoke-AnalysisStep "$PSScriptRoot\src\listen.py" piano original original:3 clean piano
    }
    score {
        $steps=if(Test-Path "$env:SONG\render4.py"){'detail','transients','voices','render4','score4','timbre','player4','verify'}elseif(Test-Path "$env:SONG\render3.py"){'detail','transients','render3','verify'}elseif(Test-Path "$env:SONG\revision.py"){'detail','revision','verify'}else{'evidence','partials','score','export'}
        foreach($step in $steps){
            Invoke-AnalysisStep "$env:SONG\$step.py"
        }
    }
}
