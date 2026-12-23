const fs=require('fs'),meta=require('./meta5.json'),data=new Float32Array(fs.readFileSync('scene5.bin').buffer)
eval(fs.readFileSync('view5.js','utf8')+`
for(let [i,a,b,z,s,m] of [[0,2.55,.19,270,350,0],[1,.18,.24,57,298,0],[2,2.6,.46,59,303,2],[3,.3,.12,58,270,1]])fs.writeFileSync('u'+i+'.raw',render(1200,i?740:2400,a,b,z,s,m))`)
