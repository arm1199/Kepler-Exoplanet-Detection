import {sky} from './sky.js';
import * as T from './three.js';

export function space(container, tag, enter) {
  const scene = new T.Scene();
  const camera = new T.PerspectiveCamera(42, 1, .02, 200);
  const renderer = new T.WebGLRenderer({antialias:true, alpha:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
  container.append(renderer.domElement);
  const star = new T.Vector3(-2, .42, 0);
  const geometry = new T.SphereGeometry(1, 80, 48);
  const sun = new T.Mesh(geometry,new T.MeshBasicMaterial({color:0xfff5d8}));
  sun.position.copy(star);
  sun.scale.setScalar(.73);
  scene.add(sun);
  // A radial corona stays facing the observer at every camera angle.
  const canvas = document.createElement('canvas');
  canvas.width=canvas.height=512;
  const ctx=canvas.getContext('2d');
  const glow=ctx.createRadialGradient(256,256,0,256,256,256);
  for(const [offset,color] of [[0,'#fff'],[.221,'#fff2bb'],[.233,'#ffdf9cce'],[.29,'#ffbe7646'],[.46,'#ffab5c1b'],[.76,'#90adff09'],[1,'#ff631000']])
    glow.addColorStop(offset,color);
  ctx.fillStyle=glow;
  ctx.fillRect(0,0,512,512);
  ctx.translate(256,256);
  ctx.globalCompositeOperation='destination-out';
  ctx.beginPath();
  ctx.arc(0,0,57,0,Math.PI*2);
  ctx.fill();
  ctx.globalCompositeOperation='source-over';
  for(let i=0;i<1700;i++){
    ctx.rotate(.036);
    ctx.strokeStyle='rgba(255,227,166,.026)';
    ctx.beginPath();
    ctx.moveTo(57,0);
    ctx.lineTo(62+Math.random()**3*27,Math.random()*6);
    ctx.stroke();
  }
  for(let i=0;i<22;i++){
    ctx.rotate(2.4);
    ctx.beginPath();ctx.moveTo(55,-6);
    ctx.bezierCurveTo(59, -14,66+12*Math.random(),4,55,7);
    ctx.lineWidth=.4;ctx.strokeStyle='rgba(255,182,111,.38)';ctx.stroke();
  }
  const corona=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(canvas),blending:T.AdditiveBlending,depthWrite:false}));
  corona.position.copy(star);
  scene.add(corona);

  const planet = new T.Mesh(geometry,new T.ShaderMaterial({
    uniforms:{variant:{value:0},sun:{value:star}},
    vertexShader:`
      varying vec3 world, normalWorld, surface;
      void main(){
        surface=position;
        world=(modelMatrix*vec4(position,1.)).xyz;
        normalWorld=normalize(mat3(modelMatrix)*normal);
        gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
      }`,
    fragmentShader:`
      varying vec3 world, normalWorld, surface;
      uniform vec3 sun; uniform float variant;
      float hash(vec3 p){
        p=fract(p*.1031);
        p+=dot(p,p.yzx+33.33);
        return fract((p.x+p.y)*p.z);
      }
      float noise(vec3 p){
        vec3 i=floor(p), f=fract(p);
        f=f*f*(3.-2.*f);
        vec3 x=vec3(1,0,0),y=x.yxz,z=x.yzx;
        return mix(mix(mix(hash(i),hash(i+x),f.x),mix(hash(i+y),hash(i+x+y),f.x),f.y),
                   mix(mix(hash(i+z),hash(i+z+x),f.x),mix(hash(i+y+z),hash(i+x+y+z),f.x),f.y),f.z);
      }
      void main(){
        vec3 p=surface*5.;
        float swirl=noise(p)+.45*noise(p*3.)+.22*noise(p*9.)+.09*noise(p*27.);
        vec2 vortex=(surface.xy-vec2(.32,-.12))*vec2(1.,2.);
        float storm=exp(-17.*dot(vortex,vortex))*smoothstep(.0,.6,surface.z);
        swirl+=storm*(.48*sin(55.*length(vortex)+swirl*4.)+.37);
        float latitude=surface.y+.079*swirl+.012*sin(45.*surface.y+5.*swirl);
        float band=.5+.28*sin(latitude*33.)+.16*sin(latitude*88.)+.09*sin(latitude*190.);
        vec3 albedo=mix(vec3(.065,.19,.32),vec3(.36,.74,.82),band);
        albedo=mix(albedo,vec3(.98,.88,.69),smoothstep(.86,1.38,swirl+.14*band));
        albedo=mix(albedo,vec3(.84,.51,.27),.65*storm);
        albedo=mix(albedo,mix(vec3(.16,.095,.23),vec3(.96,.56,.38),band*.42+.46*swirl),variant);
        albedo*=.90+.19*noise(p*66.);
        vec3 n=normalize(normalWorld);
        float light=dot(n,normalize(sun-world));
        float rim=pow(1.-max(0.,dot(n,normalize(cameraPosition-world))),3.);
        gl_FragColor=vec4(albedo*(.075+1.18*pow(smoothstep(-.17,1.,light),.43))+
          mix(vec3(.16,.61,1.),vec3(1.,.52,.33),variant)*rim*(.17+1.21*smoothstep(-.23,.45,light)),1.);
      }`
  }));
  planet.scale.setScalar(.49);
  planet.rotation.z=-.21;
  scene.add(planet);
  const orbit=new T.LineLoop(new T.BufferGeometry().setFromPoints(
    Array.from({length:200},(_,i)=>new T.Vector3(4*Math.cos(i*Math.PI/100),0,4*Math.sin(i*Math.PI/100)).add(star))),
    new T.LineBasicMaterial({color:0x69bddd,opacity:.33,transparent:true}));
  scene.add(orbit);
  const updateSky=sky(scene,sun);
  const solid=orbit.material;
  const dashed=new T.LineDashedMaterial({color:0xffcd9c,dashSize:.14,gapSize:.1,transparent:true,opacity:.8});
  orbit.computeLineDistances();
  // Allocate the two contaminating stars once. Hidden geometry is never drawn.
  const center=new T.Vector3(1.85,.62,-1.65);
  const pair=[.62,.39].map((size,i)=>{
    const material=new T.ShaderMaterial({
      uniforms:{...sun.material.uniforms,tint:{value:i?new T.Vector3(1,.58,.31):new T.Vector3(.82,.93,1.12)}},
      vertexShader:sun.material.vertexShader,fragmentShader:sun.material.fragmentShader
    });
    const disk=new T.Mesh(geometry,material);
    disk.scale.setScalar(size);
    const halo=corona.clone();
    halo.material=corona.material.clone();
    halo.material.color.set(i?0xff9744:0x90cdff);
    halo.scale.setScalar(8.9*size);
    scene.add(disk,halo);
    return {disk,halo};
  });
  let system=-1,reveal=0;
  const hitObjects=()=>system===2?pair.map(s=>s.disk):[planet];
  const cinema=document.getElementById('cinema');
  let drift=false, progress=0, desiredZoom=1;
  cinema.onclick=()=>{
    drift=!drift;
    cinema.setAttribute('aria-pressed',String(drift));
  };
  function stopTour(){
    drift=false;
    cinema.setAttribute('aria-pressed','false');
  }
  const hoverRay=new T.Raycaster();
  container.addEventListener('pointermove',e=>{
    if(close || e.buttons)return;
    const b=rect();
    hoverRay.setFromCamera({x:2*(e.x-b.left)/b.width-1,y:1-2*(e.y-b.top)/b.height},camera);
    const hit=hoverRay.intersectObjects(hitObjects()).length>0;
    tag.classList.toggle('active',hit);
    renderer.domElement.style.cursor=hit?'pointer':'grab';
  });
  let approachYaw=0,yaw=0,pitch=.38,zoom=1,angle=.33,focus=0,close=false;
  const rect=()=>container.getBoundingClientRect();
  new ResizeObserver(()=>{
    const {width,height}=rect();
    if(!width||!height)return;
    camera.aspect=width/height;
    camera.updateProjectionMatrix();
    renderer.setSize(width,height,false);
  }).observe(container);
  const pointers=new Map();
  let moved=0;
  function pinch(){
    const [a,b]=[...pointers.values()];
    return Math.hypot(a.x-b.x,a.y-b.y);
  }
  const setZoom=v=>desiredZoom=T.MathUtils.clamp(v,.72,2.4);
  container.onwheel=e=>{e.preventDefault();setZoom(desiredZoom*Math.exp(e.deltaY*.001))};
  container.onpointerdown=e=>{
    stopTour();
    container.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId,e);
    moved=0;
  };
  container.onpointermove=e=>{
    const last=pointers.get(e.pointerId);
    if(!last)return;
    const dx=e.x-last.x,dy=e.y-last.y;
    moved+=Math.abs(dx)+Math.abs(dy);
    if(pointers.size===2){
      const distance=pinch();
      pointers.set(e.pointerId,e);
      setZoom(desiredZoom*distance/Math.max(1,pinch()));
    }else{
      yaw-=dx*.008;
      pitch=T.MathUtils.clamp(pitch+dy*.008,-1.42,1.42);
      pointers.set(e.pointerId,e);
    }
  };
  container.onpointercancel=e=>pointers.delete(e.pointerId);
  container.onpointerup=e=>{
    pointers.delete(e.pointerId);
    const box=rect();
    const ray=new T.Raycaster();
    ray.setFromCamera({x:2*(e.x-box.left)/box.width-1,y:1-2*(e.y-box.top)/box.height},camera);
    if(moved<6 && ray.intersectObjects(hitObjects()).length)enter();
  };
  const target=new T.Vector3(),screen=new T.Vector3();
  let last=performance.now(),slow=0;
  // Only reduce resolution for sustained slow rendering, never on a single pause.
  const lowLimit=.72;
  function frame(now){
    if(!container.offsetWidth || document.hidden){last=now;requestAnimationFrame(frame);return}
    const frameTime=(now-last)/1000;
    const dt=Math.min(.08,frameTime);
    slow=frameTime>.043 && frameTime<.25?slow+1:Math.max(0,slow-1);
    if(slow>=35 && renderer.getPixelRatio()>lowLimit){
      renderer.setPixelRatio(Math.max(lowLimit,renderer.getPixelRatio()*.8));
      slow=0;
    }
    reveal=Math.min(1,reveal+dt*.42);
    const ease=reveal*reveal*(3-2*reveal);
    const binary=system===2;
    last=now;
    progress=T.MathUtils.clamp(progress+(close?1:-1)*dt/1.65,0,1);
    focus=progress**3*(10-15*progress+6*progress**2);
    zoom=T.MathUtils.damp(zoom,desiredZoom,7,dt);
    if(drift)yaw+=dt*.062;
    if(!tag.matches(':hover'))angle+=dt*(binary ? .32 : .087*(1-focus));
    planet.position.set(4*Math.cos(angle),0,4*Math.sin(angle)).add(star);
    planet.rotation.y+=dt*.14;
    target.set(0,-.24,0).lerp(planet.position,focus);
    orbit.visible=!binary&&focus<.35;
    if(binary){
      for(const [i,{disk,halo}] of pair.entries()){
        const r=i?-1.18:.74;
        disk.position.set(r*Math.cos(angle),.09*r*Math.sin(angle),r*Math.sin(angle)).add(center);
        halo.position.copy(disk.position);
        disk.rotation.y+=dt*.1;
      }
      target.copy(star).lerp(center,ease*.46+.54*focus);
    }
    const wide=Math.max(9,8/camera.aspect);
    const distance=T.MathUtils.lerp(binary?T.MathUtils.lerp(3.6,wide,ease):wide,
      binary?Math.max(6,5.5/camera.aspect):Math.max(1.96,1.7/camera.aspect),focus)*zoom;
    const viewYaw=yaw+focus*approachYaw;
    camera.position.setFromSphericalCoords(distance,Math.PI/2-pitch+(binary ? .35 : 0),viewYaw).add(target);
    camera.lookAt(target);
    corona.scale.setScalar(6.5+.09*Math.sin(now*.002));
    updateSky(now*.001);
    renderer.render(scene,camera);
    screen.copy(binary?center:planet.position).project(camera);
    if(!tag.matches(':hover'))tag.style.left=(screen.x+1)*50+'%';
    if(!tag.matches(':hover'))tag.style.top=(1-screen.y)*50+10+'%';
    tag.style.visibility=screen.z>1||(binary&&ease<.86)?'hidden':'visible';
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  return (active,id,temp)=>{
    if(id!==system){
      system=id;reveal=progress=focus=yaw=0;pitch=.38;angle=.33;
      zoom=1;close=false;
      orbit.material=id===1?dashed:solid;
      planet.visible=id!==2;
      planet.material.uniforms.variant.value=id===1?1:0;
      for(const s of pair)s.disk.visible=s.halo.visible=id===2;
      const warmth=T.MathUtils.clamp((6500-temp)/2500,0,1);
      sun.material.uniforms.tint.value.set(1,.98-.24*warmth,.94-.48*warmth);
      corona.material.color.setRGB(1,.98-.35*warmth,.91-.46*warmth);
    }
    if(active && close)return;
    stopTour();
    close=active;
    desiredZoom=1;
    if(active){
      approachYaw=system===2?-yaw:Math.atan2(Math.sin(-angle-.6-yaw),Math.cos(-angle-.6-yaw));
    }else{
      approachYaw+=yaw;
      yaw=0;
      pitch=.38;
    }
    // Approach the illuminated hemisphere along the shortest arc.

    if(!active && !progress){angle=.33;reveal=0;}
  };
}
