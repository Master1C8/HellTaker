// Immutable, explicit-dependency native capture driver. Returns metadata only.
import fs from 'node:fs/promises';
import crypto from 'node:crypto';
const hash = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
export function pixelDelta(a,b,crops) {
  if(a.width!==b.width||a.height!==b.height)return Infinity;
  let worst=0;
  for(const [x,y,w,h] of crops){let sum=0,n=0;for(let yy=y;yy<y+h;yy+=2)for(let xx=x;xx<x+w;xx+=2){const o=(yy*a.width+xx)*4;for(let c=0;c<3;c++){sum+=Math.abs(a.data[o+c]-b.data[o+c]);n++;}}worst=Math.max(worst,sum/n);}
  return worst;
}
export function positionGuard(a,b,[x,y,w,h]) {
  if(a.width!==b.width||a.height!==b.height)return false;
  const stats=im=>{let n=0,sx=0,sy=0;for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++){const o=(yy*im.width+xx)*4,[r,g,bl]=im.data.subarray(o,o+3);if(r>90&&r>g*1.6&&r>bl*1.3){n++;sx+=xx;sy+=yy;}}return {n,x:sx/n,y:sy/n};};
  const u=stats(a),v=stats(b);return u.n>100&&v.n>100&&u.n/v.n>.65&&u.n/v.n<1.5&&Math.abs(u.x-v.x)<6&&Math.abs(u.y-v.y)<6;
}
export async function verifySession(job) {
  const s=JSON.parse(await fs.readFile(job+'/session.json','utf8'));
  if(s.status!=='running')throw Error('Capture session no longer running; no CUA call permitted');
  const h=JSON.parse(await fs.readFile(job+'/heartbeat.json','utf8'));
  if(h.pid!==s.pid||h.alive!==true)throw Error('Native owner heartbeat PID/alive mismatch');
  if(!Number.isFinite(h.verifiedAtMs)||Date.now()-h.verifiedAtMs>2000||h.verifiedAtMs>Date.now()+500)throw Error('Native owner heartbeat is stale');
  return s;
}
export async function createDriver({game,locale,job,output,root,jpeg,PNG}) {
  const route=JSON.parse(await fs.readFile(root+'/evidence/site-screenshots-001/es/route.json','utf8'));
  if(route.length!==85||route.filter(r=>r.save).length!==12)throw Error('Capture contract changed');
  const decode=bytes=>bytes[0]===137?PNG.sync.read(Buffer.from(bytes)):jpeg.decode(bytes,{useTArray:true});
  const refs=await Promise.all(route.map((_,i)=>fs.readFile(root+'/evidence/site-screenshots-001/es-419/step-'+String(i).padStart(3,'0')+'.jpg').then(decode)));
  if(refs.some(im=>im.width!==1280||im.height!==776))throw Error('Reference viewport mismatch');
  const state={index:0,pendingAction:false,log:[],files:{},result:'running'};
  let lastAX=null,lastGuard=null;
  const save=async(name,value)=>fs.writeFile(job+'/'+name,JSON.stringify(value,null,2)+'\n');
  const live=()=>verifySession(job);
  async function capture(){await live();const ax=lastAX??await game.getAXState({emit:false});lastAX=ax;if(ax.includes('Helltaker Configuration'))throw Error('Configuration window replaced game window; no input sent');const bytes=await game.getScreenshot({emit:false});await live();const decoded=decode(bytes);if(decoded.width!==1280||decoded.height!==776){await fs.writeFile(job+'/wrong-window.jpg',bytes);throw Error('Wrong native frame '+decoded.width+'x'+decoded.height+'; expected game 1280x776');}return {bytes,decoded};}
  async function guard(){
    const r=route[state.index],deadline=Date.now()+12000;let last=null,error=Infinity,attempts=0;
    do{last=await capture();const walk=(state.index>=65&&state.index<=69)||(state.index>=78&&state.index<=80);error=walk?(positionGuard(last.decoded,refs[state.index],r.crops[0])?0:Infinity):pixelDelta(last.decoded,refs[state.index],r.crops);attempts++;if(error<14){lastGuard={index:state.index,at:Date.now()};return {...last,error,attempts};}}while(Date.now()<deadline&&attempts<30);
    if(last)await fs.writeFile(job+'/failure-step-'+state.index+'.jpg',last.bytes);
    throw Error('Semantic guard failed at '+state.index+' '+r.state+' delta '+error);
  }
  async function advance(){if(!lastGuard||lastGuard.index!==state.index||Date.now()-lastGuard.at>1500)await guard();const r=route[state.index];await live();if(r.key){await game.pressKey(r.key);lastAX=await game.getAXState({emit:false});await live();}state.index++;state.pendingAction=false;await save('cursor.json',{index:state.index,pendingAction:false,lastActionAcknowledged:true});}
  async function batch({maxSteps=12,stopAtSave=false}={}){
    try{
      if(state.pendingAction)await advance();
      for(let count=0;state.index<route.length&&count<maxSteps;count++){
        const r=route[state.index],g=await guard();
        await fs.writeFile(job+'/step-'+String(state.index).padStart(3,'0')+'.jpg',g.bytes);
        if(r.save){const name=locale+'-'+r.save+'.png';const png=PNG.sync.write({width:g.decoded.width,height:g.decoded.height,data:Buffer.from(g.decoded.data)});await fs.writeFile(output+'/'+name,png,{flag:'wx'});state.files[name]={sha256:hash(png),dimensions:[g.decoded.width,g.decoded.height],step:state.index};}
        state.log.push({step:state.index,state:r.state,delta:g.error,attempts:g.attempts,saved:r.save});
        await save('route-progress.json',state.log);await save('files.json',state.files);
        if(stopAtSave&&r.save){state.pendingAction=true;return {locale,step:state.index,frames:Object.keys(state.files).length,saved:locale+'-'+r.save+'.png'};}
        await advance();
      }
      if(state.index===route.length){if(Object.keys(state.files).length!==12)throw Error('Missing final screenshot');state.result='capture-pass-review-pending';await save('finish.json',{status:'captured',frames:12,files:state.files});}
      return {locale,step:state.index,totalSteps:route.length,frames:Object.keys(state.files).length,result:state.result};
    }catch(error){state.result='automated-fail';await save('failure.json',{locale,step:state.index,error:String(error)});await save('finish.json',{status:'failed',error:String(error)});throw error;}
  }
  return {state,batch,decode};
}
