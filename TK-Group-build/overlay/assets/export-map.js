'use strict';
/* This enhancement does not own routing/selection. app.js activates the canonical SVG
   points and list; this module adds filtering and a lazy native WebGL geographic layer.
   No external dependency, requests, animation or route inference. */
(() => {
  const VERTEX = `attribute vec2 a_pos;
    varying vec2 uv;
    void main(){uv=(a_pos+1.0)*0.5;gl_Position=vec4(a_pos,0.0,1.0);}`;
  const FRAGMENT = `precision mediump float;
    uniform sampler2D u_land;
    uniform vec2 u_marker;
    uniform float u_aspect;
    varying vec2 uv;
    void main(){
      float mask=texture2D(u_land,uv).a;
      vec3 ocean=mix(vec3(0.035,0.135,0.11),vec3(0.085,0.23,0.19),uv.y);
      vec3 land=mix(vec3(0.16,0.33,0.26),vec3(0.28,0.43,0.33),uv.y);
      // Gentle shading joins the real land mask rather than distorting geography.
      vec3 color=mix(ocean,land,mask);
      vec2 d=(uv-u_marker)*vec2(u_aspect,1.0);
      float r=length(d);
      float glow=1.0-smoothstep(0.015,0.090,r);
      float ring=(1.0-smoothstep(0.003,0.008,abs(r-0.032)))*0.30;
      color=mix(color,vec3(0.83,0.69,0.40),clamp(glow*0.23+ring,0.0,0.43));
      gl_FragColor=vec4(color,1.0);
    }`;
  function makeShader(gl, type, source) {
    const shader=gl.createShader(type); if(!shader)throw new Error('WebGL shader unavailable');
    gl.shaderSource(shader,source); gl.compileShader(shader);
    if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS)){gl.deleteShader(shader);throw new Error('WebGL shader unavailable');}
    return shader;
  }
  document.querySelectorAll('[data-export-map]').forEach(map => {
    const stage=map.querySelector('.export-map-stage'), svg=stage?.querySelector('svg'), canvas=stage?.querySelector('.export-map-gl'), gpu=stage?.querySelector('.export-map-gpu');
    const filters=map.querySelector('.export-filters');
    if(!stage||!svg||!canvas||!gpu||!filters)return;
    const groupButtons=[...filters.querySelectorAll('[data-map-filter]')];
    const points=[...svg.querySelectorAll('[data-map-route]')];
    const panels=[...map.querySelectorAll('[data-map-panel]')];
    const routeButtons=[...map.querySelectorAll('[data-route]')];
    const vb=svg.viewBox.baseVal;
    let renderer=null, requested=false, observer=null;
    let frame=0;
    stage.dataset.renderer='svg';
    const fallback=()=>{stage.classList.remove('gl-ready');canvas.hidden=true;stage.dataset.renderer='svg';renderer=null;};
    function draw(){
      if(!renderer)return;
      try{
        const {gl,display,program,buffer,texture,aPos,uLand,uMarker,uAspect}=renderer;
        if(gl.isContextLost()){fallback();return;}
        const box=stage.getBoundingClientRect();
        if(box.width<1||box.height<1)return;
        const scale=Math.min(window.devicePixelRatio||1,1.75,1440/box.width);
        const w=Math.max(1,Math.round(box.width*scale)),h=Math.max(1,Math.round(box.height*scale));
        if(gpu.width!==w||gpu.height!==h){gpu.width=w;gpu.height=h;}
        if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
        const current=points.find(p=>p.getAttribute('aria-pressed')==='true'&&!p.hasAttribute('hidden'));
        const x=current?Number(current.getAttribute('cx'))/vb.width:-10;
        const y=current?1-Number(current.getAttribute('cy'))/vb.height:-10;
        gl.viewport(0,0,w,h);
        // Preserve a stable static framebuffer when the map is partially visible
        // and later exposed by scroll; clearing to ocean also protects compositor edges.
        gl.clearColor(0.035,0.135,0.11,1);gl.clear(gl.COLOR_BUFFER_BIT);gl.useProgram(program);
        gl.bindBuffer(gl.ARRAY_BUFFER,buffer); gl.enableVertexAttribArray(aPos); gl.vertexAttribPointer(aPos,2,gl.FLOAT,false,0,0);
        gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texture);gl.uniform1i(uLand,0);
        gl.uniform2f(uMarker,x,y);gl.uniform1f(uAspect,w/h);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
        if(gl.getError()!==gl.NO_ERROR)throw new Error('WebGL drawing failed');
        // Present the complete native-GPU frame via a retained 2D canvas. This avoids
        // partial-viewport WebGL compositor clipping on scroll (older Chromium/WebKit).
        // It is not a second geographic renderer: every pixel originates in the shader.
        gl.flush();display.clearRect(0,0,w,h);display.drawImage(gpu,0,0,w,h);
        canvas.hidden=false;stage.classList.add('gl-ready');stage.dataset.renderer='webgl';
      }catch(_){fallback();}
    }
    const redraw=()=>{if(renderer&&!frame)frame=requestAnimationFrame(()=>{frame=0;draw();});};
    function init(){
      if(requested)return;requested=true;
      let gl;
      try{
        // Native WebGL, zero persistent RAF, no heavy libraries. A 1x land mask suffices.
        const display=canvas.getContext('2d');if(!display)return;
        gl=gpu.getContext('webgl',{alpha:false,antialias:false,depth:false,stencil:false,preserveDrawingBuffer:true})||gpu.getContext('experimental-webgl',{alpha:false,antialias:false,depth:false,stencil:false,preserveDrawingBuffer:true});
        if(!gl||typeof Path2D!=='function')return;
        const raster=document.createElement('canvas');raster.width=vb.width;raster.height=vb.height;
        const ctx=raster.getContext('2d');if(!ctx)throw new Error('Rasterization unavailable');
        ctx.fillStyle='#fff';ctx.fill(new Path2D(svg.querySelector('.land').getAttribute('d')),'evenodd');
        const vs=makeShader(gl,gl.VERTEX_SHADER,VERTEX),fs=makeShader(gl,gl.FRAGMENT_SHADER,FRAGMENT),program=gl.createProgram();
        if(!program)throw new Error('WebGL program unavailable');
        gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program);gl.deleteShader(vs);gl.deleteShader(fs);
        if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error('WebGL program unavailable');
        const buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
        const texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);
        gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,raster);
        renderer={gl,display,program,buffer,texture,aPos:gl.getAttribLocation(program,'a_pos'),uLand:gl.getUniformLocation(program,'u_land'),uMarker:gl.getUniformLocation(program,'u_marker'),uAspect:gl.getUniformLocation(program,'u_aspect')};
        draw();
      }catch(_){fallback();}
    }
    // Group filtering is independent of WebGL availability.
    const filter=(group)=>{
      groupButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mapFilter===group)));
      svg.querySelectorAll('[data-map-group]').forEach(el=>el.toggleAttribute('hidden',group!=='all'&&el.dataset.mapGroup!==group));
      panels.forEach(p=>p.hidden=group!=='all'&&p.dataset.mapPanel!==group);
      const active=routeButtons.find(b=>b.getAttribute('aria-pressed')==='true');
      if(!active||active.closest('[data-map-panel]')?.hidden)routeButtons.find(b=>!b.closest('[data-map-panel]')?.hidden)?.click();
      redraw();
    };
    groupButtons.forEach(b=>b.addEventListener('click',()=>filter(b.dataset.mapFilter)));
    filters.hidden=false;
    const mutation=new MutationObserver(redraw);
    points.forEach(p=>mutation.observe(p,{attributes:true,attributeFilter:['aria-pressed','hidden']}));
    if('ResizeObserver' in window)new ResizeObserver(redraw).observe(stage);else window.addEventListener('resize',redraw,{passive:true});
    gpu.addEventListener('webglcontextlost',e=>{e.preventDefault();fallback();});
    gpu.addEventListener('webglcontextrestored',()=>{requested=false;init();});
    // Only pages containing the map load this small script; GPU starts near the viewport.
    if('IntersectionObserver' in window){
      observer=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){observer.disconnect();init();}},{rootMargin:'240px'});
      observer.observe(stage);
    }else init();
  });
})();
