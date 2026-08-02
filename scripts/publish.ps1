param(
    [string]$Owner = "NicoNavea",
    [string]$RepoName = "pdf-signature-imposer",
    [ValidateSet("public", "private", "internal")]
    [string]$Visibility = "public"
)

$ErrorActionPreference = "Stop"

gh auth status

$repo = "$Owner/$RepoName"
$visibilityFlag = "--$Visibility"

gh repo create $repo $visibilityFlag --source . --remote origin --push

Write-Host "Published https://github.com/$repo"
