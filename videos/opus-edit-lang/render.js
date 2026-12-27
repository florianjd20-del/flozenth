// usage: node render.js <fontdir> <workdir> <song> [stills=1,2,3 | frames=a-b,c-d]
// 60 chunks of 100 frames, 4 at a time. frames=... redoes only the chunks touching those ranges.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn,execFileSync}=require('child_process');
const [,,fonts,work,song,arg='']=process.argv,N=6000,C=100,J=N/C;
const b64=(f,m)=>`data:${m};base64,`+fs.readFileSync(f).toString('base64');
const src=fs.readFileSync(__dirname+'/edit.html','utf8');
const html=src.replace('FONTS/anybody.woff2',b64(fonts+'/anybody.woff2','font/woff2')).replace('FONTS/mono.woff2',b64(fonts+'/mono.woff2','font/woff2'))
 .replace('<script>',()=>`<script>window.SOURCE=${JSON.stringify(src.replace(/[\s\S]*<script>/,'').replace('</script>',''))};window.ENV=${fs.readFileSync(work+'/env.json')};`);
(async()=>{const br=await chromium.launch(),atlas=work+'/atlas.png';
 const open=async(a)=>{const p=await br.newPage();p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.setContent(html);
  await p.evaluate(()=>Promise.all([document.fonts.load('40px Big'),document.fonts.load('40px Mono')]));
  if(a)await p.evaluate(async u=>{const i=new Image;i.src=u;await i.decode();window.ATLAS=i},b64(atlas,'image/png'));return p};
 const pages=await Promise.all([0,1,2,3].map(()=>open()));
 const save=(f,u)=>fs.writeFileSync(f,Buffer.from(u.split(',')[1],'base64'));
 const st=arg.startsWith('stills=')&&arg.slice(7).split(',').map(Number);
 if(!fs.existsSync(atlas)&&(!st||st.some(f=>f>5274))){const q=[0,1,2,3].map(i=>`${work}/a${i}.png`);await Promise.all(pages.map(async(p,i)=>save(q[i],await p.evaluate(i=>atlasPart(i*100,i*100+100),i))));
  execFileSync('ffmpeg',['-y','-v','error',...q.flatMap(f=>['-i',f]),'-filter_complex','[0][1]overlay[a];[a][2]overlay[b];[b][3]overlay','-frames:v','1',atlas])}
 if(fs.existsSync(atlas))await Promise.all(pages.map(p=>p.evaluate(async u=>{const i=new Image;i.src=u;await i.decode();window.ATLAS=i},b64(atlas,'image/png'))));
 if(st){await Promise.all(pages.map(async p=>{while(st.length){const f=st.shift();save(`${work}/s${String(f).padStart(4,'0')}.jpg`,await p.evaluate(f=>draw(f),f))}}));return br.close()}
 const name=j=>`${work}/c${String(j).padStart(2,'0')}.mp4`,parts=[...Array(J).keys()],rg=arg.startsWith('frames=')&&arg.slice(7).split(',').map(r=>r.split('-').map(Number));
 const todo=parts.filter(j=>rg?rg.some(([a,b])=>a<(j+1)*C&&b>=j*C):!fs.existsSync(name(j)));
 await Promise.all(pages.map(async p=>{while(todo.length){const j=todo.shift(),tmp=name(j)+'.tmp.mp4',
   ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf','19','-maxrate','14M','-bufsize','14M','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',tmp],{stdio:['pipe','inherit','inherit']});
   for(let f=j*C;f<(j+1)*C;f++)if(!ff.stdin.write(Buffer.from((await p.evaluate(f=>draw(f),f)).split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r));
   ff.stdin.end();const code=await new Promise(r=>ff.on('close',r));if(code)throw Error('ffmpeg '+code);fs.renameSync(tmp,name(j))}}));
 await br.close();
 fs.writeFileSync(work+'/list.txt',parts.map(j=>`file '${path.resolve(name(j))}'`).join('\n'));
 execFileSync('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',work+'/list.txt','-i',song,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-t','100','-movflags','+faststart',work+'/opus-5.6-edit-lang.mp4'])})();
