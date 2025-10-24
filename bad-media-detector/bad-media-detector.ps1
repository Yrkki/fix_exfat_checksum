# --- Config ---
$exclude = "*\Android\*"
# $root    = "N:\Samsung A54\Recovered\Root"
# # $root = "N:\Samsung A54\Recovered\Root\Auto"
# # $root = "N:\Samsung A54\Recovered\Root\Download"
# # $root = "N:\Samsung A54\Recovered\Root\Dropbox"
# # $root = "N:\Samsung A54\Recovered\Root\Pictures\Moved pics\Camera pics\c Note 3 pics"
# # $root = "N:\Samsung A54\Recovered\Root\Pictures\Moved pics\Camera pics\c Note 3 s pics"
$root    = "N:\"
# # # $root = "N:\Samsung A54\Recovered\Root\DCIM\Stamps"
$root = "N:\Jorich"
$root = "N:\Po"
$root = "N:\Samsung A54"
# # $root = "N:\Samsung A54\Recovered\Root\Pictures\Messenger sent pics"
# # $root = "N:\Samsung A54\Sandisk 512GB\DMDE image recovered\`$Volume 01 - ExFAT 0\`$Root\Android\data"
# # $root = "N:\Samsung A54\Sandisk 512GB\DMDE image recovered\`$Volume 01 - ExFAT 0\`$Root\Auto"
# # $root = "N:\Samsung A54\Sandisk 512GB\DMDE image recovered\`$Volume 01 - ExFAT 0\`$Root\Download"
# # $root = "N:\Samsung A54\Sandisk 512GB\DMDE image recovered\`$Volume 01 - ExFAT 0\`$Root\Dropbox"
# # $root = "N:\Samsung A54\Sandisk 512GB\DMDE image recovered\`$Volume 01 - ExFAT 0\`$Root\Pictures\Moved pics\Camera pics\c Note 3 pics"
# # $root = "N:\Samsung A54\Sandisk 512GB\DMDE image recovered\`$Volume 01 - ExFAT 0\`$Root\Pictures\Moved pics\Camera pics\c Note 3 s pics"
# $root = "N:\Tinky-Winky"
# # $root = "N:\Tinky-Winky\Archive\Users\Jorich\My Pictures\WinDVD Capture"
# # $root = "N:\Tinky-Winky\Archive\Users\Jorich\My Documents\Trillian backups\VistaRTM Desktop\Trillian\users\default\cache"
# # # $root = "N:\Tinky-Winky Raw"
# # # $root = "N:\TW Tinky-Winky Win7"
# # # $root = "N:\TW Tinky-Winky Win10"
# # # $root = "N:\TWN Winnie the Pooh"

# Sanitize function: replace invalid filename characters with "_"
function Get-SafeFileName([string]$Path) {
    $invalid = [System.IO.Path]::GetInvalidFileNameChars()
    $safe = $Path -replace ("[" + [Regex]::Escape(($invalid -join "")) + "]"), "_"
    return $safe
}

# Convert root path to safe filename
$logName = Get-SafeFileName ($root -replace "[:\\]", "_") + "_bad_media.log"

# Put log file somewhere (example: same drive under C:\Logs\)
$logDir = ".\reports"
# if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir | Out-Null }

$logFile = Join-Path $logDir $logName

$root | Out-String -Stream | Tee-Object -FilePath $logFile

# Common media extensions
$imageExt = @(".jpg",".jpeg",".png",".gif",".bmp",".tif",".tiff",".webp",".heic",".avif",".dng",".cr2",".nef",".arw",".raf")
$videoExt = @(".mp4",".mkv",".avi",".mov",".wmv",".flv",".webm",".mpg",".mpeg",".3gp",".m4v")

# Win32 API for "Size on disk"
Add-Type -MemberDefinition @"
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Auto)]
    public static extern uint GetCompressedFileSize(string lpFileName, out uint lpFileSizeHigh);
"@ -Name "Kernel32" -Namespace "Win32"

function Get-SizeOnDisk {
    param([string]$Path)
    $high = 0
    $low = [Win32.Kernel32]::GetCompressedFileSize($Path, [ref]$high)
    if ($low -eq 0xFFFFFFFF -and ([System.Runtime.InteropServices.Marshal]::GetLastWin32Error() -ne 0)) {
        return $null
    }
    return ([int64]$high -shl 32) -bor $low
}

# Collect broken files
$badFiles = Get-ChildItem -Path $root -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object {
        (-not ($_.FullName -like "$exclude")) -and
        ($imageExt -contains $_.Extension.ToLower() -or $videoExt -contains $_.Extension.ToLower())
    } |
    ForEach-Object {
        $file    = $_.FullName
        $isVideo = $videoExt -contains $_.Extension.ToLower()
        $target  = if ($isVideo) { $file + "[0]" } else { $file }

        # Run ImageMagick quietly
        # & magick identify -quiet $target
        & magick identify -quiet $target *> $null
        $code = $LASTEXITCODE

        $size            = $_.Length
        $sizeOnDisk      = Get-SizeOnDisk $file
        if ($code -ne 0) {
            [PSCustomObject]@{
                FullName        = $file
                Type            = if ($isVideo) { "video" } else { "image" }
                Size            = $size
                SizeOnDisk      = $sizeOnDisk
                SizeDifference  = $size - $sizeOnDisk
                ExitCode        = $code
            }
        }
    }

# Display in table
$badFiles | Format-Table -AutoSize | Out-String -Stream | Tee-Object -FilePath $logFile -Append
