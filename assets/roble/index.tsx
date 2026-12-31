import React from 'react';
import {AbsoluteFill,Audio,Composition,OffthreadVideo,staticFile,registerRoot,useCurrentFrame,spring,delayRender,continueRender} from 'remotion';
import {z} from 'zod';
import props from './props.json';
const schema=z.object({pages:z.array(z.array(z.object({text:z.string(),startMs:z.number(),endMs:z.number()})))});
if(typeof document!=='undefined'){
const id=delayRender('Montserrat');const face=new FontFace('Roble','url('+staticFile('font.ttf')+')',{weight:'900'});face.load().then(f=>{document.fonts.add(f);continueRender(id)})}
const icons={0:'📍',1:'🏡',3:'✨',7:'⛽',11:'🎓',15:'⚽',21:'🌳',23:'📐',29:'🌋',37:'📆',40:'🏠',41:'🌿',48:'💡',52:'🛝',54:'🔑',57:'💰',58:'⏳',61:'💬',64:'🌳'};
const Captions=({pages}:z.infer<typeof schema>)=>{
 const frame=useCurrentFrame(),t=frame*1000/30;
 const ix=pages.findIndex((pg,i)=>t>=pg[0].startMs-18&&t<Math.min((pages[i+1]?.[0].startMs??88000)-18,pg[pg.length-1].endMs+265));
 const pg=pages[ix]||[],icon=icons[ix],since=frame-(pg[0]?.startMs??0)*.03;
 const pop=(f:number)=>spring({fps:30,frame:Math.max(0,f)+1,config:{mass:.55,stiffness:265,damping:14}});
 const hero=[3,23,26,37,57,61].includes(ix);
 let split=pg.length;
 if(pg.map(w=>w.text).join(' ').length>16||[0,1,23,26,37,39,57,64].includes(ix))split=pg.length===4?2:pg.length===3?2:1;
 if(ix===26||ix===57)split=1;
 if(ix===37)split=2;
 const lines=[pg.slice(0,split),pg.slice(split)].filter(a=>a.length);
 return <AbsoluteFill><OffthreadVideo muted src={staticFile('base.mp4')}/><Audio src={staticFile('mix.wav')}/>
 {ix!==-1&&<div style={{position:'absolute',top:1240,left:524,transform:'translate(-50%,-50%) rotate('+((hero?-3:0)*(1-pop(since)))+'deg)',display:'flex',alignItems:'center',flexDirection:'column',gap:4,fontFamily:'Roble',fontWeight:900,filter:'drop-shadow(0 7px 1px #09221fd9) drop-shadow(0 4px 10px #0007)'}}>
 {icon&&<div style={{position:'absolute',bottom:'104%',fontFamily:'Segoe UI Emoji',fontSize:100,transform:'scale('+pop(since-1)+') rotate('+(-14+12*Math.sin(since*.14))+'deg)'}}>{icon}</div>}
 {lines.map((line,k)=>{
 const length=line.map(w=>w.text).join(' ').length;
 const size=Math.min(hero&&length<=10?99:78,Math.floor(1050/length));
 return <div key={k} style={{display:'flex',alignItems:'center',whiteSpace:'nowrap',gap:size*.23,fontSize:size,lineHeight:1.12,letterSpacing:'-.036em'}}>
 {line.map(w=>{
 const f=frame-w.startMs*.03;const active=t>=w.startMs-18&&t<w.endMs+35;
 const v=pop(f);return <span key={w.startMs} style={{visibility:f<-.54?'hidden':'visible',color:active?'#ffe34b':'white',WebkitTextStroke:'6px #071e1a',paintOrder:'stroke fill',transform:'translateY('+(1-v)*18+'px) scale('+(0.64+.36*v+(active?.038:0))+')'}}>{w.text.toUpperCase()}</span>})}</div>})}
 {hero&&<div style={{background:'#47efb2',height:10,borderRadius:10,width:270,marginTop:10,transform:'scaleX('+pop(since-2)+') rotate(-2deg)'}}/>}</div>}</AbsoluteFill>
}
registerRoot(()=> <Composition id="Captions" component={Captions} defaultProps={props} schema={schema} width={1080} height={1920} fps={30} durationInFrames={2610}/>)

