# Programme la publication automatique des notes, chaque jour à l'heure choisie.
# La tâche lance « python scripts/notes.py publier --push » : elle ne commite que
# les notes nouvelles ou modifiées qui passent la vérification. Un jour sans note
# ne produit aucun commit.
#
# Installer :   .\scripts\planifier.ps1 -Heure 19:00
# Jours choisis : .\scripts\planifier.ps1 -Jours Monday,Wednesday,Friday
# Retirer :     .\scripts\planifier.ps1 -Retirer

param(
    [string]$Heure = "19:00",
    [string[]]$Jours = @("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"),
    [switch]$Retirer
)

$nom = "data-notes - publication"

if ($Retirer) {
    Unregister-ScheduledTask -TaskName $nom -Confirm:$false
    Write-Host "Tâche « $nom » retirée."
    return
}

$depot = Split-Path -Parent $PSScriptRoot
$python = (Get-Command python -ErrorAction Stop).Source
$journal = Join-Path $depot "publication.log"

$action = New-ScheduledTaskAction -Execute "powershell.exe" `
    -Argument "-NoProfile -WindowStyle Hidden -Command `"& '$python' scripts/notes.py publier --push *>> '$journal'`"" `
    -WorkingDirectory $depot
$declencheur = New-ScheduledTaskTrigger -Weekly -DaysOfWeek $Jours -At $Heure
$reglages = New-ScheduledTaskSettingsSet -StartWhenAvailable -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $nom -Action $action -Trigger $declencheur `
    -Settings $reglages -Description "Publie les notes data-notes valides sur GitHub" -Force | Out-Null

Write-Host "Tâche « $nom » programmée ($($Jours -join ', ')) à $Heure. Journal : publication.log"
