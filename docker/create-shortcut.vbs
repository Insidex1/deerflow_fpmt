' 创建桌面快捷方式
Set oWS = WScript.CreateObject("WScript.Shell")
sLinkFile = oWS.SpecialFolders("Desktop") & "\DeerFlow.lnk"
Set oLink = oWS.CreateShortcut(sLinkFile)
oLink.TargetPath = oWS.SpecialFolders("Desktop") & "\DeerFlow.exe"
oLink.WorkingDirectory = "E:\DeerFlow"
oLink.Description = "DeerFlow Docker 一键启动器"
oLink.WindowStyle = 1
oLink.Save
WScript.Echo "快捷方式已创建: " & sLinkFile