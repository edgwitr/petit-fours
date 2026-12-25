local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local ok,path=r.GetUserFileNameForRead('','Pantry • Choose a sampler, Baked Alaska or rack preset library','rpl')
if not ok then return end
local choice=r.ShowMessageBox('Yes: Extract samples into Pantry\nNo: Embed Pantry samples for sharing','Pantry',3)
if choice~=6 and choice~=7 then return end
local success,result=pcall(dofile(dir..'pantry.lua').bank,path,choice==7)
local help=choice==6 and 'Import this file via + → Import preset library' or 'Portable library'
r.ShowMessageBox(success and help..'\n'..result or tostring(result),'Pantry',0)
