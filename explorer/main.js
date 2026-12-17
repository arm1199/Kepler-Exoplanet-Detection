import {space} from './space.js';
import {teach} from './lessons.js';
const $=id=>document.getElementById(id);
const panel=document.querySelector('aside');
function send(type,data={}){
  parent.postMessage({isStreamlitMessage:true,type:'streamlit:'+type,...data},'*');
}
new ResizeObserver(()=>send('setFrameHeight',{height:document.body.offsetHeight+2})).observe(document.body);
let ready=false;
import {report} from './reports.js';
let data, source, system=0, view=0, focus=()=>{}, select, timer, pending;
const views=['Space Explorer','Telescope','Feature Lab','Compare Systems','Inside the ML Model','Model Comparison'];
function buttons(id,names,action){
  $(id).replaceChildren(...names.map((name,i)=>{
    const b=document.createElement('button');
    b.textContent=name;
    b.onclick=()=>action(i);
    return b;
  }));
}
function mark(id,index){
  [...$(id).children].forEach((b,i)=>b.classList.toggle('active',i===index));
}
function lab(index=0){
  $('answer').hidden=true;
  $('lesson').hidden=$('tabs').hidden=$('analyze').hidden=false;
  select(index,source);
}
function navigate(i,lesson){
  clearTimeout(timer);
  pending=null;
  view=i;
  mark('nav',view);
  $('deck').hidden=i>=3;
  $('report').hidden=i<3;
  $('cases').hidden=[3,5].includes(i);
  document.body.classList.toggle('scope',i===1);
  document.body.classList.toggle('open',i===2);
  panel.hidden=i!==1&&i!==2;
  $('intro').hidden=$('tag').hidden=i!==0;
  $('report').replaceChildren();
  if(i>=3)report($('report'),i,data,source,navigate);
  else{
    focus(i===2,system,source.features.koi_steff);
    lab(lesson??(i===1?2:0));
  }
}
function pick(i){
  system=i;
  source=data.objects[i];
  mark('cases',i);
  $('name').textContent=source.name;
  $('tag').textContent=i===2?'◎  KIC 11756823 · pair':'◎  '+source.name;
  $('identity').textContent=source.actual+'  /  '+source.host;
  $('object').textContent=source.name;
  $('story').textContent=[
    'One dip, three explanations. A planet hides a fraction of its star’s light. Compare the other two signals.',
    'A convincing repeat every '+source.features.koi_period.toFixed(2)+' days. DR25 leaves the source open. The dashed orbit is a hypothesis.',
    'Light from KIC 11756823 enters the same aperture. Watch a nearby pair eclipse while the target stays bright.'
  ][i];
  $('details').textContent=[source.koi+'  ·  Fitted planet radius '+source.radius+' Earth radii','Possible planet · orbit unconfirmed in DR25','Target + nearby binary · illustrative geometry · DR25 fit'][i];
  $('explore').textContent=['Explore planet','Explore candidate','Explore the blend'][i]+'  →';
  $('stage').animate([{opacity:.25},{opacity:1}],{duration:750});
  navigate(view);
}
function setup(){
  buttons('nav',views,i=>navigate(i));
  buttons('cases',data.objects.map(o=>o.actual),pick);
  function explore(){
    if(view!==0)return;
    clearTimeout(timer);
    $('intro').hidden=$('tag').hidden=true;
    focus(true,system,source.features.koi_steff);
    timer=setTimeout(()=>navigate(2),1050);
  }
  try{focus=space($('space'),$('tag'),explore)}
  catch(error){
    console.warn(error);
    $('foot').textContent='3D unavailable. Enable WebGL or use Explore for the interactive diagrams.';
    $('tag').style.display='none';
  }
  $('tag').onclick=$('explore').onclick=explore;
  $('reset').onclick=()=>navigate(0);
  select=teach(data.objects[0]);
  pick(0);
  $('analyze').onclick=()=>{
    pending=Date.now();
    send('setComponentValue',{value:{koi:source.koi,request:pending},dataType:'json'});
  };
}
function show(result){
  const box=$('answer');
  box.hidden=false;
  $('lesson').hidden=$('tabs').hidden=$('analyze').hidden=true;
  box.replaceChildren();
  const text=document.createElement('strong');
  text.textContent=result.label;
  const description=document.createElement('small');
  description.textContent='8 DR25 INPUTS  →  RANDOM FOREST';
  box.append(description);
  const inputs=document.createElement('p');
  inputs.textContent='Measured inputs · '+source.koi;
  const values=document.createElement('div');
  values.className='readings';
  const keys=['Period','Duration','Depth','Impact','SNR','Temperature','Radius','Magnitude'];
  const units=['d','h','ppm','','','K','R☉','mag'];
  data.fields.forEach((k,i)=>{
    const pair=document.createElement('div');
    pair.textContent=keys[i]+' · '+source.features[k]+' '+units[i];
    values.append(pair);
  });
  const process=document.createElement('p');
  process.textContent='Median imputer → all eight present → mean probabilities of '+source.outputs.length+' trees';
  box.append(inputs,values,process);
  box.append(text);
  for(const [name,p] of Object.entries(result.scores).sort((a,b)=>b[1]-a[1])){
    const caption=document.createElement('div');
    caption.className='line';
    const percentage=document.createElement('b');
    percentage.textContent=(100*p).toFixed(2)+'%';
    caption.append(name,percentage);
    const bar=document.createElement('div');
    bar.className=name===result.label?'bar winner':'bar';
    const fill=document.createElement('div');
    fill.style.width=p*100+'%';
    bar.append(fill);
    box.append(caption,bar);
  }
  const note=document.createElement('p');
  note.textContent=result.actual?'DR25 · '+result.actual+' — '+(result.label===result.actual?'Match':'Mismatch. The model can be wrong.'):'Catalog class unavailable';
  const back=document.createElement('button');
  back.textContent='← Back to experiments';
  back.onclick=()=>{
    box.hidden=true;
    $('lesson').hidden=$('tabs').hidden=$('analyze').hidden=false;
  };
  const inspect=document.createElement('button');
  inspect.textContent='Trace the real trees →';
  inspect.onclick=()=>navigate(4);
  box.append(note,'The largest score selects the class. Scores estimate catalog membership. Confirmation requires independent evidence.',inspect,back);
}
window.addEventListener('message',e=>{
  if(e.source!==parent || e.data.type!=='streamlit:render')return;
  const {result}=e.data.args; data=e.data.args.data;
  if(!ready){setup();ready=true}
  if(result && result.request===pending && result.koi===source.koi){pending=null;show(result)}
});
send('componentReady',{apiVersion:1});
