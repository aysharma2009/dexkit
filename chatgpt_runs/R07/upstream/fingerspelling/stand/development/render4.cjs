const fs=require('fs'),meta=require('./meta4.json'),data=new Float32Array(fs.readFileSync('scene4.bin').buffer)
eval(fs.readFileSync('view2.js','utf8')+`
for(let [i,a,b,z,s,m] of [[0,2.45,.2,270,354,0],[1,.32,.09,72,320,0],[2,2.64,.66,62,365,0],[3,.3,.12,58,270,1]])fs.writeFileSync('q'+i+'.raw',render(1200,i?740:2400,a,b,z,s,m))`)
