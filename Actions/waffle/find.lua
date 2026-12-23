-- Stay inside the dock so the audio queue keeps running while typing.
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local compile=dofile(dir..'../track_match.lua')
local F={}
local function search(tracks,row,step)
  local matches=compile(F.query or F.last or '')
  if matches then
    for n=1,#tracks do
      local i=(row-1+n*step)%#tracks+1
      if matches(tracks[i],i) then return i end
    end
  end
end
function F.input(k,tracks,row,shift)
  if not F.query then
    if k==47 then F.query='' F.missed=false
    else return search(tracks,row,(shift or k==78) and -1 or 1) end
  elseif k==13 then
    if F.query=='' then F.query=nil return end
    local hit=search(tracks,row,1)
    if not hit then F.missed=true return end
    F.last,F.query=F.query,nil
    return hit
  elseif k==8 or k==127 then
    F.query=F.query:sub(1,(utf8.offset(F.query,-1) or 1)-1)
    F.missed=false
  elseif k>=32 and k<=255 or k>>24==string.byte("u") then
    F.query=F.query..utf8.char(k&0xffffff)
    F.missed=false
  end
end
function F.status()
  return (F.missed and 'No match  /' or '/')..F.query..'|'
end
return F
