<#
One command to build, test and run any work of this repository in its container image.
Run .\run.ps1 --help for the commands. The POSIX script ./run does the same on Linux, macOS and Git Bash.
Works with Windows PowerShell 5.1 and with PowerShell 7.
#>
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Continue'

$Root = $PSScriptRoot
$Prefix = 'computer-science-studies'
$LabelToolchain = 'io.github.ruanpato.computer-science-studies.toolchain'
$LabelHash = 'io.github.ruanpato.computer-science-studies.source-hash'
$LabelCache = 'io.github.ruanpato.computer-science-studies.cache'
$CacheVolumePrefix = 'computer-science-studies-cache-'
$ServiceProfiles = @('postgres', 'neo4j', 'mqtt', 'web')
$ServicesNetwork = 'computer-science-studies_services'

$Usage = @'
Usage:
  .\run.ps1 <folder> build          build the work
  .\run.ps1 <folder> test           build the work and run its tests
  .\run.ps1 <folder> run [args...]  run the program, with standard input attached
  .\run.ps1 <folder> demo           play the scripted session of the work, without input
  .\run.ps1 <folder> shell          open a shell in the image of the work
  .\run.ps1 <folder> clean          remove what the build created
  .\run.ps1 --list                  every work and its toolchain
  .\run.ps1 --all test              test every work and print a summary
  .\run.ps1 --changed test [commit] test only the works that the changes since a commit affect; without it, origin/main
  .\run.ps1 --changed list [commit] show those works, and why, without running them
  .\run.ps1 --clean-images          remove the images and dependency caches of this repository
  .\run.ps1 --stop-services         stop the services of compose.yaml, keeping their data
  .\run.ps1 --reset-services        stop the services and delete their data
  .\run.ps1 --help                  this text

Options:
  --no-color                        plain output (also NO_COLOR=1)

The engine is Docker or Podman, whichever is installed; CONTAINER_ENGINE=docker or podman chooses one.
A work is a folder with a work.toml file; docs/conventions.md describes it.
'@

# ---------------------------------------------------------------- output

$Arguments = @($args | Where-Object { $_ -ne '--no-color' })

# What was piped into this script in PowerShell; the run action gives it to the program as lines of UTF-8
# text. The automatic variable is read by name: a script that names it directly makes powershell -File read
# its own standard input as text in the code page of the console, where the program would otherwise read
# that standard input itself, byte for byte.
$PipedInput = $ExecutionContext.SessionState.PSVariable.GetValue('input')
$UseColor = -not [Console]::IsOutputRedirected -and -not $env:NO_COLOR -and -not ($args -contains '--no-color')

function Write-Message([string]$Prefix, [string]$Text, [ConsoleColor]$Color) {
    if ($UseColor) {
        $old = [Console]::ForegroundColor
        [Console]::ForegroundColor = $Color
        [Console]::Error.Write($Prefix)
        [Console]::ForegroundColor = $old
        [Console]::Error.WriteLine(' ' + $Text)
    } else {
        [Console]::Error.WriteLine($Prefix + ' ' + $Text)
    }
}
function Write-Info([string]$Text) { Write-Message '==' $Text Cyan }
function Stop-Run([string]$Text) { Write-Message 'error:' $Text Red; exit 1 }

# ---------------------------------------------------------------- host

$OnWindows = ($PSVersionTable.PSVersion.Major -lt 6) -or $IsWindows
if ($OnWindows) {
    $HostUid = '1000'; $HostGid = '1000'
} else {
    $HostUid = (& id -u); $HostGid = (& id -g)
}

$script:Engine = $null
function Find-Engine {
    if ($script:Engine) { return }
    if ($env:CONTAINER_ENGINE) {
        if (-not (Get-Command $env:CONTAINER_ENGINE -ErrorAction SilentlyContinue)) {
            Stop-Run "CONTAINER_ENGINE is '$($env:CONTAINER_ENGINE)', but no such command was found."
        }
        $script:Engine = $env:CONTAINER_ENGINE
    } elseif (Get-Command docker -ErrorAction SilentlyContinue) {
        $script:Engine = 'docker'
    } elseif (Get-Command podman -ErrorAction SilentlyContinue) {
        $script:Engine = 'podman'
    } else {
        Stop-Run 'No container engine found. Install Docker or Podman, or set CONTAINER_ENGINE.'
    }
    & $script:Engine info *> $null
    if ($LASTEXITCODE -ne 0) {
        Stop-Run "$($script:Engine) is installed but not running. Start it (Docker Desktop: open the app; Podman: podman machine start) and try again."
    }
}

# ---------------------------------------------------------------- work.toml

# Reads the string that opens at $Text[$Start]; returns the value and the index of the closing quote.
function Read-TomlString([string]$Text, [int]$Start) {
    $sb = New-Object System.Text.StringBuilder
    $i = $Start + 1
    while ($i -lt $Text.Length) {
        $c = $Text[$i]
        if ($c -eq '\') {
            $i++
            if ($i -lt $Text.Length) {
                $n = $Text[$i]
                if ($n -eq 'n') { [void]$sb.Append("`n") }
                elseif ($n -eq 't') { [void]$sb.Append("`t") }
                else { [void]$sb.Append($n) }
            }
        } elseif ($c -eq '"') {
            break
        } else {
            [void]$sb.Append($c)
        }
        $i++
    }
    return @($sb.ToString(), $i)
}

# The value of a key of a work.toml: a string, an array of strings or a bare value such as true; $null
# when the key is absent.
function Get-TomlValue([string]$File, [string]$Key) {
    foreach ($line in [IO.File]::ReadAllLines($File)) {
        if ($line -match '^\s*(#|$)') { continue }
        $eq = $line.IndexOf('=')
        if ($eq -lt 0) { continue }
        if ($line.Substring(0, $eq).Trim() -ne $Key) { continue }
        $v = $line.Substring($eq + 1).TrimStart()
        if ($v.StartsWith('"')) { return (Read-TomlString $v 0)[0] }
        if ($v.StartsWith('[')) {
            $items = @()
            $i = 1
            while ($i -lt $v.Length -and $v[$i] -ne ']') {
                if ($v[$i] -eq '"') { $r = Read-TomlString $v $i; $items += $r[0]; $i = $r[1] }
                $i++
            }
            return ,$items
        }
        return ($v -replace '\s*#.*$', '').TrimEnd()
    }
    return $null
}

# The strings of an array of a work.toml, one by one; nothing when the key is absent.
function Get-TomlList([string]$File, [string]$Key) {
    foreach ($item in (Get-TomlValue $File $Key)) { if ($item) { $item } }
}

function Get-KnownToolchains {
    $names = Get-ChildItem -LiteralPath (Join-Path $Root 'containers') -Directory |
        Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'Containerfile') } |
        ForEach-Object { $_.Name }
    return @($names | Sort-Object)
}

# Resolves a folder argument to a path relative to the repository root, and reads its work.toml.
function Read-Work([string]$Folder) {
    if (-not (Test-Path -LiteralPath $Folder -PathType Container)) { Stop-Run "No folder named '$Folder'." }
    $abs = (Resolve-Path -LiteralPath $Folder).Path.TrimEnd('\', '/')
    $rootFull = $Root.TrimEnd('\', '/')
    if ($abs -eq $rootFull) { Stop-Run 'The repository root is not a work. Name a folder with a work.toml.' }
    if (-not $abs.StartsWith($rootFull + [IO.Path]::DirectorySeparatorChar)) { Stop-Run "'$Folder' is outside this repository." }
    $script:Work = $abs.Substring($rootFull.Length + 1).Replace('\', '/')
    $script:WorkToml = Join-Path $abs 'work.toml'
    if (-not (Test-Path -LiteralPath $script:WorkToml)) {
        Stop-Run "$($script:Work) has no work.toml. A work declares its toolchain and commands there (see docs/conventions.md)."
    }
    $script:Toolchain = Get-TomlValue $script:WorkToml 'toolchain'
    if (-not $script:Toolchain) { Stop-Run "$($script:Work)/work.toml does not name a toolchain." }
    $known = @(Get-KnownToolchains) + 'host'
    if ($known -notcontains $script:Toolchain) {
        Stop-Run "$($script:Work)/work.toml names the toolchain '$($script:Toolchain)'; the known ones are: $($known -join ' ')."
    }
    $script:Network = Get-TomlValue $script:WorkToml 'network'
    $script:Services = @(Get-TomlList $script:WorkToml 'services')
    foreach ($s in $script:Services) {
        if ($ServiceProfiles -notcontains $s) {
            Stop-Run "$($script:Work)/work.toml names the service '$s'; the services of compose.yaml are: $($ServiceProfiles -join ' ')."
        }
    }
    if ($script:Services.Count -gt 0 -and $script:Network -eq 'true') {
        Stop-Run "$($script:Work) asks for both services and network = true; a work runs in one network, so choose one."
    }
}

# ---------------------------------------------------------------- services

function Invoke-Compose([string[]]$ComposeArgs) {
    & $script:Engine compose --project-directory $Root --file (Join-Path $Root 'compose.yaml') @ComposeArgs
}

function Start-Services([string[]]$Profiles) {
    Find-Engine
    & $script:Engine compose version *> $null
    if ($LASTEXITCODE -ne 0) {
        Stop-Run "$($script:Engine) has no compose command. Install Docker Compose (with Docker) or podman-compose (with Podman)."
    }
    Write-Info "Starting the services: $($Profiles -join ' ')"
    $a = @()
    foreach ($p in $Profiles) { $a += @('--profile', $p) }
    Invoke-Compose ($a + @('up', '--detach', '--wait', '--quiet-pull', '--build')) | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Stop-Run "The services ($($Profiles -join ' ')) did not start; '$($script:Engine) compose --profile <name> logs' shows why."
    }
}

function Stop-Services([bool]$DeleteData) {
    Find-Engine
    $a = @()
    foreach ($p in $ServiceProfiles) { $a += @('--profile', $p) }
    $a += 'down'
    if ($DeleteData) { $a += '--volumes' }
    Invoke-Compose $a
    $script:Status = $LASTEXITCODE
}

# ---------------------------------------------------------------- images

# The same hash as ./run: the files of the toolchain folder, outside smoke/, sorted by path and concatenated.
function Get-SourceHash([string]$Dir) {
    $base = (Resolve-Path -LiteralPath $Dir).Path.TrimEnd('\', '/')
    $files = New-Object 'System.Collections.Generic.List[object]'
    foreach ($f in Get-ChildItem -LiteralPath $base -Recurse -File -Force) {
        $rel = './' + $f.FullName.Substring($base.Length + 1).Replace('\', '/')
        if (-not $rel.StartsWith('./smoke/')) { $files.Add(@($rel, $f.FullName)) }
    }
    $files.Sort([Comparison[object]] { param($a, $b) [string]::CompareOrdinal($a[0], $b[0]) })
    $stream = New-Object System.IO.MemoryStream
    foreach ($f in $files) {
        $bytes = [IO.File]::ReadAllBytes($f[1])
        $stream.Write($bytes, 0, $bytes.Length)
    }
    $sha = [System.Security.Cryptography.SHA256]::Create()
    return (($sha.ComputeHash($stream.ToArray()) | ForEach-Object { $_.ToString('x2') }) -join '')
}

# The value of a label of a toolchain image, or '' when the image or the label does not exist. The labels
# come back as JSON: a Go template with quotes would not survive Windows PowerShell's quoting.
function Get-ImageLabel([string]$Toolchain, [string]$Name) {
    $labels = & $script:Engine image inspect --format '{{json .Config.Labels}}' "$Prefix/$Toolchain" 2> $null
    if ($LASTEXITCODE -ne 0 -or -not $labels) { return '' }
    $parsed = $labels | Out-String | ConvertFrom-Json
    if (-not $parsed) { return '' }
    $property = $parsed.PSObject.Properties[$Name]
    if ($property) { return "$($property.Value)".Trim() }
    return ''
}

function Initialize-Image([string]$Toolchain) {
    Find-Engine
    $dir = Join-Path (Join-Path $Root 'containers') $Toolchain
    $want = Get-SourceHash $dir
    $have = Get-ImageLabel $Toolchain $LabelHash
    if ($have -eq $want) { return }
    if ($have -eq '') { Write-Info "Building the $Toolchain image (first use; this takes a while)" }
    else { Write-Info "Rebuilding the $Toolchain image (its files changed)" }
    & $script:Engine build --quiet --label "$LabelHash=$want" --build-arg "USER_UID=$HostUid" --build-arg "USER_GID=$HostGid" `
        --tag "$Prefix/$Toolchain" --file (Join-Path $dir 'Containerfile') $dir | Out-Null
    if ($LASTEXITCODE -ne 0) { Stop-Run "The $Toolchain image did not build; the output above says why." }
}

# ---------------------------------------------------------------- running a command

function ConvertTo-ShellArguments([string[]]$Values) {
    $quoted = foreach ($v in $Values) { " '" + $v.Replace("'", "'\''") + "'" }
    return ($quoted -join '')
}

# The piped input, from the item that Invoke-InWork already read, as UTF-8 text with one LF after each item,
# encoded in base64. Text that Windows PowerShell 5.1 pipes to a program ends each line with CR LF, starts
# with a byte order mark when the console reads UTF-8, and has '?' for a character its encoding lacks.
# Base64 is ASCII, so it arrives intact, and base64 -d -i where the command runs skips the line ends and the
# byte order mark.
function Get-PipedInputBase64 {
    $text = New-Object System.Text.StringBuilder
    [void]$text.Append([string]$PipedInput.Current).Append("`n")
    while ($PipedInput.MoveNext()) { [void]$text.Append([string]$PipedInput.Current).Append("`n") }
    return [Convert]::ToBase64String((New-Object System.Text.UTF8Encoding $false).GetBytes($text.ToString()))
}

# Runs a shell command in the work folder, in the image of its toolchain (or on the host for "host"), and
# sets $script:Status. The command travels in the WORK_COMMAND variable; nothing else from the host
# environment does. Passing it in a variable keeps Windows PowerShell from changing its quotes.
# In the stdin mode, piped input goes to the standard input of the command, decoded from base64 where the
# command runs; without piped input, the command reads the standard input of this script.
function Invoke-InWork([string]$Mode, [string]$Command) {
    $env:WORK_COMMAND = $Command
    $entry = 'IFS=; set -f; eval $WORK_COMMAND'
    $piped = ($Mode -eq 'stdin') -and ($null -ne $PipedInput) -and $PipedInput.MoveNext()
    if ($piped) {
        $encoded = Get-PipedInputBase64
        $entry = 'IFS=; set -f; base64 -d -i | { eval $WORK_COMMAND; }'
    }
    if ($script:Toolchain -eq 'host') {
        $sh = Get-Command sh -ErrorAction SilentlyContinue
        if (-not $sh) { Stop-Run "$($script:Work) runs on the host and needs a POSIX shell (sh) on the PATH, such as the one of Git for Windows." }
        Push-Location -LiteralPath (Join-Path $Root $script:Work)
        try {
            if ($piped) { $encoded | & $sh.Source -c $entry } else { & $sh.Source -c $entry }
            $script:Status = $LASTEXITCODE
        } finally { Pop-Location }
        return
    }
    Initialize-Image $script:Toolchain
    if ($script:Services.Count -gt 0) { Start-Services $script:Services }
    $a = @('run', '--rm', '--volume', "${Root}:/work", '--workdir', "/work/$($script:Work)", '--env', 'WORK_COMMAND')
    # An image that keeps downloaded dependencies names the folder in a label; a named volume holds it.
    $cache = Get-ImageLabel $script:Toolchain $LabelCache
    if ($cache -and $cache.StartsWith('/')) { $a += @('--volume', "$CacheVolumePrefix$($script:Toolchain):$cache") }
    # A work with services joins their network, which has no internet access; any other work has no network
    # unless it asks for one.
    if ($script:Services.Count -gt 0) { $a += @('--network', $ServicesNetwork) }
    elseif ($script:Network -ne 'true') { $a += @('--network', 'none') }
    if ($script:Engine -eq 'podman') { $a += '--userns=keep-id' }
    if (-not $UseColor) { $a += @('--env', 'NO_COLOR=1') }
    if ($Mode -eq 'stdin') {
        if (-not $piped -and -not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected) { $a += @('-it', '--env', 'TERM') }
        else { $a += '-i' }
    } elseif ($Mode -eq 'tty') {
        $a += @('-it', '--env', 'TERM')
    }
    $a += @("$Prefix/$($script:Toolchain)", 'sh', '-c', $entry)
    if ($piped) { $encoded | & $script:Engine @a } else { & $script:Engine @a }
    $script:Status = $LASTEXITCODE
}

# Runs one action of the loaded work and sets $script:Status.
function Invoke-Action([string]$Action, [string[]]$Rest) {
    $script:Status = 0
    if ($Action -eq 'shell') {
        if ($script:Toolchain -eq 'host') { Stop-Run "$($script:Work) runs on the host; there is no image to open." }
        Invoke-InWork 'tty' 'exec bash'
        return
    }
    if (@('build', 'test', 'run', 'demo', 'clean') -notcontains $Action) { Stop-Run "Unknown command '$Action'. Run .\run.ps1 --help." }
    $command = Get-TomlValue $script:WorkToml $Action
    $build = Get-TomlValue $script:WorkToml 'build'
    switch ($Action) {
        'clean' {
            if (-not $command) { Write-Info "$($script:Work) declares no clean command; nothing to do."; return }
            Invoke-InWork 'batch' $command
        }
        'test' {
            if (-not $command) { Stop-Run "$($script:Work) declares no test command in its work.toml." }
            if ($build) {
                Write-Info "$($script:Work): build"
                Invoke-InWork 'batch' $build
                if ($script:Status -ne 0) { return }
            }
            Write-Info "$($script:Work): test"
            Invoke-InWork 'batch' $command
        }
        'demo' {
            if (-not $command) { Stop-Run "$($script:Work) declares no demo command in its work.toml." }
            if ($build) { Invoke-InWork 'batch' $build | Out-Null; if ($script:Status -ne 0) { return } }
            Invoke-InWork 'batch' $command
        }
        'build' {
            if (-not $command) { Write-Info "$($script:Work) declares no build command; nothing to build."; return }
            Invoke-InWork 'batch' $command
        }
        'run' {
            if (-not $command) { Stop-Run "$($script:Work) declares no run command in its work.toml." }
            if ($build) { Invoke-InWork 'batch' $build | Out-Null; if ($script:Status -ne 0) { return } }
            Invoke-InWork 'stdin' ($command + (ConvertTo-ShellArguments $Rest))
        }
    }
}

# ---------------------------------------------------------------- whole repository

function Get-Works {
    $rootFull = $Root.TrimEnd('\', '/')
    $works = foreach ($f in Get-ChildItem -LiteralPath $rootFull -Recurse -File -Force -Filter 'work.toml') {
        $rel = $f.DirectoryName.Substring($rootFull.Length).TrimStart('\', '/').Replace('\', '/')
        if ($rel -match '(^|/)(\.git|node_modules)(/|$)') { continue }
        $rel
    }
    $list = New-Object 'System.Collections.Generic.List[string]'
    foreach ($w in $works) { $list.Add($w) }
    $list.Sort([StringComparer]::Ordinal)
    return ,$list.ToArray()
}

function Show-List {
    $works = Get-Works
    if ($works.Count -eq 0) { 'No work has a work.toml yet.'; return }
    '{0,-60} {1}' -f 'WORK', 'TOOLCHAIN'
    foreach ($w in $works) {
        $tc = Get-TomlValue (Join-Path (Join-Path $Root $w) 'work.toml') 'toolchain'
        if (-not $tc) { $tc = '?' }
        '{0,-60} {1}' -f $w, $tc
    }
}

$PowerShellExe = (Get-Process -Id $PID).Path

function Invoke-All([string]$Action) {
    if ($Action -ne 'test') { Stop-Run "Only '.\run.ps1 --all test' is supported." }
    $works = Get-Works
    if ($works.Count -eq 0) { 'No work has a work.toml yet.'; return }
    Test-Works $works
}

function Test-Works([string[]]$Works) {
    $results = @()
    $failed = 0
    foreach ($w in $Works) {
        $start = Get-Date
        # Each work runs in its own PowerShell process, so that a work which stops early leaves the others running.
        & $PowerShellExe -NoProfile -ExecutionPolicy Bypass -File $PSCommandPath (Join-Path $Root $w) test
        $code = $LASTEXITCODE
        $secs = [int]((Get-Date) - $start).TotalSeconds
        if ($code -eq 0) { $results += , @($w, 'ok', $secs) } else { $results += , @($w, 'FAILED', $secs); $failed++ }
    }
    ''
    '{0,-60} {1,-8} {2}' -f 'WORK', 'RESULT', 'SECONDS'
    foreach ($r in $results) {
        $line = '{0,-60} {1,-8} {2}' -f $r[0], $r[1], $r[2]
        if ($UseColor) {
            if ($r[1] -eq 'ok') { Write-Host $line -ForegroundColor Green } else { Write-Host $line -ForegroundColor Red }
        } else { $line }
    }
    ''
    if ($failed -eq 0) { "$($results.Count) works, all passed." }
    else { "$($results.Count) works, $failed failed."; $script:Status = 1 }
}

# The works that a list of changed files reaches, in the order of Get-Works, each with the reason: a file of its folder,
# a path that it uses (and what the works there use), its image, one of its services, or a file that every work
# depends on. It does what affected_works of ./run does.
function Test-Inside([string]$Path, [string]$Folder) {
    return ($Path -ceq $Folder) -or $Path.StartsWith($Folder + '/', [StringComparison]::Ordinal)
}

function Get-AffectedWorks([string[]]$Works, [string[]]$Files) {
    $info = @{}
    foreach ($w in $Works) {
        $toml = Join-Path (Join-Path $Root $w) 'work.toml'
        $uses = New-Object 'System.Collections.Generic.List[string]'
        foreach ($u in @(Get-TomlList $toml 'uses')) { $uses.Add($u) }
        $info[$w] = @{
            Image = [string](Get-TomlValue $toml 'toolchain')
            Services = @(Get-TomlList $toml 'services')
            Uses = $uses
            Joined = @{}
        }
    }
    # The paths that a work uses grow with those of the works that they are in, or that are in them.
    $using = @($Works | Where-Object { $info[$_].Uses.Count -gt 0 })
    do {
        $grown = $false
        foreach ($w in $using) {
            foreach ($path in $info[$w].Uses.ToArray()) {
                foreach ($other in $using) {
                    if ($other -ceq $w -or $info[$w].Joined.ContainsKey($other)) { continue }
                    if ((Test-Inside $path $other) -or (Test-Inside $other $path)) {
                        $info[$w].Uses.AddRange($info[$other].Uses.ToArray())
                        $info[$w].Joined[$other] = $true
                        $grown = $true
                    }
                }
            }
        }
    } while ($grown)
    foreach ($w in $Works) {
        $reason = ''
        foreach ($f in $Files) {
            $part = $f.Split('/')
            if (@('run', 'run.ps1', '.clang-format', '.editorconfig') -ccontains $f) { $reason = $f }
            elseif (Test-Inside $f $w) { $reason = $f }
            elseif ($f -ceq 'compose.yaml' -and $info[$w].Services.Count -gt 0) { $reason = $f }
            elseif ($part.Count -gt 2 -and $part[0] -ceq 'containers' -and $part[2] -cne 'smoke' -and
                ($part[1] -ceq $info[$w].Image -or $info[$w].Services -ccontains $part[1])) { $reason = $f }
            else { foreach ($u in $info[$w].Uses) { if (Test-Inside $f $u) { $reason = "uses $f"; break } } }
            if ($reason) { break }
        }
        if ($reason) { , @($w, $reason) }
    }
}

function Invoke-Changed([string]$Action, [string]$Base) {
    if (@('test', 'list') -notcontains $Action) { Stop-Run "Only '.\run.ps1 --changed test' and '.\run.ps1 --changed list' are supported." }
    if (-not $Base) { $Base = 'origin/main' }
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Stop-Run '--changed needs Git on the PATH.' }
    Push-Location -LiteralPath $Root
    try {
        & git rev-parse --git-dir *> $null
        if ($LASTEXITCODE -ne 0) { Stop-Run '--changed needs a clone of the repository: this folder is not one.' }
        $from = & git merge-base $Base HEAD 2> $null
        if ($LASTEXITCODE -ne 0 -or -not $from) {
            Stop-Run "No commit named '$Base' that this branch started from. Name another: .\run.ps1 --changed $Action <commit>."
        }
        # The files that differ between that commit and the working tree, and the new files that Git does not ignore.
        $files = @(& git -c core.quotepath=off diff --name-only --no-renames $from)
        if ($LASTEXITCODE -ne 0) { Stop-Run 'Git could not list the files that changed.' }
        $files += @(& git -c core.quotepath=off ls-files --others --exclude-standard)
        if ($LASTEXITCODE -ne 0) { Stop-Run 'Git could not list the files that changed.' }
    } finally { Pop-Location }
    $works = Get-Works
    $found = @(Get-AffectedWorks $works $files)
    if ($found.Count -eq 0) { "No work is affected by what changed since $Base."; return }
    Write-Info "$($found.Count) of $($works.Count) works affected by what changed since $Base"
    if ($Action -eq 'list') {
        '{0,-60} {1}' -f 'WORK', 'BECAUSE OF'
        foreach ($one in $found) { '{0,-60} {1}' -f $one[0], $one[1] }
        return
    }
    Test-Works @($found | ForEach-Object { $_[0] })
}

function Remove-Images {
    Find-Engine
    $images = @(& $script:Engine image ls --quiet --filter "label=$LabelToolchain")
    if ($images.Count -eq 0 -or -not $images[0]) { 'No image of this repository to remove.' }
    else {
        & $script:Engine image rm @images
        $script:Status = $LASTEXITCODE
        if ($script:Status -ne 0) { return }
    }
    $volumes = @(& $script:Engine volume ls --quiet --filter "name=$CacheVolumePrefix")
    if ($volumes.Count -eq 0 -or -not $volumes[0]) { 'No dependency cache of this repository to remove.'; return }
    & $script:Engine volume rm @volumes
    $script:Status = $LASTEXITCODE
}

# ---------------------------------------------------------------- main

$script:Status = 0
$first = if ($Arguments.Count -gt 0) { $Arguments[0] } else { '' }
switch -Regex ($first) {
    '^(|-h|--help|help)$' { $Usage; break }
    '^--list$' { Show-List; break }
    '^--all$' { Invoke-All $(if ($Arguments.Count -gt 1) { $Arguments[1] } else { '' }); break }
    '^--changed$' {
        $action = if ($Arguments.Count -gt 1) { $Arguments[1] } else { '' }
        $base = if ($Arguments.Count -gt 2) { $Arguments[2] } else { '' }
        Invoke-Changed $action $base
        break
    }
    '^--clean-images$' { Remove-Images; break }
    '^--stop-services$' { Stop-Services $false; break }
    '^--reset-services$' { Stop-Services $true; break }
    '^-' { Stop-Run "Unknown option '$first'. Run .\run.ps1 --help." }
    default {
        if ($Arguments.Count -lt 2) { Stop-Run 'Name a command after the folder: build, test, run, demo, shell or clean.' }
        Read-Work $Arguments[0]
        $rest = @()
        if ($Arguments.Count -gt 2) { $rest = $Arguments[2..($Arguments.Count - 1)] }
        Invoke-Action $Arguments[1] $rest
    }
}
exit $script:Status
