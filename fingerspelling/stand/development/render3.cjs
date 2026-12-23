const fs=require('fs'),meta=require('./meta3.json'),data=new Float32Array(fs.readFileSync('scene3.bin').buffer)
eval(fs.readFileSync('view2.js','utf8')+`
for(let [i,a,b,z,s,m] of [[0,2.52,.12,270,336,0],[1,2.82,.06,70,271,0],[2,1.04,.14,83,302,0],[3,.3,.12,58,270,1]])fs.writeFileSync('s'+i+'.raw',render(1200,i?740:2400,a,b,z,s,m))`)
