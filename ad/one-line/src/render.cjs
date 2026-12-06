// Parallel frame renderer: node render.cjs [workers] [from] [to]   (needs serve.mjs running; 60 fps, 3,600 frames)
const {chromium}=require('playwright'); const fs=require('fs');
const FPS=60, W=+process.argv[2]||3, F0=+process.argv[3]||0, F1=+process.argv[4]||60*FPS;
const OUT=require('path').join(__dirname,'out'); fs.mkdirSync(OUT,{recursive:true});
(async()=>{
  const b=await chromium.launch();
  const t0=Date.now(); let done=0;
  await Promise.all([...Array(W)].map(async(_,k)=>{
    const pg=await b.newPage({viewport:{width:1080,height:1920}});
    pg.on('pageerror',e=>console.log('pageerror',e.message));
    await pg.goto(`http://localhost:${process.env.PORT||8766}/one-line/src/compositor.html?capture`); await pg.evaluate(()=>window.__ready);
    for(let f=F0+k; f<F1; f+=W){
      const p=`${OUT}/f${String(f).padStart(4,'0')}.jpg`;
      if(fs.existsSync(p) && !process.env.FORCE) { done++; continue; }
      await pg.evaluate(t=>window.__render(t), f/FPS);
      fs.writeFileSync(p, await pg.screenshot({type:'jpeg',quality:95}));
      if(++done%120===0) console.log(done,'frames',((Date.now()-t0)/1000).toFixed(0)+'s');
    }
  }));
  await b.close(); console.log('done', ((Date.now()-t0)/1000).toFixed(0)+'s');
})();
