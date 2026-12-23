const fs=require('fs'),meta=require('./meta2.json'),data=new Float32Array(fs.readFileSync('scene2.bin').buffer)
eval(fs.readFileSync('view2.js','utf8')+`
for(let [i,a,b,z,s,m] of [[0,2.55,.12,275,385,0],[1,3.02,.043,75,350,0],[2,.64,.36,169,458,2],[3,.3,.12,58,270,1]])fs.writeFileSync('r'+i+'.raw',render(1200,i?740:2400,a,b,z,s,m))`)
