const fs=require('node:fs'),assert=require('node:assert/strict')
const script=fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0]
new Function(script)
const inspect=new Function(script.split("$('demo').onclick")[0]+'; return inspect')()
const result=inspect(['README.md','Docs/a.md','logo.png'],[['README.md','[one](docs/a.md)\n![two](logo.png)\n[three](oops.md)\n[skip](https://example.org)\n`[ignore](x)`'],['Docs/a.md','[up](../README.md)']])
assert.equal(result.total,4)
assert.equal(result.issues.length,2)
assert.match(result.issues[0][1],/Docs\/a.md/)
assert.equal(inspect([],[]).total,0)
