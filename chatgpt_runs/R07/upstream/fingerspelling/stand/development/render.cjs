const fs=require('fs'),meta=require('./meta.json'),data=new Float32Array(fs.readFileSync('scene.bin').buffer)
eval(fs.readFileSync('view.js','utf8')+`
for(let [i,a,b,z,s,m] of [[0,2.7,.16,275,320,0],[1,2.82,.09,58,284,0],[2,.55,.6,24,290,2],[3,.3,.12,58,270,1]])fs.writeFileSync(i+'.raw',render(1200,i?740:2400,a,b,z,s,m))`)
