const {chromium}=require('playwright'); const {spawn}=require('child_process');
const [mode,a,b,out]=process.argv.slice(2);
(async()=>{
 const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await br.newPage({viewport:{width:1080,height:1920}});
 pg.on('console',m=>{if(m.type()==='error')console.error('PAGE',m.text())}); pg.on('pageerror',e=>console.error('PAGEERR',e.message));
 await pg.goto('http://localhost:8765/'+(process.env.PAGE||'world.html')+''); await pg.waitForFunction('window.ready',null,{timeout:60000});
 if(mode==='stills'){ for(const t of a.split(',').map(Number)){ await pg.evaluate(t=>renderFrame(t),t); await pg.screenshot({path:`s_${t.toFixed(1).padStart(6,'0')}.jpg`,type:'jpeg',quality:85}); } }
 else { const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out]);
   const t0=Date.now(); for(let i=+a;i<+b;i++){ await pg.evaluate(t=>renderFrame(t),i/30); const buf=await pg.screenshot({type:'jpeg',quality:90}); if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r)); if(i%150===0) console.log(out,i,((Date.now()-t0)/(i-+a+1)).toFixed(0),'ms/f'); }
   ff.stdin.end(); await new Promise(r=>ff.on('close',r)); }
 await br.close(); })();
