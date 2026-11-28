import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {DRACOLoader} from 'three/addons/loaders/DRACOLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {clone as cloneHierarchy} from 'three/addons/utils/SkeletonUtils.js';
import {createWorldPanels} from './WorldPanels';

type VolumeReport={flowerCount:number;outsideBotanicalVertices:number;boundaryEdges:number;dustPoints:number[][];flowerCenters:number[][]};
type Flight={root:T.Group;model:T.Object3D;mixer:T.AnimationMixer;phase:number;radius:number;y:number};
const smooth=(a:number,b:number,p:number)=>T.MathUtils.smoothstep(p,a,b);
function seeded(seed:number){return()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t^=t+Math.imul(t^t>>>7,61|t);return((t^t>>>14)>>>0)/4294967296}}

export function createUniverse(canvas:HTMLCanvasElement,onProgress:(n:number)=>void,onReady:()=>void,onError:()=>void){
  let mobile=innerWidth<760,renderer:T.WebGLRenderer;
  try{renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:!mobile,powerPreference:'high-performance'});}catch{onError();onReady();return{setProgress(_p:number){},setCalm(_c:boolean){},dispose(){}}}
  renderer.setPixelRatio(Math.min(devicePixelRatio,mobile?1:1.25));renderer.setSize(innerWidth,innerHeight);
  renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1;
  renderer.info.autoReset=false;
  const scene=new T.Scene();scene.fog=new T.FogExp2('#06373a',.018);
  const camera=new T.PerspectiveCamera(mobile?49:42,innerWidth/innerHeight,.06,150);
  const pmrem=new T.PMREMGenerator(renderer),studio=new RoomEnvironment();const environment=pmrem.fromScene(studio,.035);scene.environment=environment.texture;studio.dispose();
  scene.add(new T.HemisphereLight('#b7f1ee','#111525',.7));
  const key=new T.DirectionalLight('#f2ffff',2.2);key.position.set(-3,9,5);scene.add(key);
  const rim=new T.DirectionalLight('#b5f5f1',2.5);rim.position.set(4,7,-4);scene.add(rim);
  const roseLight=new T.PointLight('#eab2ca',1.2,6,2);roseLight.position.set(0,5.25,.1);scene.add(roseLight);
  const world=new T.Group(),woman=new T.Group(),rootNetwork=new T.Group(),atmosphere=new T.Group();
  world.name='Enchanted forest';woman.name='One continuous glass body and one interior garden';rootNetwork.name='Underground roots';scene.add(world,woman,rootNetwork,atmosphere);
  let ready=false,stopped=false,needsRender=true,progress=0,current=0,calm=false,frame=0,lastFrame=0,lastTime=performance.now(),time=0;
  const panels=createWorldPanels();const random=seeded(410);
  const base=import.meta.env.BASE_URL;
  const asset=(name:string)=>base+'assets/'+name+'?v=reference-volume-3';
  const manager=new T.LoadingManager();manager.onProgress=(_u,n,total)=>{if(!stopped)onProgress(Math.min(88,n/total*88))};
  const draco=new DRACOLoader(manager).setDecoderPath(base+'assets/draco/');const loader=new GLTFLoader(manager).setDRACOLoader(draco),textures=new T.TextureLoader(manager);
  let forest:T.Object3D|null=null,backdrop:T.Mesh<T.SphereGeometry,T.MeshBasicMaterial>|null=null;
  const forestMaterials:T.MeshStandardMaterial[]=[],botanicalMaterials:T.MeshStandardMaterial[]=[],flights:Flight[]=[];
  const glass=new T.MeshPhysicalMaterial({name:'Clear optical crystal — no surface imagery',color:'#f6ffff',metalness:0,roughness:.025,transmission:1,opacity:1,transparent:false,thickness:.15,ior:1.46,attenuationColor:new T.Color('#c4fff0'),attenuationDistance:4,clearcoat:1,clearcoatRoughness:.035,envMapIntensity:1.15,dispersion:.035,side:T.FrontSide,fog:false});
  const spriteCanvas=document.createElement('canvas');spriteCanvas.width=spriteCanvas.height=64;
  const ctx=spriteCanvas.getContext('2d')!,gradient=ctx.createRadialGradient(32,32,0,32,32,32);
  gradient.addColorStop(0,'rgba(255,255,255,1)');gradient.addColorStop(.15,'rgba(255,255,255,.9)');gradient.addColorStop(.5,'rgba(255,255,255,.18)');gradient.addColorStop(1,'rgba(255,255,255,0)');ctx.fillStyle=gradient;ctx.fillRect(0,0,64,64);
  const sprite=new T.CanvasTexture(spriteCanvas);
  const count=mobile?450:900,fireflyPositions=new Float32Array(count*3),fireflyColors=new Float32Array(count*3);
  for(let i=0;i<count;i++){fireflyPositions[i*3]=(random()-.5)*24;fireflyPositions[i*3+1]=random()*12-3;fireflyPositions[i*3+2]=(random()-.5)*24;new T.Color().setHSL(.12+random()*.45,.65,.7).toArray(fireflyColors,i*3)}
  const fireflyGeometry=new T.BufferGeometry();fireflyGeometry.setAttribute('position',new T.BufferAttribute(fireflyPositions,3));fireflyGeometry.setAttribute('color',new T.BufferAttribute(fireflyColors,3));
  const fireflyMaterial=new T.PointsMaterial({map:sprite,vertexColors:true,size:.09,transparent:true,opacity:.7,blending:T.AdditiveBlending,depthWrite:false});
  const fireflies=new T.Points(fireflyGeometry,fireflyMaterial);atmosphere.add(fireflies);
  let dust:T.Points<T.BufferGeometry,T.PointsMaterial>|null=null,dustSource:Float32Array|null=null;
  const pointer=new T.Vector2();
  function updateCamera(p:number){
    const orbit=p*Math.PI*4;let y=7.35-p*8.75;
    if(mobile)y-=.58*(1-smooth(.015,.18,p));
    const r=(mobile?5.15:4.15)+Math.sin(p*Math.PI)*(mobile?.8:1.0)+Math.max(0,p-.87)*22;
    camera.position.set(Math.sin(orbit)*r,y+.12,Math.cos(orbit)*r);camera.lookAt(0,y,0);
    if(!calm&&!matchMedia('(pointer:coarse)').matches){camera.rotateY(pointer.x*.008);camera.rotateX(pointer.y*.006)}
    camera.updateMatrixWorld();return y;
  }
  updateCamera(0);
  function pointerMove(e:PointerEvent){pointer.set((e.clientX/innerWidth-.5)*2,(e.clientY/innerHeight-.5)*2);needsRender=true}
  function resize(){mobile=innerWidth<760;renderer.setSize(innerWidth,innerHeight);camera.aspect=innerWidth/innerHeight;camera.fov=mobile?49:42;camera.updateProjectionMatrix();needsRender=true}
  window.addEventListener('pointermove',pointerMove,{passive:true});window.addEventListener('resize',resize);
  function contextLost(e:Event){e.preventDefault();onError();ready=false}
  canvas.addEventListener('webglcontextlost',contextLost);
  async function load(){
    try{
      const [forestMap,body,forestAsset,roots,butterfly,volume]=await Promise.all([
        textures.loadAsync(base+'assets/forest.webp'),loader.loadAsync(asset('woman-blender.glb')),loader.loadAsync(asset('forest-blender.glb')),loader.loadAsync(asset('roots-blender.glb')),loader.loadAsync(asset('butterfly-user.glb')),fetch(asset('botanical-volume.json')).then(r=>{if(!r.ok)throw Error('Volume layout unavailable');return r.json() as Promise<VolumeReport>}),
      ]);
      if(stopped)return;
      forestMap.colorSpace=T.SRGBColorSpace;
      backdrop=new T.Mesh(new T.SphereGeometry(55,48,24),new T.MeshBasicMaterial({map:forestMap,side:T.BackSide,color:'#86c7c2',fog:false}));backdrop.position.y=5;world.add(backdrop);
      let shells=0,surfaceMaps=0;
      body.scene.traverse(o=>{
        if(!(o instanceof T.Mesh))return;
        const originals=Array.isArray(o.material)?o.material:[o.material];
        const materials=originals.map((original:T.MeshStandardMaterial)=>{
          if(original.name.toLowerCase().includes('reference face')){return new T.MeshBasicMaterial({name:original.name,map:original.map,vertexColors:true,transparent:true,depthWrite:false,side:T.FrontSide,toneMapped:false})}
          if(original.name.toLowerCase().includes('optical crystal')){shells++;if(original.map)surfaceMaps++;return glass}
          original.metalness=0;original.roughness=.43;original.side=T.DoubleSide;original.envMapIntensity=.45;original.emissiveIntensity=.05;
          botanicalMaterials.push(original);return original;
        });
        o.material=materials.length===1?materials[0]:materials;
      });
      if(!shells||surfaceMaps||volume.outsideBotanicalVertices||volume.boundaryEdges)throw Error('Invalid closed glass volume');
      woman.add(body.scene);
      canvas.dataset.model='blender-volume';canvas.dataset.flowerCount=String(volume.flowerCount);canvas.dataset.outsideFlowers=String(volume.outsideBotanicalVertices);canvas.dataset.surfaceMaps=String(surfaceMaps);
      forest=forestAsset.scene;
      forest.traverse(o=>{if(o instanceof T.Mesh){for(const m of Array.isArray(o.material)?o.material:[o.material])if(m instanceof T.MeshStandardMaterial){m.transparent=true;m.envMapIntensity=.35;forestMaterials.push(m)}}});world.add(forest);
      roots.scene.traverse(o=>{if(o instanceof T.Mesh)o.material=new T.MeshBasicMaterial({color:'#5fe4bb',transparent:true,opacity:.28,depthWrite:false,blending:T.AdditiveBlending})});roots.scene.scale.set(.65,1,.65);rootNetwork.add(roots.scene);
      const dustCount=mobile?450:volume.dustPoints.length,dustPositions=new Float32Array(dustCount*3),dustColors=new Float32Array(dustCount*3);
      for(let i=0;i<dustCount;i++){dustPositions.set(volume.dustPoints[i],i*3);new T.Color().setHSL(random(),.8,.72).toArray(dustColors,i*3)}
      dustSource=dustPositions.slice();const geometry=new T.BufferGeometry();geometry.setAttribute('position',new T.BufferAttribute(dustPositions,3));geometry.setAttribute('color',new T.BufferAttribute(dustColors,3));
      dust=new T.Points(geometry,new T.PointsMaterial({map:sprite,vertexColors:true,size:.04,transparent:true,opacity:.4,blending:T.AdditiveBlending,depthWrite:false}));woman.add(dust);
      // Clone the user's real hierarchy and play the supplied clips, never substitute wings.
      const bounds=new T.Box3().setFromObject(butterfly.scene),size=bounds.getSize(new T.Vector3()),center=bounds.getCenter(new T.Vector3());
      const insectScale=.48/Math.max(size.x,size.y,size.z);
      for(let i=0;i<(mobile?4:8);i++){
        const root=new T.Group(),model=cloneHierarchy(butterfly.scene);model.scale.setScalar(insectScale);model.position.copy(center).multiplyScalar(-insectScale);root.add(model);atmosphere.add(root);
        const mixer=new T.AnimationMixer(model);mixer.timeScale=2.2;butterfly.animations.forEach(clip=>mixer.clipAction(clip).play());mixer.setTime(i*.13+.18);
        flights.push({root,model,mixer,phase:i*2.399,radius:8+random()*5,y:1+random()*7.5});
      }
      canvas.dataset.butterfly='user-blend';canvas.dataset.butterflyClips=String(butterfly.animations.length);
      onProgress(94);await renderer.compileAsync(scene,camera);if(stopped)return;
      ready=true;needsRender=true;current=progress;update(0);onProgress(100);onReady();
    }catch(error){if(!stopped){console.error('Universe asset load failed',error);onError();onReady()}}
  }
  const day=new T.Color('#99d5c9'),night=new T.Color('#6e79b1'),sunrise=new T.Color('#d7ba98');
  function update(dt:number){
    const p=T.MathUtils.clamp(current,0,1),targetY=updateCamera(p);
    panels.update(camera,p,targetY);
    if(backdrop){backdrop.rotation.y=p*.12;backdrop.material.color.copy(p<.65?day.clone().lerp(night,p/.65):night.clone().lerp(sunrise,(p-.65)/.35))}
    if(forest){forest.visible=p<.92;const opacity=1-smooth(.80,.92,p);forestMaterials.forEach(m=>{m.opacity=opacity})}
    rootNetwork.visible=p>.78;roseLight.intensity=1.2+p*2.4;botanicalMaterials.forEach(m=>{m.emissiveIntensity=.05+p*.16});
    if(dust){dust.material.opacity=.3+p*.6;dust.material.size=.035+p*.015}
    if(!calm){time+=dt;fireflies.rotation.y=time*.008;if(dust&&dustSource){const positions=dust.geometry.getAttribute('position') as T.BufferAttribute;for(let i=0;i<positions.count;i++){positions.setXYZ(i,dustSource[i*3]+Math.sin(time*.6+i)*.006,dustSource[i*3+1]+Math.cos(time*.5+i)*.006,dustSource[i*3+2]+Math.sin(time*.7+i)*.006)}positions.needsUpdate=true}woman.scale.setScalar(1+Math.sin(time*.75)*.001)}
    flights.forEach((f,i)=>{const a=f.phase+time*.12;f.root.position.set(Math.cos(a)*f.radius,f.y+Math.sin(time*.7+i)*.24,Math.sin(a)*f.radius);f.root.rotation.y=-a+Math.PI/2;f.root.visible=p<.88;if(!calm)f.mixer.update(dt*.9)});
    renderer.info.reset();renderer.render(scene,camera);
    canvas.dataset.progress=p.toFixed(3);canvas.dataset.drawcalls=String(renderer.info.render.calls);canvas.dataset.triangles=String(renderer.info.render.triangles);canvas.dataset.ready=String(ready);needsRender=false;
  }
  function render(now=performance.now()){
    if(stopped)return;frame=requestAnimationFrame(render);
    const elapsed=now-lastTime;lastTime=now;if(document.hidden||!ready)return;
    if(now-lastFrame<(mobile?32:15))return;
    const dt=Math.min((now-lastFrame)/1000,.033);lastFrame=now;
    if(calm&&!needsRender)return;
    current+=(progress-current)*(calm?1:1-Math.exp(-7*Math.max(dt,.001)));
    update(dt);void elapsed;
  }
  load();render();
  return {
    setProgress(p:number){progress=T.MathUtils.clamp(p,0,1);needsRender=true},
    setCalm(c:boolean){calm=c;needsRender=true},
    dispose(){
      stopped=true;cancelAnimationFrame(frame);window.removeEventListener('resize',resize);window.removeEventListener('pointermove',pointerMove);canvas.removeEventListener('webglcontextlost',contextLost);panels.dispose();
      flights.forEach(f=>{f.mixer.stopAllAction();f.mixer.uncacheRoot(f.model)});
      const geometries=new Set<T.BufferGeometry>(),materials=new Set<T.Material>(),maps=new Set<T.Texture>();
      scene.traverse(o=>{if(o instanceof T.Mesh||o instanceof T.Points){geometries.add(o.geometry);(Array.isArray(o.material)?o.material:[o.material]).forEach((m:T.Material)=>materials.add(m))}});
      materials.forEach(m=>{Object.values(m).forEach(v=>{if(v instanceof T.Texture)maps.add(v)})});geometries.forEach(g=>g.dispose());materials.forEach(m=>m.dispose());maps.forEach(t=>t.dispose());sprite.dispose();environment.dispose();pmrem.dispose();draco.dispose();renderer.dispose();
    },
  };
}
