"""v11: hide alternative routes (grey dashed) while riding, like Google Maps."""
s = open('/home/claude/rp/www/app.src.html').read()
def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:90])
    s = s.replace(a, b, cnt)
R("m.getSource('alts').setData({type:'FeatureCollection',features:d.alts.map(", "m.getSource('alts').setData({type:'FeatureCollection',features:(RIDE?[]:d.alts).map(")
R("MA.lines=[];d.alts.forEach(", "MA.lines=[];(RIDE?[]:d.alts).forEach(")
R("const CHANGES={10:['", "const CHANGES={10:['Other route options are hidden while you ride, so only your route shows','")
open('/home/claude/rp/www/app.src.html', 'w').write(s)
print('v11 patched')
