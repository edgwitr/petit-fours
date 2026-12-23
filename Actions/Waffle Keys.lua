local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
dofile(dir..'init.lua').clips.open { modal=true, dock=false, rows={'12340','qwert','asdfg','uijk;'} }
