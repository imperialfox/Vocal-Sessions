/* Vocal Sessions · gradient.js
   The moving gradient behind the Song page's big head on an iPhone held upright (Q98). Five soft sheets of colour lie over
   each other. Each has one edge that is crisp in places and soft in others, and fades away behind it, which makes the folds.
   - The colours are the song's own (--c) and its four companions (--c-deep, --c-pale, --c-by, --c-by2), typed with the other
     song colours at the top of app.css. The same song always has the same arrangement, and another song has its own.
   - The folds fade out above the song's name, over the still blend of the same colours that .sphead and the small head
     share (app.css). Over the first MELT px of scroll they melt into it, so the big head and the small one are one colour.
   - It moves only while the big head shows: not once it has melted, under a sheet, during a recording, with the app hidden,
     or with Reduce Motion or motion off (one still picture). When it's still, nothing runs at all.
   - One canvas for the app's whole life, put back into each new head after a redraw, so it never starts again. With no
     WebGL there's only the still blend.
   songpage.js calls GRADIENT.sync() after every redraw and scroll; zoom.js calls GRADIENT.copy() for its still copies. */
const GRADIENT = (() => {
  const OVER = 140, // px drawn above the top of the page, for a pull down
    MELT = 60, // px of scroll over which it melts
    FPS = 30,
    SCALE = 0.75, // of the screen's points: everything in it is soft, so more would only cost battery
    ARRIVE = 700, // ms it stays still after the page opens, so it matches the copy that slides or zooms in
    EASE = 5; // how fast it gets going and comes to rest, per second (about half a second)
  const VS = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
  const FS = `precision highp float;
uniform vec2 R;uniform float T,S,O,H;uniform vec3 C,D,L,A,B;
// one sheet over u: an edge through 'at' at the angle an, bent by bend. s is how far a point is past the edge, w how soft
// the edge is there, k how fast the sheet fades behind it, m how solid it is
vec3 sheet(vec3 u,vec3 c,vec2 p,vec2 at,float an,float bend,float ph,float k,float m){
  vec2 n=vec2(cos(an),sin(an)),q=p-at;float s=dot(q,n),l=dot(q,vec2(-n.y,n.x));
  s+=bend*sin(l*3.1+ph)+.07*sin(l*6.3-ph*1.3);
  float w=mix(.01,.26,smoothstep(-.55,.95,sin(l*2.3+ph*.7)));
  return mix(u,c,m*smoothstep(-w,w,s)*exp(-max(s,0.)*k));
}
void main(){
  vec2 p=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)/R.x;p.y-=O;
  float t=T,z=S*6.283,y=p.y;
  p+=.05*vec2(sin(p.y*4.+t*.5+z),cos(p.x*3.6-t*.43+z));
  vec3 u=mix(C,D,.5+.42*sin(p.x*2.2+p.y*2.6+t*.37+z));
  u=sheet(u,A,p,vec2(.25+.22*sin(t*.31+z),.25+.16*cos(t*.27)),.6+.7*sin(t*.23+z),.15,t*.5+z,1.5,1.);
  u=sheet(u,L,p,vec2(.55+.3*sin(t*.37+1.7+z),.2+.18*sin(t*.33+z)),2.5+.9*sin(t*.21+2.+z),.13,t*.61+2.+z,3.8,.95);
  u=sheet(u,D,p,vec2(.6+.26*cos(t*.29+z),.32+.2*sin(t*.36+1.)),4.1+.8*sin(t*.26+z),.17,t*.47+4.+z,2.2,1.);
  u=sheet(u,B,p,vec2(.72+.24*sin(t*.34+3.+z),.28+.2*cos(t*.3+z)),.2+1.1*sin(t*.19+1.+z),.14,t*.56+1.+z,2.2,.95);
  u=sheet(u,C,p,vec2(.3+.3*cos(t*.25+2.+z),.42+.15*sin(t*.39+z)),5.4+.7*sin(t*.28+z),.16,t*.52+5.+z,2.6,.85);
  u+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23)))*43758.5)-.5)/200.; // a grain too fine to see, against banding
  float a=1.-smoothstep(H*.5,H*.76,y);
  gl_FragColor=vec4(u*a,a);
}`;
  let cv = null, // the canvas
    gl = null,
    at = null, // the shader's inputs, by name
    none = false, // this device has no WebGL
    drawn = '', // the song, colour and size it was last set up for
    away = true, // its page was closed
    hold = 0, // it stays still until then
    raf = 0,
    last = 0,
    t = 0, // its own time, in seconds
    v = 0, // 0 still, 1 moving at its full pace
    frames = 0;

  function make() {
    cv = document.createElement('canvas');
    cv.className = 'spgrad';
    cv.setAttribute('aria-hidden', 'true');
    drawn = '';
    gl = cv.getContext('webgl', { alpha: true, antialias: false, depth: false, preserveDrawingBuffer: true, powerPreference: 'low-power' });
    if (!gl) return fail();
    // iOS can take the picture away while the app is in the background: the next redraw makes a new one
    const mine = cv;
    mine.addEventListener('webglcontextlost', () => {
      mine.remove();
      if (cv === mine) cv = gl = null;
    });
    const pr = gl.createProgram();
    [
      [gl.VERTEX_SHADER, VS],
      [gl.FRAGMENT_SHADER, FS],
    ].forEach(([kind, src]) => {
      const s = gl.createShader(kind);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      gl.attachShader(pr, s);
    });
    gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return fail();
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const a = gl.getAttribLocation(pr, 'a');
    gl.enableVertexAttribArray(a);
    gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    at = {};
    for (const k of 'RTSOHCDLAB') at[k] = gl.getUniformLocation(pr, k);
  }
  function fail() {
    none = true;
    cv = gl = null;
  }
  // a base colour as three numbers from 0 to 1. They're typed as #rrggbb, or #rgb
  function rgb(name) {
    let h = getComputedStyle(document.body).getPropertyValue(name).trim().slice(1);
    if (h.length === 3) h = h.replace(/./g, '$&$&');
    return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  }
  // where a song's arrangement starts, 0 to 1, from its id
  function seed(id) {
    let h = 7;
    for (const c of String(id)) h = (h * 33 + c.codePointAt(0)) >>> 0;
    return (h % 97) / 97;
  }
  function draw() {
    gl.uniform1f(at.T, t);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    frames++;
  }
  const melted = () => Math.max(0, Math.min(1, window.scrollY / MELT));
  const still = () => !MOTION.on() || MOTION.reduced();
  const moving = () => !document.hidden && !still() && !U.sheet && !rec && melted() < 1 && performance.now() >= hold;

  // after a redraw or a scroll: the canvas in the head on screen, melted as far as the page has scrolled
  function sync() {
    const small = $('spcond'),
      head = small && document.querySelector('#app .sphead:not(.slim)');
    if (small) small.style.setProperty('--melt', melted());
    if (!head) {
      away = true;
      v = 0;
      if (cv) cv.remove();
      return;
    }
    if (!cv && !none) make();
    if (!cv) return;
    if (cv.parentNode !== head) {
      if (away) {
        v = 0;
        hold = performance.now() + ARRIVE;
        setTimeout(go, ARRIVE + 20);
      }
      away = false;
      head.prepend(cv);
    }
    cv.style.opacity = 1 - melted();
    const w = document.documentElement.clientWidth,
      key = [U.songId, songCol(U.songId), w, head.offsetHeight].join(' ');
    if (key !== drawn) {
      drawn = key;
      const above = Math.round(head.getBoundingClientRect().top + window.scrollY) + OVER,
        h = above + head.offsetHeight;
      cv.style.top = -above + 'px';
      cv.style.height = h + 'px';
      cv.width = Math.round(w * SCALE);
      cv.height = Math.round(h * SCALE);
      gl.viewport(0, 0, cv.width, cv.height);
      gl.uniform2f(at.R, cv.width, cv.height);
      gl.uniform1f(at.O, OVER / w);
      gl.uniform1f(at.H, (h - OVER) / w);
      gl.uniform1f(at.S, seed(U.songId));
      Object.entries({ C: '--c', D: '--c-deep', L: '--c-pale', A: '--c-by', B: '--c-by2' }).forEach(([k, n]) => gl.uniform3fv(at[k], rgb(n)));
      draw();
    }
    go();
  }
  function go() {
    if (raf || !cv || !cv.isConnected || !moving()) return;
    last = 0;
    raf = requestAnimationFrame(tick);
  }
  function tick(now) {
    raf = 0;
    if (!cv || !cv.isConnected || still()) {
      v = 0;
      return;
    }
    const dt = last ? Math.min(0.1, (now - last) / 1000) : 0;
    if (!last) last = now;
    else if (dt >= 1 / FPS - 0.004) {
      last = now;
      v += ((moving() ? 1 - melted() : 0) - v) * Math.min(1, dt * EASE);
      t += (dt * v) / MOTION.speed();
      draw();
    }
    if (moving() || v > 0.01) raf = requestAnimationFrame(tick);
    else v = 0;
  }
  document.addEventListener('visibilitychange', () => !document.hidden && sync());

  return {
    sync,
    // a copied canvas comes out empty: give each one in a still copy its picture back (zoom.js)
    copy(from, to) {
      const a = from.querySelectorAll('.spgrad'),
        b = to.querySelectorAll('.spgrad');
      a.forEach((c, i) => c.width && b[i].getContext('2d').drawImage(c, 0, 0));
      return to;
    },
    // for the tests
    state: () => ({ t, v, frames, running: !!raf, none }),
  };
})();
