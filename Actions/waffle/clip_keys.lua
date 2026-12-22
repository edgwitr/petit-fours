-- Five positions per group: four visible cells and rest. A space leaves a gap.
return function(opts)
  local rows=opts.rows or {'12340','qwert','asdfg'}
  local scenes=opts.scenes or 'zxcvb'
  local bindings={}
  local function bind(row,line)
    assert(type(line)=='string' and #line<=5,'Use up to five ASCII keys')
    for j=1,#line do
      local key=line:sub(j,j):lower()
      if key~=' ' then
        assert(key:match('^[!-~]$') and not bindings[key] and not ('[]pnymolh89'):find(key,1,true),
          'Duplicate or reserved Waffle key: '..key)
        bindings[key]={row,j}
      end
    end
  end
  bind(nil,scenes)
  for i,line in pairs(rows) do
    assert(math.type(i)=='integer' and i>0,'Invalid track number')
    bind(i,line)
  end
  local function lookup(k)
    if k>0 and k<128 then return bindings[string.char(k):lower()] end
  end
  local function label(i,j)
    local line=i and (rows[i] or '') or scenes
    return line:sub(j,j):upper():match('%S')
  end
  return lookup,label
end
