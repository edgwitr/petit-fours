-- Pure Lua 5.4 check. A small REAPER stand-in holds track state as text.
local tracks,selected,reject={},nil,false
local function same() end
reaper={
  GetResourcePath=function() return '/nonexistent' end,
  CountTracks=function() return #tracks end,
  CountSelectedTracks=function() return selected and 1 or 0 end,
  GetSelectedTrack=function() return selected end,
  GetTrack=function(_,i) return tracks[i+1] end,
  InsertTrackAtIndex=function(i) table.insert(tracks,i+1,{chunk='<TRACK\n>\n'}) end,
  DeleteTrack=function(t) for i,v in ipairs(tracks) do if v==t then table.remove(tracks,i) end end end,
  GetTrackStateChunk=function(t) return true,t.chunk end,
  SetTrackStateChunk=function(t,s)
    if reject then s=s:gsub('<JS_SER\n[^>]*>','<JS_SER\nAAAA\n>') end
    t.chunk=s
    return true
  end,
  SetOnlyTrackSelected=function(t) selected=t end,
  Undo_BeginBlock2=same,Undo_EndBlock2=same,TrackList_AdjustWindows=same,
}
local patch=dofile('Actions/patch.lua')
local media=dofile('Actions/media.lua')
local function fails(spec,text)
  local ok,err=pcall(patch.build,spec)
  assert(not ok and tostring(err):find(text,1,true),text..' / '..tostring(err))
end
local function reload(s) return assert(load(s,'patch','t',{}))() end
local function floats(s)
  local out={}
  for i=1,#s,4 do out[#out+1]=string.unpack('<f',s,i) end
  return out
end

-- The factory preset was saved by the instrument. Its graph must survive exactly.
local file=assert(io.open('Effects/patisserie.jsfx.rpl','rb'))
local text=file:read('a'):match('PRESET `PF Clocked Steps`([^>]+)')..'>\n'
file:close()
local raw=media.decode(text:gmatch('[^\n]+'))
local saved=raw:sub(raw:find('\0',1,true)+1)
local stop=saved:find(string.pack('<f',-2)..'$')
assert(#saved%4==0 and stop,'Preset layout')
local source=patch.source(saved)
assert(patch.build(reload(source))==saved,'Preset round trip')

-- The README example, value by value.
local keys={
  osc={'Butter','Saw'},
  filter={'Chiffon Cake',audio='osc',cutoff={'env',600}},
  env={'Piping Bag',release=330},
  vca={'Cream Puff',audio='filter',control='env'},
  out='vca',
  macros={['filter.cutoff']={1,40}},
}
local graph=patch.build(keys)
local want={6,4,1,2,3,4, 4,1,0,1,0,1,
  1,0,75,2,0,0,5,1,0.5,0, 0,1,0,1,0,1, 0,
  2,0,75,4,120,100,330,0,0,0, -2,1, 0,
  9,0,100,0,600,15,2,0,0,0, 1,1,2,1, 4,1,40,
  3,0,100,0,0,0,0,0,0,0, 3,1,2,1, 0, -2}
local got=floats(graph)
assert(#got==#want,#got..' values')
for i,v in ipairs(want) do assert(got[i]==v,('Value %d: %g, not %g'):format(i,got[i],v)) end
assert(patch.build(reload(patch.source(graph)))==graph,'Example round trip')

-- Every module with its defaults. Limits must survive float32 storage.
local lib={}
for id,name in assert(io.open('Effects/recipe-pastry.jsfx-inc')):read('a'):gmatch('\nnode%((%d+),"([^"]+)"') do
  if tonumber(id)<4 or tonumber(id)>6 then lib[#lib+1]=name end
end
assert(#lib==24)
for _,name in ipairs(lib) do
  local bytes=patch.build{x={name}}
  assert(patch.build(reload(patch.source(bytes)))==bytes,name)
end
for _,rate in ipairs{0.01,20000} do
  local v=floats((patch.build{x={'Butter',rate=rate}}))[16]
  assert(v>=0.00999 and v<=20000,'Rate limit')
end
assert(floats((patch.build{x={'Chocolate',['in']=99.9}}))[18]<=99.9,'Upper limit')
local pen=patch.build{x={'Decorating Pen',point_0=12,tail=900,trigger=false},y={'Pastry Brush',points=function(p) return p*2-1 end},
  z={'Cream','Odd Harmonics','Sync',position={'y',10}},s={'Muffin Tin',points={1,-0.3,0.7}},mix={'z'},cv='x'}
assert(patch.build(reload(patch.source(pen)))==pen,'Patterns, banks and a cut MIDI wire')

local slice=patch.build{x={'Chocolate','Scrub',['in']=10,out=90,start={'keyboard.velocity',5}},m={'Kitchen Scale','A - B',input_a='x.raw'},gate='keyboard'}
assert(patch.build(reload(patch.source(slice)))==slice,'Reserved words, signs and secondary outputs')

fails({x={'Butterr'}},'unknown module')
fails({x={'Butter',cutof=1}},'has no cutof')
fails({x={'Butter','Square'}},'no choice Square')
fails({x={'Butter',level=101}},'must be 0 to 100')
fails({x={'Chiffon Cake',audio='y'}},'unknown source y')
fails({a={'Butter'},x={'Cream Puff',audio='a.raw'}},'wrong signal type')
fails({a={'Spatula',cv='b'},b={'Spatula',cv='a'}},'Feedback loop')
fails({a={'Sugar',timbre=1.5}},'whole number')
fails({e={'Piping Bag'},mix='e'},'wrong signal type')
fails({e={'Butter'},macros={['e.tune']={9,1}}},'macro 1 to 8')
fails({s={'Muffin Tin',points={2}}},'-1 to 1')
fails({level=0},'must be -60 to -9')
local many={}
for i=1,13 do many['n'..i]={'Butter'} end
fails(many,'holds 12 modules')

-- Add, update and export through track state.
keys.level=-20
keys.macro={50}
local track=patch.apply(keys)
assert(#tracks==1 and patch.locate(track.chunk).data==graph)
track.chunk=track.chunk:gsub('NAME "Patisserie"','NAME "Lead"'):gsub('WAK 0 0','WAK 0 0\nBYPASS 0 0 0\n<JS "utility/volume" ""\n0 0\n>')
local exported=reload(patch.text())
assert(exported.level==-20 and exported.macro[1]==50 and exported.mode=='MIDI')

-- A sample stays with its player when display positions change.
local sampler={a={'Chocolate'},b={'Butter'},c={'Chocolate'},mix={'a','c'},order={'b','a','c'}}
patch.apply(sampler)
local at=patch.locate(track.chunk)
local refs={}
for i=1,64 do refs[i]=0 end
refs[2],refs[3]=3,4
local body=('clip'):rep(5)
track.chunk=track.chunk:gsub('<JS_SER\n[^>]*>',function()
  return '<JS_SER\n'..media.encode(at.data..string.pack('<f'..('f'):rep(64),-1801,table.unpack(refs))..body)..'\n>'
end)
sampler.order={'c','b','a'}
patch.apply(sampler)
assert(#tracks==1 and track.chunk:find('NAME "Lead"',1,true) and track.chunk:find('utility/volume',1,true))
local data=patch.locate(track.chunk).data
assert(data:sub(-#body)==body)
local moved={string.unpack('<f'..('f'):rep(64),data:sub(-#body-260))}
assert(moved[1]==-1801 and moved[2]==3 and moved[3]==0 and moved[4]==4)
local before=track.chunk
assert(not pcall(patch.apply,{a={'Chocolate'}}) and track.chunk==before,'Refuse to drop a sample')
assert(not pcall(patch.apply,{a={'Butterr'}}) and track.chunk==before)

-- A graph the instrument refuses is rolled back.
selected=nil
reject=true
assert(not pcall(patch.apply,keys) and #tracks==1,'Remove a failed track')
reject=false
local path=arg[1]
if path then
  selected=track
  assert(patch.save(path)==path and patch.save(path)==path)
  assert(patch.build(dofile(path))==patch.locate(track.chunk).data:sub(1,-#body-261))
end
print('Patch: factory round trip, 24 modules, checks, update, samples and rollback OK')
