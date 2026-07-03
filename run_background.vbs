' Apple Music → Clawd bridge — silent background launcher
' Double-click this .vbs file to start the bridge without a console window.
' Or place a shortcut in shell:startup to auto-start with Windows.

Set WshShell = CreateObject("Wscript.Shell")

' Resolve paths relative to this script's directory
scriptDir = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
pythonExe = "pythonw"
monitorScript = scriptDir & "\music_monitor.py"

' Run with pythonw (no console window), hidden
WshShell.Run """" & pythonExe & """ """ & monitorScript & """", 0, False
