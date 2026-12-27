// usage: node render.js <fontdir> <workdir> [comma separated frames for stills | chunks=4,5,6]
// Renders 16 chunks of 90 frames, 4 at a time; chunks=... redoes only those and reuses the rest.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn,execFileSync}=require('child_process');
const [,,fonts,work,stills]=process.argv,N=1440,J=16,only=(stills||'').startsWith('chunks=')?stills.slice(7).split(',').map(Number):null;
const b64=f=>'data:font/woff2;base64,'+fs.readFileSync(path.join(fonts,f)).toString('base64');
const src=fs.readFileSync(__dirname+'/edit.html','utf8');
const html=src.replace('FONTS/anybody.woff2',b64('anybody.woff2')).replace('FONTS/mono.woff2',b64('mono.woff2'))
 .replace('<script>',()=>`<script>window.SOURCE=${JSON.stringify(src.replace(/[\s\S]*<script>/,'').replace('</script>',''))};window.ENV=${fs.readFileSync(work+'/env.json')};`);
(async()=>{const br=await chromium.launch();
 const open=async()=>{const p=await br.newPage();p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.setContent(html);
  await p.evaluate(()=>Promise.all([document.fonts.load('40px Big'),document.fonts.load('40px Mono')]));return p};
 const shot=async(p,f)=>Buffer.from((await p.evaluate(f=>draw(f),f)).split(',')[1],'base64');
 if(stills&&!only){const p=await open();for(const f of stills.split(','))fs.writeFileSync(`${work}/s${f.padStart(4,'0')}.jpg`,await shot(p,+f))}
 else{const name=j=>`${work}/chunk${j}.mp4`,parts=[...Array(J).keys()].map(name),todo=only||[...Array(J).keys()];
  await Promise.all([0,1,2,3].map(async()=>{const p=await open();while(todo.length){const j=todo.shift(),o=name(j),
   ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','30M','-bufsize','40M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',o],{stdio:['pipe','inherit','inherit']});
   for(let f=j*N/J;f<(j+1)*N/J;f++)if(!ff.stdin.write(await shot(p,f)))await new Promise(r=>ff.stdin.once('drain',r));
   ff.stdin.end();const code=await new Promise(r=>ff.on('close',r));if(code)throw Error('ffmpeg '+code)}}));
  if(parts.some(p=>!fs.existsSync(p)))return br.close();
  fs.writeFileSync(work+'/list.txt',parts.map(p=>`file '${path.resolve(p)}'`).join('\n'));
  execFileSync('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',work+'/list.txt','-i',work+'/beat.wav','-c:v','copy','-af','loudnorm=I=-14:TP=-2.5','-ar','48000','-c:a','aac','-b:a','256k','-t','24','-movflags','+faststart',__dirname+'/opus-5.6-edit.mp4'])}
 await br.close()})();
