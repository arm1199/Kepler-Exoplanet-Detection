const lessons = [
  ['period','Period','Orbital period','days',1,10,.000000001,
   'Time between repeating dips. Regular repetition helps distinguish an orbit from isolated noise.'],
  ['duration','Duration','Transit duration','hours',1,8,.0001,
   'Time from first contact to last contact in the fitted dip. Its length helps check whether a crossing fits the star and orbit.'],
  ['depth','Depth','Transit depth','ppm',500,40000,.1,
   'The fitted drop from normal brightness, in parts per million. A deeper dip can mean a larger object relative to its star. Eclipsing stars can also make deep dips.'],
  ['impact','Impact','Impact parameter','stellar radii',0,.98,.001,
   'The closest projected distance between the two centers, divided by stellar radius. The transit shape helps estimate this offset. Near the edge, a grazing transit can resemble an eclipse.'],
  ['model_snr','SNR','Transit signal-to-noise','unitless',1,150,.1,
   'Transit depth divided by the mean uncertainty during transits. Larger ratios make a dip easier to distinguish from random fluctuations. A clear signal can still be a false positive.'],
  ['steff','Temperature','Stellar effective temperature','K',3000,10000,1,
   'Astronomers estimate the star’s surface temperature from its light using colors or spectra. It helps characterize the host and interpret transit signals.'],
  ['srad','Radius','Stellar radius','solar radii',.5,2,.001,
   'Star size relative to the Sun, estimated from stellar observations and models. The same planet hides a smaller fraction of a larger star.'],
  ['kepmag','Magnitude','Kepler magnitude','mag',10,18,.001,
   'Apparent brightness in the Kepler band, derived from received light. Smaller numbers mean more light at Earth, regardless of the star’s intrinsic power. Fainter stars often give noisier measurements.']
];
export function teach(source){
  const $=id=>document.getElementById(id);
  const slider=$('experiment'), canvas=$('plot'), c=canvas.getContext('2d');
  c.scale(2,2);
  let current=0, real, phase=0, elapsed=0, last=0, dirty=true;
  const cyan='#7ceaff', gold='#ffbf76', muted='#89a8c5';
  const noise=$('noise');
  const tau=2*Math.PI;
  function select(index,object=source){
    source=object;
    const binary=source.actual==='FALSE POSITIVE';
    current=index;
    const [key,,title,unit,min,max,step,description]=lessons[index];
    real=source.features['koi_'+key];
    $('title').textContent=title;
    const percent=index===2?'  ·  '+(real/10000).toFixed(5)+'%':'';
    $('actual').textContent=real==null?'Missing · training median used':'DR25   '+real+' '+unit+percent;
    const alt=[
      'A repeating eclipse can look periodic too. This fitted repeat interval need not equal the binary orbital period.',
      'Time between first and last contact in the fit. A stellar eclipse can last hours, like a transit.',
      'An unresolved pair dims while the target stays steady. Their combined light dilutes the eclipse. Disk sizes and light shares are illustrative.',
      'This is the transit fit in stellar-radius units. Move the chord toward the limb to see a grazing shape. The fit does not establish the binary geometry.'
    ];
    $('explain').textContent=binary&&index<4?alt[index]:description;
    $('scope').querySelector('span').textContent=binary?'Simulated blend · target + binary':'Kepler telescope view · simulated';
    $('title').textContent=binary&&index<4?['Fitted period','Fitted duration','Fitted depth','Fitted impact parameter'][index]:title;
    [...$('tabs').children].forEach((el,i)=>el.classList.toggle('active',i===index));
    if(binary && index===6)$('explain').textContent='The radius belongs to the target star. This generic size comparison shows why a fixed disk hides less of a larger star. The eclipse comes from the neighboring pair.';
    $('scope').hidden=index<1||index>4;
    noise.checked=index===4;
    $('replay').hidden=index===5||index===7;
    Object.assign(slider,{min,max,step,value:real??(min+max)/2});
    $('restore').disabled=real==null;
    reset();
  }
  function reset(){
    phase=elapsed=0;
    dirty=true;
  }
  lessons.forEach(([,name],i)=>{
    const button=document.createElement('button');
    button.textContent=name;
    button.onclick=()=>select(i);
    $('tabs').append(button);
  });
  $('restore').onclick=()=>select(current);
  $('replay').onclick=reset;
  slider.oninput=()=>{dirty=true};
  noise.onchange=()=>{dirty=true};
  select(0);
  function circle(x,y,r,color){
    c.fillStyle=color;
    c.beginPath();c.arc(x,y,r,0,tau);c.fill();
  }
  function line(x,y,u,v,color=muted,dash=[]){
    c.setLineDash(dash);
    c.beginPath();c.moveTo(x,y);c.lineTo(u,v);
    c.strokeStyle=color;c.lineWidth=1.2;c.stroke();c.setLineDash([]);
  }
  function label(text,x,y,color='#d9eafa',align='center'){
    c.font='500 13px system-ui';c.fillStyle=color;c.textAlign=align;c.fillText(text,x,y);
  }
  function star(x,y,r,color='#ffb664'){
    const g=c.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,'#fffde8');g.addColorStop(.76,color);g.addColorStop(1,'#ffffff88');
    c.shadowBlur=26;c.shadowColor=color;circle(x,y,r,g);c.shadowBlur=0;
  }
  // Exact fractional overlap of two uniform disks, normalized to the stellar area.
  function loss(d,r){
    if(d>=1+r)return 0;
    if(d<=1-r)return r*r;
    const a=(d*d+1-r*r)/(2*d), b=(d-a)/r;
    return (Math.acos(a)+r*r*Math.acos(Math.max(-1,Math.min(1,b)))-d*Math.sqrt(1-a*a))/Math.PI;
  }
  function transit(v){
    const hours=current===1?v:source.features.koi_duration;
    const offset=current===3?v:source.features.koi_impact;
    const binary=source.actual==='FALSE POSITIVE';
    const depth=(current===2?v:source.features.koi_depth)/1e6;
    const r=binary?.45:Math.sqrt(depth);
    // Illustrative primary flux fraction chosen to reproduce the catalog depth.
    const dilution=binary?depth/loss(source.features.koi_impact,r):1;
    const snr=current===4?v:12;
    const half=Math.sqrt((1+r)**2-offset**2);
    const span=binary?1.64:1.48;
    const x=(phase*2-1)*span;
    const peak=loss(offset,r)*dilution;
    const dip=u=>dilution*loss(Math.hypot((2*u-1)*span,offset),r);
    const first=(1-half/span)/2, end=1-first;
    const duration=hours*half/Math.sqrt((1+r)**2-source.features.koi_impact**2);
    const clock=Math.max(0,Math.min(1,(phase-first)/(end-first)))*duration;
    c.save();
    if(binary){
      star(19,128,14);
      label('Target',30,158,muted);
      c.translate(43,22);c.scale(.76,.76);
    }
    const path=96-offset*58;
    star(88,96,58);
    line(9,path,167,path,'#127897',[4,3]);
    if(current===3){
      line(27,96,149,96,'#714523',[3,3]);
      circle(88,96,3,'#50311a');
      line(88,96,88,path,'#571627');
      line(83,path,93,path,'#571627');
      label('b = '+v.toFixed(3),88,21,cyan);
    }else label(phase<first?'Approaching':phase>end?'Complete':'In transit',88,21,cyan);
    if(binary){
      circle(88+58*x,path,58*r,'#8f4436');
      circle(88+58*x,path,54*r,'#d56e43');
    }
    else circle(88+58*x,path,58*r,'#0c2039');
    c.restore();
    const scale=current===2?Math.min(70/depth,74/Math.max(.002,Math.sqrt(depth*.04))):(current===4?32:52)/(binary?Math.max(peak,depth):r*r);
    const amplitude=scale*depth;
    const graph=u=>55+scale*dip(u);
    const gx=u=>186+220*u;
    label('Flux (%)  ·  Time (h) →',186,20,muted,'left');
    label('100%',406,42,muted,'right');
    line(186,42,186,147);
    line(186,147,406,147);
    label('Min '+(100-100*peak).toFixed(4)+'%',261,40,cyan);
    line(186,55,406,55,'#415d72',[3,4]);
    for(const u of [first,end]){
      line(gx(u),46,gx(u),149,'#476681',[3,4]);
      label(u===first?'Start 0':'End '+duration.toFixed(2),gx(u),164);
    }
    if(noise.checked){
      for(let i=0;i<94;i++){
        const u=i/93;
        const scatter=Math.sin(i*37.21+9*Math.sin(i*4.7))*amplitude/snr;
        circle(gx(u),graph(u)+scatter,1.8,gold);
      }
    }
    c.beginPath();
    for(let i=0;i<=200;i++)c.lineTo(gx(i/200),graph(i/200));
    c.strokeStyle=cyan;c.lineWidth=2;c.stroke();
    line(gx(phase),44,gx(phase),146,'#bed4f7');
    circle(gx(phase),graph(phase),4,'white');
    label(clock.toFixed(2)+' / '+duration.toFixed(2)+' h',88,183);
    if(noise.checked){
      label('● Samples',208,192,gold);
      label('━ Clean curve',342,192,cyan);
    }else{
      label('Loss '+(peak*100).toFixed(5)+'% · auto scale',291,191,cyan);
      line(296,55,296,graph(.5),gold);
    }
    return span*duration/half;
  }
  function draw(now){
    requestAnimationFrame(draw);
    if(now-last<30)return;
    const dt=Math.min((now-last)/1000,.1);
    last=now;
    if(!canvas.offsetWidth || (!dirty && [5,7].includes(current)))return;
    const v=Number(slider.value);
    if(dirty)$('trial').textContent=v+' '+lessons[current][3]+(current===2?' · '+(v/1e4).toFixed(5)+'%':'');
    dirty=false;
    elapsed+=dt;
    c.clearRect(0,0,420,207);
    if(current===0){
      phase=(phase+dt/v)%1;
      for(const [extent,color] of [[1,'#304b66'],[phase,cyan]]){
        c.beginPath();c.ellipse(210,94,132,59,0,-Math.PI/2,tau*extent-Math.PI/2);
        c.strokeStyle=color;c.lineWidth=2;c.stroke();
      }
      const binary=source.actual==='FALSE POSITIVE';
      if(binary)star(210-52*Math.sin(phase*tau),94+23*Math.cos(phase*tau),19);
      else star(210,94,28);
      for(let j=0;j<12;j++)circle(210+132*Math.sin(j*tau/12),94-59*Math.cos(j*tau/12),2,muted);
      label('Start',210,21);
      const px=210+132*Math.sin(phase*tau),py=94-59*Math.cos(phase*tau);
      if(binary)star(px,py,12,'#fa8352');
      else {circle(px,py,12,'#224863');circle(px,py,8,cyan)}
      label(Math.floor(phase*100)+'%',350,48,cyan);
      label((phase*v).toFixed(2)+' / '+v.toFixed(2)+' days    ·    1 second = 1 day',210,190,cyan);
    }else if(current<=4){
      phase=(phase+dt/transit(v))%1;
    }else if(current===5){
      const f=(v-3000)/7000;
      const color='rgb('+[255-104*Math.max(0,2*f-1),145+100*Math.sin(f*2.7),73+182*Math.min(1,2*f)].join(',')+')';
      star(104,85,48,'#fff2cf');star(313,85,48,color);
      line(30,19,390,19,'#344d66');label('3,000 K',57,15,muted);label('10,000 K',357,15,muted);
      label('Sun · 5,772 K',104,155);label(v+' K',313,155,cyan);
      const gradient=c.createLinearGradient(30,0,390,0);
      gradient.addColorStop(0,'#ff9747');gradient.addColorStop(.5,'#fff');gradient.addColorStop(1,'#99c5ff');
      line(30,181,390,181,gradient);circle(30+360*f,181,5,'white');
      label('Approximate color',210,202,muted);
    }else if(current===6){
      for(const [x,r,name] of [[100,34,'Sun'],[308,34*v,'Host']]){
        star(x,88,r);
        line(x-77,88,x+77,88,'#5085a4',[3,4]);
        circle(x+Math.sin(elapsed)*76,88,5,'#17304a');
        line(x,80,x+r,80,'#422c1e');line(x,76,x,84,'#422c1e');line(x+r,76,x+r,84,'#422c1e');
        label(name+' · '+(r/34).toFixed(3)+' R☉',x,174);
      }
      label('Same planet   ·   '+(1/v**2).toFixed(2)+'× the Sun’s transit depth',210,198,cyan);
    }else{
      const ratio=10**(-.4*(v-15));
      for(const [x,mag] of [[104,15],[312,v]]){
        const intensity=(18-mag)/8;
        c.globalAlpha=.23+.77*intensity;
        star(x,80,8+44*intensity,'#ffe1af');c.globalAlpha=1;
        line(x-50,137,x+50,137,'#234265');
        line(x-50,137,x-50+100*intensity,137,cyan);
        label(mag+' mag',x,154);
      }
      label(ratio.toFixed(3)+'× the light of a 15 mag star',210,177,cyan);
      label('← Brighter                       Fainter →',210,199,muted);
    }
  }
  requestAnimationFrame(draw);
  return select;
}
