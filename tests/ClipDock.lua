-- Manual controls for the disposable three-track projects.
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local audio=select(2,reaper.EnumProjects(-1,'')):match('PetitAudioLab%.RPP$')
local lengths=...
assert(loadfile(dir..'../Actions/Waffle.lua')){
  source=dofile(dir..'clip_fixture.lua')(lengths), autoplay=true,
  choices={1,2,3}, names={audio and 'Bells' or 'Lead','Bass','Drums'},
  details=audio and {{'Up','Down','Pair','Run'}},
}
