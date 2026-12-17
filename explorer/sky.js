import * as T from './three.js';

// Point sprites use one draw call. Distance varies so a camera move shifts nearer stars more.
export function sky(scene, sun) {
  const clock = {value:0};
  const positions=[], properties=[];
  for(let i=0;i<13000;i++){
    const point=new T.Vector3().randomDirection();
    if(i%3===0){
      point.y=point.y*.15 + .33*point.x - .22;
      point.normalize();
    }
    point.multiplyScalar(39+Math.random()*103);
    positions.push(...point.toArray());
    properties.push(Math.random()**6,Math.random(),Math.random()*6.28);
  }
  const geometry=new T.BufferGeometry();
  geometry.setAttribute('position',new T.Float32BufferAttribute(positions,3));
  geometry.setAttribute('kind',new T.Float32BufferAttribute(properties,3));
  const dust=new T.ShaderMaterial({
    transparent:true, depthWrite:false, blending:T.AdditiveBlending,
    uniforms:{clock},
    vertexShader:`
      attribute vec3 kind;
      varying vec3 tint;
      uniform float clock;
      void main(){
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
        gl_PointSize=1.9+kind.x*9.;
        tint=mix(vec3(.48,.73,1.),vec3(1.,.84,.67),kind.y)
             *(.36+kind.x*1.3)*(.93+.12*sin(clock*(.45+kind.y)+kind.z));
      }`,
    fragmentShader:`
      varying vec3 tint;
      void main(){
        vec2 uv=gl_PointCoord-.5;
        float r=dot(uv,uv);
        gl_FragColor=vec4(tint,exp(-115.*r)+.22*exp(-17.*r)+.08*exp(-80.*abs(uv.x*uv.y)-15.*r));
      }`
  });
  scene.add(new T.Points(geometry,dust));
  // A tiled noise map gives the photosphere detail without per-pixel noise loops.
  const samples=crypto.getRandomValues(new Uint8Array(256*256));
  const grain=new T.DataTexture(samples,256,256,T.RedFormat);
  grain.wrapS=grain.wrapT=T.RepeatWrapping;
  grain.magFilter=T.LinearFilter;
  grain.minFilter=T.LinearMipMapLinearFilter;
  grain.generateMipmaps=true;
  grain.needsUpdate=true;
  // A faint, distant band. Reuse the noise texture across the whole scene.
  const veil=new T.Mesh(new T.SphereGeometry(155,48,24),new T.ShaderMaterial({
    side:T.BackSide,depthWrite:false,transparent:true,blending:T.AdditiveBlending,
    uniforms:{grain:{value:grain}},
    vertexShader:`varying vec3 dir;
      void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform sampler2D grain; varying vec3 dir;
      void main(){
        vec3 n=normalize(dir);
        vec2 p=vec2(n.x+.32*n.z,n.y-.33*n.x+.22);
        float f=texture2D(grain,p*.032).r;
        float g=texture2D(grain,p*.13+.015*f).r;
        float h=texture2D(grain,p*.48).r;
        float band=abs(p.y+.09*(f-.5)+.026*g);
        float haze=exp(-8.*band)*(.14+.8*f*g+.16*h);
        gl_FragColor=vec4(mix(vec3(.04,.21,.40),vec3(.26,.16,.37),f),haze*.59);
      }`
  }));
  scene.add(veil);
  sun.material.dispose();
  sun.material=new T.ShaderMaterial({
    uniforms:{clock, tint:{value:new T.Vector3(1,.95,.87)}, grain:{value:grain}},
    vertexShader:`
      varying vec3 n;
      varying vec2 coord;
      void main(){
        n=normalMatrix*normal;
        coord=uv;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec3 n;
      varying vec2 coord;
      uniform sampler2D grain; uniform vec3 tint;
      uniform float clock;
      void main(){
        vec2 p=coord*vec2(2.,1.);
        float t=clock*.003;
        float cells=texture2D(grain,p*.27+t).r;
        float fine=texture2D(grain,p*1.54+cells*.009-t).r;
        float limb=pow(abs(normalize(n).z),.42);
        float plume=texture2D(grain,p*.069-t*.6+cells*.0018).r;
        float heat=.36*limb+.35*cells+.35*fine+.22*plume;
        float edge=1.-smoothstep(.18,.94,limb);
        gl_FragColor=vec4(tint*mix(vec3(.82,.38,.19),vec3(1.22,1.16,1.11),smoothstep(.24,1.03,heat))*(1.-.25*edge),1.);
      }`
  });
  return seconds=>{clock.value=seconds};
}
