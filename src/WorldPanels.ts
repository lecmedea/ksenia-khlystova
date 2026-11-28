import * as T from 'three';

export const PANEL_LAYOUT = Object.freeze({
  previousGapInHeights: 0.5,
  gapMultiplier: 2,
  gapInHeights: 1,
  centerPitchInHeights: 2,
  angularPitch: 0.58,
  orbitRadius: 1.85,
  start: 0.14,
  chapterDuration: 0.145,
  maxViewportArea: 0.05,
});

// These are the camera/object CSS transforms used by Three.js CSS3DRenderer.
// Keeping the elements in React's tree avoids reparenting or duplicated links.
function cssCamera(m:T.Matrix4){
  const e=[...m.elements];for(const i of [1,5,9,13])e[i]=-e[i];
  return `matrix3d(${e.map(n=>Math.abs(n)<1e-10?0:n).join(',')})`;
}
function cssObject(m:T.Matrix4){
  const e=[...m.elements];for(const i of [4,5,6,7])e[i]=-e[i];
  return `translate(-50%,-50%) matrix3d(${e.map(n=>Math.abs(n)<1e-10?0:n).join(',')})`;
}
function quad(camera:T.Camera,m:T.Matrix4,width:number,height:number){
  return [[-1,-1],[1,-1],[1,1],[-1,1]].map(([x,y])=>new T.Vector3(x*width/2,y*height/2,0).applyMatrix4(m).project(camera));
}
function area(points:T.Vector3[],w:number,h:number){
  let sum=0;for(let i=0;i<4;i++){const a=points[i],b=points[(i+1)%4];sum+=a.x*b.y-b.x*a.y}return Math.abs(sum)*w*h/8;
}
export function createWorldPanels(){
  const viewport=document.getElementById('spatial-panel-viewport');
  const cameraElement=document.getElementById('spatial-panel-camera');
  const elements=Array.from(document.querySelectorAll<HTMLElement>('.chapter'));
  const objects=elements.map(()=>new T.Object3D());
  const temp=new T.Vector3();
  if(viewport)viewport.dataset.spatial='ready';
  return {
    update(camera:T.PerspectiveCamera,p:number,targetY:number){
      if(!viewport||!cameraElement)return;
      const w=innerWidth,h=innerHeight,mobile=w<760;
      const fov=camera.projectionMatrix.elements[5]*h/2;
      camera.updateMatrixWorld();
      cameraElement.style.width=w+'px';cameraElement.style.height=h+'px';
      cameraElement.style.transform=`perspective(${fov}px) translateZ(${fov}px) ${cssCamera(camera.matrixWorldInverse)} translate(${w/2}px,${h/2}px)`;
      const phase=(p-PANEL_LAYOUT.start)/PANEL_LAYOUT.chapterDuration;
      const orbit=Math.atan2(camera.position.x,camera.position.z);
      const width=mobile?210:310,height=mobile?70:104;
      const focusDistance=Math.hypot(camera.position.x,camera.position.z)-PANEL_LAYOUT.orbitRadius*Math.cos(.72);
      const scale=focusDistance/fov;
      const cameraRadius=Math.hypot(camera.position.x,camera.position.z);
      const nextDepth=cameraRadius-PANEL_LAYOUT.orbitRadius*Math.cos(.72+PANEL_LAYOUT.angularPitch);
      const depthRatio=nextDepth/focusDistance;
      // Perspective makes the next plane smaller. Compensate so its clear gap,
      // measured at the front chapter, is one full projected panel height.
      const pitch=height*scale*(PANEL_LAYOUT.gapInHeights*depthRatio+.5*(1+depthRatio));
      elements.forEach((el,i)=>{
        const relative=i-phase,theta=orbit+.72+relative*PANEL_LAYOUT.angularPitch;
        const object=objects[i];
        object.position.set(Math.sin(theta)*PANEL_LAYOUT.orbitRadius,targetY-relative*pitch,Math.cos(theta)*PANEL_LAYOUT.orbitRadius);
        object.rotation.set(0,theta,0);object.scale.setScalar(scale);object.updateMatrixWorld();
        let points=quad(camera,object.matrixWorld,width,height),projectedArea=area(points,w,h);
        const maxArea=w*h*PANEL_LAYOUT.maxViewportArea;
        if(projectedArea>maxArea){object.scale.multiplyScalar(Math.sqrt(maxArea/projectedArea)*.98);object.updateMatrixWorld();points=quad(camera,object.matrixWorld,width,height);projectedArea=area(points,w,h)}
        temp.copy(object.position).project(camera);
        const facing=Math.cos(theta-orbit),edge=T.MathUtils.smoothstep(facing,.12,.4);
        const visible=p>.075&&p<.90&&Math.abs(relative)<4&&temp.z>-1&&temp.z<1&&edge>.01;
        el.style.transform=cssObject(object.matrixWorld);
        el.style.opacity=visible?String(edge):'0';el.style.visibility=visible?'visible':'hidden';
        el.style.pointerEvents=visible?'auto':'none';el.inert=!visible;
        el.dataset.worldPosition=object.position.toArray().map(n=>n.toFixed(4)).join(',');
        el.dataset.orbit=theta.toFixed(4);el.dataset.projectedArea=projectedArea.toFixed(2);
        el.dataset.gapInHeights=String(PANEL_LAYOUT.gapInHeights);
      });
    },
    dispose(){if(viewport)delete viewport.dataset.spatial;elements.forEach(el=>{el.removeAttribute('style');el.inert=false})},
  };
}
