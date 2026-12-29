(async function sunroom(css,png,createFonts,createIcons,options,createWhisper,createCompanion,createCharacter,createEnvironment,paintScene,paintWings,createMiniPet,createContextMeter) {
 'use strict';
 if(window.top!==window || !document.head)return 'pending';
 if(globalThis.sunroom)return 'ready';
 const root=document.documentElement;
 const style=document.createElement('style');style.id='sky-room-css';style.textContent=css;
 document.head.append(style);
 if(!style.sheet){style.remove();return 'style-unavailable'}
 let original=null;
 if(png)try{
  const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(png):Uint8Array.from(atob(png),c=>c.charCodeAt(0));
  original=await createImageBitmap(new Blob([bytes],{type:'image/png'}));
 }catch{}
 let art=original,sceneChoice=options.defaults.scene||'auto',linked=false,rendered='',transition=null;
 const anchoredArt=options.anchoredArt!==false;
 if(!original||!anchoredArt){createCharacter=createEnvironment=paintScene=paintWings=null}
 const drawArt=(brush,image,width=1122,height=1402)=>{
  if(anchoredArt){brush.drawImage(image,0,0,width,height);return}
  const s=Math.min(width/image.width,height/image.height),w=s*image.width,h=s*image.height;
  brush.clearRect(0,0,width,height);brush.drawImage(image,(width-w)/2,(height-h)/2,w,h);
 };
 const layer=document.createElement('div');layer.className='sun-layer';
 const stage=document.createElement('div');stage.setAttribute('aria-hidden','true');stage.setAttribute('data-sun-decor','');
 const pic=document.createElement('canvas'),fx=document.createElement('canvas'),signal=document.createElement('canvas');
 const atmosphere=document.createElement('div'),light=document.createElement('div');
 pic.width=fx.width=1122;pic.height=fx.height=1402;light.className='sun-light';
 // Keep a spinning status indicator independent of the 1122 x 1402 scene.
 const ring={x:804,y:94};
 const signalSize=152,signalX=ring.x-signalSize/2,signalY=ring.y-signalSize/2;
 signal.width=signal.height=signalSize;
 pic.setAttribute('data-sun-scenery','');atmosphere.className='sun-atmosphere';
 signal.setAttribute('data-sun-signal','');const edges=document.createElement('canvas');
 edges.setAttribute('data-sun-wings','');edges.style.cssText='inset:0;width:100%;height:100%;mask-image:none;display:none';
 layer.append(edges,pic);atmosphere.append(layer,light,fx);stage.append(atmosphere,signal);
 const ctx=pic.getContext('2d'),g=fx.getContext('2d'),status=signal.getContext('2d');
 status.translate(-signalX,-signalY);
 const motion=matchMedia('(prefers-reduced-motion: reduce)'),contrast=matchMedia('(forced-colors: active)');
 // A portal can mask a painted page from assistive technology. Only its paired
 // markers are layout-neutral. Keep native hidden/inert pages out of selection.
 const layoutHidden='[hidden],[data-app-shell-active-page=false],[aria-hidden=true]:not([data-aria-hidden=true]),[inert]:not([data-inert-ed=true])';
 const unavailable='[hidden],[data-app-shell-active-page=false],[aria-hidden=true],[inert]';
 const icons=createIcons(options.icons,layoutHidden);
 const editorSelector='[contenteditable="true"],[contenteditable="plaintext-only"],textarea';
 const protectedArea='[data-composer-request-card],[data-codex-composer-request-navigation],[role=dialog],dialog,[role=alertdialog],[aria-modal=true],[role=menu],[role=alert],.monaco-editor,.cm-editor,.xterm,[data-terminal],[data-diff-view],[data-diff],[class*="diff-view" i],[class*="code-editor" i],[data-mcp-app-scroll-host]:not(.thread-scroll-container),[data-app-shell-trailing-sidebar]';
 let main,compose,editor,shellPage=false,busy=false,dark=false,moving=false;
 // Resolve the initial lighting before building displacement maps. At
 // night, constructing the day maps first only to discard them is costly.
 rendered=phase();art=source(rendered);
 let actor=null,characterMotion=options.defaults.characterMotion;
 try{actor=createCharacter?.(ctx,art,original)}catch{/* Keep the original illustration and signals if local sampling is unavailable. */}
 let wind=null,environmentMotion=options.defaults.environmentMotion,windStrength=options.defaults.windStrength;
 let elapsed=0,previous=null,lastWind=-Infinity,lastFabric=-Infinity,dustMargin=0,wasStill=false,wasSignal=false;
 try{wind=createEnvironment?.(ctx,g,art)}catch{/* Retain the still background and character. */}
 // The wind and cloth patches resample pixels on the renderer thread.
 // Pause only that clock during bursts, so there is no jump on resuming.
 let sceneryTime=0,yieldUntil=0,sceneryUntil=0,reactionUntil=0,drawTimer=0;
 function yieldScenery(){yieldUntil=performance.now()+400}
 // Treat continuous scrolling and key repeat as a single gesture. The app
 // still receives every input. Only the theme waits for the final caret.
 let pauseTimer=0,deferredCaret=false,lastInput=-Infinity;
 function endGesture(){
  clearTimeout(pauseTimer);pauseTimer=0;deferredCaret=false;lastInput=-Infinity;
 }
 function pauseMotion(edit=false){
  if(!pauseTimer){sceneryUntil=0;companion.leave()}
  if(edit){deferredCaret=true;pointerX=null}
  clearTimeout(pauseTimer);
  pauseTimer=setTimeout(()=>{
   pauseTimer=0;
   if(deferredCaret){deferredCaret=false;queueMini()}
   wakeDraw();
  },120);
 }
 function stir(){sceneryUntil=performance.now()+3200}
 function react(ms){
  reactionUntil=Math.max(reactionUntil,performance.now()+ms);
  wakeDraw();
 }
 function suspendClock(){previous=null;dirty=true;stir()}

 let customOpacity=options.defaults.backgroundOpacity;
 let backgroundLevel=options.defaults.backgroundLevel,inputFeedback=options.defaults.inputFeedback;
 let composing=false,glow,glowTimer,lastGlow=-Infinity;
 let marks=new Map(),next=new Map(),frame=0,dirty=true,clock='';
 function mark(n,k,v='',set=next){
  if(!n)return;
  let keys=set.get(n);if(!keys)set.set(n,keys=new Set());keys.add(k);
  if(n.getAttribute(k)!==v)n.setAttribute(k,v);
 }
 function reconcile(oldMarks,newMarks){
  for(const [node,keys] of oldMarks)for(const key of keys)if(!newMarks.get(node)?.has(key))node.removeAttribute(key);
  return newMarks;
 }
 function finish(){
  marks=reconcile(marks,next);next=new Map();
 }
 function clearGlow(){clearTimeout(glowTimer);glow?.remove();glow=null}
 const companion=createCompanion(actor);
 let interaction=options.defaults.interaction,followPointer=options.defaults.followPointer;
 let valid=false,focused=document.hasFocus(),greeted=false,engaged=false,watching=null;
 let selected=null,stopControl=null,stale=null,view=null,ready=options.sample;
 let alternatives=[],actionMarks=new Map();
 const surface='[class*="ComposerLayoutRoot"],[data-composer-surface-variant],.composer-surface-chrome';
 const sidebarSelectors=['.app-shell-left-panel','[data-app-shell-left-panel-appearance]','[data-sidebar-navigation-root]'];
 const sidebarRoots=sidebarSelectors.join(',');
 function visibleSidebarNode(node){
  return !node.closest(layoutHidden+',main,[role=main],'+protectedArea)&&node.checkVisibility({visibilityProperty:true})&&inView(node);
 }
 // The embedded Dot editor is a messenger, never a project chat composer.
 const messenger='.messaging-root.messaging-embedded:not([data-floating=true])';
 const shellWorkspace='[data-app-shell-workspace]';
 const shellContent='[data-app-shell-main-surface],[data-settings-panel],[data-codex-history-swipe-page],main,[role=main]';
 const current='.app-shell-left-panel [aria-current=page],[data-app-shell-left-panel-appearance] [aria-current=page]';
 const blocked=protectedArea+','+layoutHidden+',.app-shell-left-panel,[data-app-shell-left-panel-appearance],[data-turn-key],[data-message-author-role],[data-final-response]';
 // Codex also marks its own transcript as an MCP scroll host.
 const threadScroll='.thread-scroll-container[data-mcp-app-scroll-host]';
 function shown(n){
  return !!n?.getClientRects().length&&!n.closest(blocked)&&n.checkVisibility({visibilityProperty:true,opacityProperty:true});
 }
 function inView(n){
  const r=n.getBoundingClientRect();
  return r.width>0&&r.height>0&&r.right>0&&r.bottom>0&&r.left<innerWidth&&r.top<innerHeight;
 }
 // The appearance can stay mounted without granting input or whisper access.
 const editorAvailable=()=>valid&&editor?.isConnected&&!editor.closest(unavailable);
 const responsive=()=>valid&&ready&&focused&&!document.hidden&&interaction&&characterMotion&&!!actor&&!motion.matches&&backgroundLevel!=='off';
 function greet(){
  if(!editorAvailable()||!focused||document.hidden||!ready)return false;
  if(!greeted&&!engaged&&!busy&&responsive()){companion.greet(elapsed);react(2100)}
  if(!greeted&&miniOn&&!busy)pet.greet();
  greeted=true;return true;
 }
 function activity(e){
  if(e.type!=='scroll'){stir();wakeDraw()}
  if(responsive()){engaged=true;companion.wake(elapsed)}
 }
 function point(e){
  if(pauseTimer)return;
  // Text overlays the face. Only use the pointer position, never the message.
  if(!responsive()||e.pointerType!=='mouse'||e.target.closest(protectedArea)||compose?.contains(e.target)){companion.leave();return}
  const r=pic.getBoundingClientRect();
  if(!r.width||!r.height)return;
  const x=((e.clientX-r.left)*1122/r.width-610)/405,y=((e.clientY-r.top)*1402/r.height-475)/370;
  companion.pointer(elapsed,x,y);
  if(Math.hypot(x,y)<=1.15)react(2450);
 }
 function leave(){companion.leave()}
 function watch(host){
  if(host===watching)return;
  watching?.removeEventListener('pointermove',point,true);
  watching?.removeEventListener('pointerleave',leave);
  leave();watching=host;
  host?.addEventListener('pointermove',point,{passive:true,capture:true});
  host?.addEventListener('pointerleave',leave,{passive:true});
 }
 function bind(host){
  for(const name of ['scroll','pointerdown','focusin']){
   main?.removeEventListener(name,activity,true);
   host?.addEventListener(name,activity,{capture:true,passive:true});
  }
 }
 const whispers=createWhisper(()=>({main,pic,valid:editorAvailable(),focused,busy,dark,forced:contrast.matches,study:options.sample&&options.study,
  level:original&&anchoredArt?backgroundLevel:"off",scene:anchoredArt&&art===original?"day":rendered,companion,ring,still:motion.matches||!characterMotion||!interaction,font:fonts.lily,entry:fonts.whisperEntry,anchor:fonts.anchor,
  blink:()=>{actor?.cloudBlink(elapsed);react(400)}}));
 function clearState(keepWhisper=false){
  if(!keepWhisper)whispers.clear();
  endGesture();companion.reset(elapsed);composing=false;clearGlow();lastGlow=-Infinity;dirty=true;
  if(wasSignal&&!document.hidden){status.clearRect(signalX,signalY,signalSize,signalSize);wasSignal=false}
 }
 function sense(ime){
  if(!responsive()||!editor?.isConnected)return;
  engaged=true;
  if(!busy){companion.input(elapsed,ime);react(2400)}
 }
 function startComposition(){
  if(!whispers.retained())whispers.clear();
  composing=true;pauseMotion(true);sense(true)
 }
 function endComposition(){composing=false;pauseMotion(true);sense(false)}
 function input(event){
  yieldScenery();
  if(!whispers.retained())whispers.clear();
  const now=performance.now(),deleting=event.inputType?.startsWith('delete');
  const rapid=event.inputType&&now-lastInput<75;
  lastInput=now;
  if(deleting||rapid||composing||event.isComposing){
   if(glow)clearGlow();
   pauseMotion(true);return
  }
  trackCaret();
  sense(false);
  if(!main||!valid||!focused||!inputFeedback||busy||motion.matches||now-lastGlow<170)return;
  clearGlow();lastGlow=now;
  glow=document.createElement('span');glow.setAttribute('data-sun-input-glow','');glow.setAttribute('aria-hidden','true');
  compose.append(glow);
  glowTimer=setTimeout(clearGlow,470);
 }
 const mini=document.createElement('div');
 mini.setAttribute('aria-hidden','true');mini.inert=true;mini.dataset.sunMiniGirl='';
 const pet=createMiniPet(mini,options,motion);
 const meter=createContextMeter(queueMiniLayout);
 let refreshChatView=()=>{},contextLayout=false,contextOn=false;
 let miniOn=options.defaults.miniDragon,miniMode=options.defaults.miniDragonPosition;
 let miniPercent=options.defaults.miniDragonPercent,pointerX=null,miniFrame=0,lastLeft=null;
 function caretX(){
  const selection=document.getSelection();
  if(!editor)return null;
  if(editor.matches('textarea')){
   if(!editor.createValueRange)return null;
   const offset=editor.selectionDirection==='backward'?editor.selectionStart:editor.selectionEnd;
   return editor.createValueRange(offset,offset).getClientRects()[0]?.left;
  }
  if(!selection?.rangeCount||!editor.contains(selection.focusNode))return null;
  const range=document.createRange();
  range.setStart(selection.focusNode,selection.focusOffset);range.collapse(true);
  return range.getClientRects()[0]?.left??editor.getBoundingClientRect().left;
 }
 // Only native controls attached to this composer can move the pet. Never
 // inspect message text or use a fixed height for a wrapping request card.
 const railSelectors=['[data-composer-utility-rail]','[data-composer-request-card]','[data-codex-composer-request-navigation]','.'+CSS.escape('@container/request-card')];
 const petControls=railSelectors.join(',');
 // A visualization may be retained, moved or resized without changing the composer.
 // Use the outer host bounds only, including in the non-retained inline renderer.
 const frameAttrs=['data-visualization-frame-anchor','data-visualization-thread-frame','data-visualization-content-bounds'];
 const frameSelectors=[...frameAttrs.map(name=>'['+name+']'),'[data-wide-markdown-block-kind=visualization]'];
 const petFrames=frameSelectors.join(',');
 const petTargets=petControls+','+petFrames;
 const canAnchor=CSS.supports('top:anchor(--sun-seat top)');
 let petRails=[],landing=null,miniCovered=false;
 const cards=new Set();
 // Observe the outer host, never the frame document. Offscreen history
 // should not incur a geometry read for each pointer or scroll event.
 const nearbyCards=new Set();
 const cardVisibility=new IntersectionObserver(entries=>{
  for(const e of entries){
   if(e.isIntersecting&&cards.has(e.target)){
    nearbyCards.add(e.target);composerSize.observe(e.target);
   }else if(nearbyCards.delete(e.target))composerSize.unobserve(e.target);
  }
  queueMiniLayout();
 },{rootMargin:'100px 0px',scrollMargin:'100px 0px'});
 // Frame mounts are independent of composer discovery. A single attribute
 // lookup can skip large subtrees of code/math in Chromium. Preserve the
 // observers for unchanged hosts, especially the ones already offscreen.
 function syncCards(host,box){
  const scope=box?.closest('[data-app-shell-active-page]')||host;
  const current=new Set();
  if(scope&&box)for(const selector of frameSelectors){
   for(const row of scope.querySelectorAll(selector)){
    if(host.contains(row)&&!row.contains(box)&&!row.parentElement.closest(petFrames))current.add(row);
   }
  }
  for(const row of cards)if(!current.has(row)){
   cards.delete(row);cardVisibility.unobserve(row);nearbyCards.delete(row);composerSize.unobserve(row);
  }
  for(const row of current)if(!cards.has(row)){
   cards.add(row);nearbyCards.add(row);cardVisibility.observe(row);
  }
 }
 function coversCard(left,top,width){
  for(const node of nearbyCards){
   const r=node.getBoundingClientRect();
   if(r.width>0&&r.height>0&&r.right>left&&r.left<left+width&&r.bottom>top-width&&r.top<top-5&&
      node.checkVisibility({visibilityProperty:true,opacityProperty:true}))return true;
  }
  return false;
 }
 function queueMiniLayout(){landing=null;queueMini()}
 function petBounds(rect){
  if(!petRails.length)return rect;
  if(landing&&landing.x===rect.left&&landing.y===rect.top&&landing.w===rect.width)return landing.edge;
  let edge=rect;
  // Request cards are deliberately excluded by shown() for input ownership.
  const rows=petRails.filter(n=>!n.closest(layoutHidden+',article,[data-turn-key],[data-message-author-role],[data-final-response],[role=menu],[data-app-shell-trailing-sidebar]')&&
   n.checkVisibility({visibilityProperty:true,opacityProperty:true})).map(n=>n.getBoundingClientRect()).filter(r=>
   r.height>0&&r.top<rect.top&&r.bottom<=rect.top+36&&
   Math.min(rect.right,r.right)-Math.max(rect.left,r.left)>=rect.width*.45);
  // Attached rails tuck under the input. A separate question card may sit
  // above that rail with a small gap. Below-input rails do not take space.
  for(const r of rows.sort((a,b)=>b.top-a.top)){
   if(r.bottom>=edge.top-20)edge=r;
  }
  landing={x:rect.left,y:rect.top,w:rect.width,edge};
  return edge;
 }
 function positionMini(){
  miniFrame=0;
  if(!miniOn||!valid||!compose?.isConnected||document.hidden||contrast.matches||fonts.isEditing()){pet.mount(false);mini.remove();return}
  const rect=compose.getBoundingClientRect(),edge=petBounds(rect),width=edge.width<400?44:68;
  const top=edge.top===rect.top?rect.top+5:Math.floor(edge.top);
  const start=Math.max(rect.left,edge.left)+3,end=Math.min(rect.right,edge.right)-width-3;
  if(rect.width<100||end<start||top<width||rect.top>innerHeight||rect.right<=0||rect.left>=innerWidth||
     top<=rect.top&&top-width<main.getBoundingClientRect().top){pet.mount(false);mini.remove();return}
  let left=start+(end-start)*miniPercent/100;
  if(miniMode==='follow'){
   // Size observers can still move the vertical seat during a burst.
   // Reuse the last horizontal position without a fresh DOM Range.
   const x=pointerX??(pauseTimer?null:caretX());
   const desired=x!=null?x-width/2:pauseTimer&&lastLeft!=null?lastLeft:start+4;
   left=Math.max(start,Math.min(end,desired));
   lastLeft=left;
  }
  const covered=miniCovered||coversCard(left,top,width);
  // The usage row can move the composer without changing its dimensions.
  // Follow its border in layout, even between two animation frames. Keep
  // measured positions for rails, request cards and clients without anchors.
  const seat=canAnchor&&edge.top===rect.top&&compose.hasAttribute('data-sun-pet-seat');
  mini.style.top=seat?'calc(anchor(--sun-seat top, '+rect.top+'px) + 5px)':Math.round(top)+'px';
  mini.style.left=seat?'anchor(--sun-seat left, '+rect.left+'px)':'0px';
  mini.style.translate=Math.round(left-(seat?rect.left:0))+'px';
  mini.style.visibility=covered?'hidden':'';
  if(mini.style.width!==width+'px'){
   mini.style.width=width+'px';mini.style.setProperty('--pet-width',width+'px');
  }
  if(!mini.isConnected)document.body.append(mini);
  pet.setRoom(left-start>end-left?start-left:end-left);
  pet.mount(true);
 }
 function queueMini(){if(!document.hidden&&(miniOn||mini.isConnected)&&!miniFrame)miniFrame=requestAnimationFrame(positionMini)}
 const miniEvents=new AbortController(),miniListen={capture:true,passive:true,signal:miniEvents.signal};
 function trackPointer(e){
  pet.activity(false);
  if(!pauseTimer&&miniOn&&miniMode==='follow'&&!pet.sleeping()&&compose?.contains(e.target)){pointerX=e.clientX;queueMini()}
 }
 function trackCaret(){
  if(!miniOn||miniMode!=='follow'||composing||deferredCaret||!editor?.contains(document.activeElement))return;
  if(pauseTimer){deferredCaret=true;pointerX=null;return}
  pointerX=null;queueMini()
 }
 document.addEventListener('pointermove',trackPointer,miniListen);
 document.addEventListener('selectionchange',trackCaret,miniListen);
 for(const type of ['input','compositionstart','wheel','pointerdown','keydown','click']){
  document.addEventListener(type,e=>{
   const typing=editor?.contains(e.target);
   if(type==='wheel')pauseMotion();
   if(typing&&type==='keydown'&&e.repeat&&!e.isComposing&&!composing)pauseMotion(true);
   if(type!=='click')pet.activity(typing&&(type==='input'||type==='compositionstart'||type==='keydown'));
   if(!valid||!miniOn)return;
   const button=type==='click'&&e.target.closest?.('button');
   if(button&&compose.contains(button)&&button.closest('[data-composer-trailing-controls]')){
    const action=icons.composerAction(button);
    if(action==='send')pet.send();
    if(action==='stop')pet.stopTurn();
   }else if(type==='keydown'&&typing&&!e.isComposing&&!composing&&e.keyCode!==229){
    if(e.key==='Enter'&&!e.shiftKey&&!e.repeat)pet.send();
    if(e.key==='Escape'&&busy)pet.stopTurn();
   }
  },miniListen);
 }
 document.addEventListener('scroll',e=>{
  pauseMotion();
  if(!compose?.hasAttribute('data-sun-pet-seat')||nearbyCards.size||petRails.length||e.target===document||e.target.contains?.(compose))queueMiniLayout();
 },miniListen);
 document.addEventListener('load',e=>{
  if(e.target.matches?.('img,iframe,video,webview')&&main?.contains(e.target))yieldScenery();
 },miniListen);
 window.addEventListener('resize',queueMiniLayout,miniListen);
 function useEditor(next){
  if(next===editor)return;
  editor?.removeEventListener('input',input);
  editor?.removeEventListener('compositionstart',startComposition);
  editor?.removeEventListener('compositionend',endComposition);
  clearGlow();composing=false;editor=next;pointerX=lastLeft=null;queueMini();
  editor?.addEventListener('input',input,{passive:true});
  editor?.addEventListener('compositionstart',startComposition,{passive:true});
  editor?.addEventListener('compositionend',endComposition,{passive:true});
 }
 let edgeKey='';
 function framing(w,h){
  // A wide sidebar can leave a tall, narrow column. Cover its bottom even
  // after the top offset used to keep the horn below the titlebar.
  const s=Math.max(Math.min(w/870,h/1030),h/1402,(h-72)/(1402-ring.y-34));
  return {s,left:(w-1122*s)*.56,top:Math.min(0,72-(ring.y+34)*s)};
 }
 function expand(){
  const w=stage.clientWidth,h=stage.clientHeight,{s,left,top}=framing(w,h);
  const d=Math.min(2,devicePixelRatio,Math.sqrt(6000000/(w*h||1)));
  const key=[w,h,d,rendered,backgroundLevel==='off'].join('/');
  if(edgeKey===key)return;
  edgeKey=key;
  let blend=art&&paintWings&&s&&backgroundLevel!=='off'?Math.min(1,Math.max(0,left/(50*s))):0;
  if(blend){
   try{
    edges.style.display='block';edges.width=Math.round(w*d);edges.height=Math.round(h*d);
    // The original daytime bitmap has no canvas context. Only sample its two static edges.
    paintWings(edges,art===original?pic:art,s,left,top,art===original?'day':rendered);
    edges.style.opacity=blend;
   }catch{blend=0}
  }
  if(!blend){edges.style.display='none';edges.width=edges.height=0}
  for(const el of [pic,fx])el.style.maskImage=blend?'linear-gradient(90deg,transparent,#000 '+(10-8.1*blend)+'%,#000 '+(93+5.1*blend)+'%,transparent)':'';
 }
 let layoutKey='';
 const size=new ResizeObserver(()=>{layout();queueMiniLayout()});
 const composerSize=new ResizeObserver(queueMiniLayout);
 // Measure the display block outside its native horizontal scroller, so a
 // wide equation keeps its scrollbar height. Let Chromium remember later
 // sizes without measuring formulas on scroll or input.
 const mathHeight='data-sun-math-height';
 const displayMath='[data-math-display=true]';
 let mathHost=null;
 const measureMath=new ResizeObserver(entries=>{
  for(const {target,contentRect} of entries){
   if(!mathHost?.contains(target)||!contentRect.height||!contentRect.width)continue;
   measureMath.unobserve(target);
   target.setAttribute(mathHeight,String(contentRect.height));
  }
 });
 function visitMath(node,add){
  if(node.nodeType!==1)return;
  function visit(block){
   if(!add){
    measureMath.unobserve(block);
    block.removeAttribute(mathHeight);
   }else if(!block.closest(protectedArea+','+editorSelector+',pre,td,th,[data-markdown-file-preview],[data-code-block-preview]')){
    measureMath.observe(block);
   }
  }
  if(node.matches(displayMath))visit(node);
  if(node.childElementCount)for(const block of node.querySelectorAll(displayMath))visit(block);
 }
 const mathChanges=new MutationObserver(records=>{
  for(const r of records){
   for(const node of r.removedNodes)visitMath(node,false);
   for(const node of r.addedNodes)visitMath(node,true);
  }
 });
 function watchMath(thread){
  if(thread===mathHost)return;
  mathChanges.disconnect();measureMath.disconnect();
  if(mathHost)visitMath(mathHost,false);
  mathHost=thread;
  if(!thread||!CSS.supports('contain-intrinsic-block-size:auto attr(data-sun-math-height px)'))return;
  visitMath(thread,true);
  mathChanges.observe(thread,{subtree:true,childList:true});
 }
 function layout(){
  const backing=stage.parentElement;
  if(!main||!backing)return;
  if(backing!==main){
   const r=backing.getBoundingClientRect(),pane=main.getBoundingClientRect(),zoom=r.width/backing.clientWidth;
   if(!Number.isFinite(zoom)||zoom<=0)return;
   const frame=backing.hasAttribute('data-app-shell-surface-backing')&&backing.closest('[data-app-shell-frame][data-app-shell-application-menu-bar=true]');
   const rail=frame&&frame.querySelector('[data-app-navigation-rail]');
   const top=rail&&rail.checkVisibility({visibilityProperty:true})?Math.max(0,rail.getBoundingClientRect().top-r.top):0;
   const inset=[top,Math.max(0,r.right-pane.right),Math.max(0,r.bottom-pane.bottom),Math.max(0,pane.left-r.left)]
    .map(offset=>offset/zoom+'px').join(' ');
   if(stage.style.getPropertyValue('--sun-wallpaper-inset')!==inset)stage.style.setProperty('--sun-wallpaper-inset',inset);
  }
  const w=stage.clientWidth,h=stage.clientHeight;
  const key=w+'/'+h;
  if(!w||!h||layoutKey===key)return;
  layoutKey=key;endFade();
  const {s:scale,left,top}=framing(w,h);
  for(const c of [pic,fx])Object.assign(c.style,{width:1122*scale+'px',height:1402*scale+'px',left:left+'px',top:top+'px'});
  Object.assign(signal.style,{width:signalSize*scale+'px',height:signalSize*scale+'px',
   left:left+signalX*scale+'px',top:top+signalY*scale+'px'});
  if(clock)expand();dirty=true;whispers.refresh();wakeDraw();
 }
 function phase(choice=sceneChoice){
  if(choice!=='auto')return choice;
  const h=new Date().getHours();return h<6||h>=20?'night':h<9?'dawn':h<17?'day':'sunset';
 }
 function source(key){
  if(!original||!paintScene||key==='day')return original;
  const c=document.createElement('canvas');c.width=1122;c.height=1402;
  try{c.eyeLight=paintScene(c,original,key);return c}catch{c.width=c.height=0;return original}
 }
 function release(c){if(c&&c!==original)c.width=c.height=0}
 function backgroundPercent(level,custom){
  if(level==='custom')return custom;
  return {off:0,soft:dark?25:22,standard:dark?38:35,strong:53}[level];
 }
 function previewScene(c,choice){
  const key=phase(choice),image=key===rendered?art:source(key);
  c.width=336;c.height=420;
  const brush=c.getContext('2d');brush.imageSmoothingQuality='high';
  if(image)drawArt(brush,image,c.width,c.height);
  if(image!==art)release(image);
  return !image?'off':image===original?'day':key;
 }
 function endFade(){
  if(!transition)return;
  const {snapshot,fade}=transition;transition=null;
  fade.onfinish=null;fade.cancel();snapshot.remove();release(snapshot);
 }
 function changeScene(key){
  if(key===rendered)return;
  endFade();
  const nextArt=source(key);
  if(rendered&&clock&&nextArt!==art&&!motion.matches&&!document.hidden&&backgroundLevel!=='off'){
   const snapshot=document.createElement('canvas');
   snapshot.width=1122;snapshot.height=1402;snapshot.style.cssText=pic.style.cssText;
   snapshot.getContext('2d').drawImage(pic,0,0);layer.append(snapshot);
   const fade=snapshot.animate([{opacity:1},{opacity:0}],{duration:620,easing:'ease-in-out'});
   transition={snapshot,fade};fade.onfinish=endFade;
  }
  rendered=key;stir();
  if(nextArt===art)return;
  const old=art;art=nextArt;
  actor=wind=null;g.clearRect(0,0,1122,1402);
  try{actor=createCharacter?.(ctx,art,original)}catch{}
  try{wind=createEnvironment?.(ctx,g,art)}catch{}
  release(old);drawArt(ctx,art);dirty=true;moving=false;
 }
 // Sending can make the editor inert, remove it, or briefly mount two.
 // Keep only the last known surface paint and spacer through one transition.
 // This never supplies an editor, a thread ID or controls to the action logic.
 const backdrop='[data-thread-composer-backdrop],[data-chatgpt-composer],[data-composer-placement=home]';
 let paintBox=null,paintTimer=0,paintSpace=false,swapping=false;
 function recognizableSwap(host,surfaces){
  if(!paintBox||host!==main||!host)return null;
  const shells=surfaces.filter(el=>host.contains(el)&&el.closest(backdrop)&&
    !el.closest(protectedArea+',.messaging-root,[hidden],[data-message-author-role],[data-turn-key],[data-app-shell-active-page=false]'));
  const inner=shells.filter(el=>!shells.some(n=>n!==el&&el.contains(n)));
  if(inner.length!==1)return null;
  const frame=inner[0];
  // Only the known footer, or its replacement with a native body slot.
  // Multiple editors and unknown layouts keep the normal fallback notice.
  if(frame!==paintBox&&!frame.matches('[data-composer-surface-variant]')&&!frame.querySelector('[data-composer-body]'))return null;
  if(frame.querySelectorAll(editorSelector).length>1)return null;
  return frame;
 }
 function paintDuringSwap(host,box,surfaces){
  const replacement=!box&&recognizableSwap(host,surfaces);
  swapping=!!replacement;
  if(box||!host||host!==main){
   clearTimeout(paintTimer);paintTimer=0;
   paintBox=box;paintSpace=false;
  }else if(replacement){
   // The client may leave a read-only shell mounted while sending. Keep
   // paint independent of that delay and of the previous editor lifetime.
   clearTimeout(paintTimer);paintTimer=0;
   // The identity guard can already have removed the old meter before
   // this animation frame, especially when the entire shell was detached.
   paintSpace||=contextLayout||!!paintBox.querySelector(':scope > [data-sun-context]');
   paintBox=replacement;
  }else if(paintBox&&!paintTimer){
   paintSpace||=contextLayout||!!paintBox.querySelector(':scope > [data-sun-context]');
   paintTimer=setTimeout(()=>{paintBox=null;paintTimer=0;scheduleSync()},500);
  }
  if(!paintBox)return;
  mark(host,'data-sun-composer-frame');
  if(!box&&host.contains(paintBox)&&!paintBox.closest(protectedArea+',[data-app-shell-active-page=false]')){
   mark(paintBox,'data-sun-composer-paint');
   if(paintSpace)mark(paintBox,'data-sun-composer-space');
  }
 }
 function usableBox(el){
  return el.clientWidth>100&&shown(el)&&inView(el)&&!el.closest('.messaging-root')&&
   el.querySelector(editorSelector)&&el.closest('main,[role=main],[data-app-shell-main-content-layout]');
 }
 function readControls(box){
  const stops=[],sends=[];
  for(const b of box?.querySelectorAll('[data-composer-trailing-controls] button')??[]){
   if(!box.contains(b.closest('[data-composer-trailing-controls]'))||b.closest(editorSelector)||!shown(b)||!inView(b))continue;
   const action=icons.composerAction(b);
   if(action==='send')sends.push(b);
   if(action==='stop')stops.push(b);
  }
  const stop=stops.length===1?stops[0]:null;
  const active=!!(valid&&stop&&stop!==stale&&!sends.length&&
   !stop.matches(':disabled,[aria-disabled=true],[aria-busy=true]'));
  return {stops,sends,stop,active};
 }
 // Native toolbar nodes can be replaced on every edit. Keep their marks
 // independent of the page so an equivalent button never remounts the room.
 function paintControls({sends,stops,stop}){
  const buttons=new Map();
  for(const b of sends)mark(b,'data-sun-send','',buttons);
  for(const b of stops)mark(b,'data-sun-stop','',buttons);
  actionMarks=reconcile(actionMarks,buttons);
  stopControl=stop;
 }
 function syncControls(){
  const live=readControls(compose);
  if(stale&&(!stale.isConnected||icons.composerAction(stale)!=='stop'))return false;
  // The local geometry pass already checked the editor and alternatives.
  // Still revalidate chat identity on a send/stop transition.
  if(live.active!==busy)updateSignal(live,false,false,marks);
  else paintControls(live);
  return true;
 }
 function updateSignal(controls,layoutChanged,contextChanged,paint){
  const {stops,active}=controls;
  paintControls(controls);
  if(active){mark(compose,'data-sun-composer-busy','',paint);clearGlow();engaged=true}
  else if(paint===marks){
   compose.removeAttribute('data-sun-composer-busy');
   marks.get(compose)?.delete('data-sun-composer-busy');
  }
  if(active&&!busy&&!whispers.retained())whispers.clear();
  const changed=busy!==active;busy=active;
  if(changed||layoutChanged||contextChanged)refreshChatView();
  if(contextLayout&&(layoutChanged||contextChanged))meter.queue();
  // Stop disappearing is not proof of success. Never infer a celebration.
  if(!valid||!focused||motion.matches||document.hidden||!interaction||stale||(stops.length&&!active))companion.reset(elapsed);
  companion.signal(elapsed,busy);
  whispers.refresh();
  if(options.sample&&!greeted)greet();
  if(changed){dirty=true;react(1050)}
 }
 function sync(){
  if(document.hidden)return;
  queueMiniLayout();
  // Only the unambiguous visible composer can own a signal. Nested layout wrappers count once.
  const surfaces=contrast.matches?[]:[...document.querySelectorAll(surface)];
  const boxes=surfaces.filter(usableBox);
  const candidates=boxes.filter(el=>!boxes.some(inner=>inner!==el&&el.contains(inner)));
  let box=candidates.length===1?candidates[0]:null;
  let host=box?.closest('main,[role=main]')||box?.closest('[data-app-shell-main-content-layout]');
  if(host&&(!shown(host)||host.clientHeight<280))host=null;
  // Keep the artwork mounted while the native composer is being replaced.
  const thread=contrast.matches?null:[...document.querySelectorAll(threadScroll)].find(n=>shown(n)&&inView(n)&&!n.closest('.messaging-root'));
  watchMath(thread||null);
  if(!box&&!thread&&!contrast.matches&&paintBox&&main?.contains(paintBox)&&shown(main)&&inView(main))host=main;
  if(!box&&thread){
   const pane=thread.closest('main,[role=main]')||thread.closest('[data-app-shell-main-content-layout]');
   if(pane&&shown(pane)&&pane.clientHeight>=280)host=pane;
  }
  let workspace=host?.closest(shellWorkspace);
  const page=!host&&!contrast.matches;
  if(page){
   workspace=[...document.querySelectorAll('[data-app-shell-frame] '+shellWorkspace)].find(el=>shown(el)&&inView(el));
   if(workspace)host=[...workspace.querySelectorAll(shellContent)].find(el=>shown(el)&&inView(el))||workspace;
   else{
    const dots=[...document.querySelectorAll(messenger)].filter(el=>shown(el)&&inView(el)&&
     el.clientHeight>=280&&el.querySelector('.thread-pane'));
    if(dots.length===1)host=dots[0];
   }
  }
  const editors=host&&box?[...box.querySelectorAll(editorSelector)].filter(shown):[];
  const activeEditor=editors.length===1?editors[0]:null;
  const selection=[...document.querySelectorAll('[aria-current=page]')].find(el=>el.matches(current))||null;
  const changedPage=selected!==selection;
  if(box!==compose)stale=null;
  else if(changedPage&&stopControl)stale=stopControl;
  const unique=candidates.length===1&&!!activeEditor&&inView(activeEditor)&&
    !activeEditor.matches('[role=searchbox],[type=search]')&&!activeEditor.closest('[role=search],search');
  // Only attach composer styling and actions to the same surface we accepted for input.
  if(!unique)box=null;
  // An inactive sibling can become visible without being remounted.
  alternatives=box?surfaces.filter(el=>!el.contains(box)&&el.querySelector(editorSelector)):[];
  paintDuringSwap(host,box,surfaces);
  const sides=host?[...new Set(sidebarSelectors.flatMap(s=>[...document.querySelectorAll(s)]))].filter(visibleSidebarNode):[];
  const outerSides=sides.filter(side=>!sides.some(other=>other!==side&&other.contains(side)));
  const side=outerSides.length===1?outerSides[0]:null;
  const sideHints=host&&!side?[...document.querySelectorAll('[data-sidebar-destination],[data-app-action-sidebar-thread-id]')]
   .filter(n=>!n.closest('[data-app-navigation-rail]')&&visibleSidebarNode(n)):[];
  const sideMismatch=outerSides.length>1||sideHints.length>0;
  if(sideMismatch){
   for(const node of outerSides)mark(node,'data-sun-native-region');
   for(const hint of sideHints)mark(hint.closest('aside,[role=navigation],nav')||hint,'data-sun-native-region');
  }
  const inputHints=surface+',[data-composer-body],[data-thread-composer-backdrop],'+editorSelector;
  const uncertainInputs=!unique&&!swapping&&thread&&host?.contains(thread)?[...host.querySelectorAll(inputHints)]
   .filter(n=>shown(n)&&inView(n)&&!n.closest('search,[role=search]')&&!n.matches('[type=search],[role=searchbox]')):[];
  const composerMismatch=!unique&&!swapping&&(candidates.length>0||uncertainInputs.length>0);
  if(composerMismatch){
   for(const node of [...candidates,...uncertainInputs])mark(node,'data-sun-native-region');
  }
  if(side)mark(side,'data-sun-sidebar');
  if(host&&sideMismatch)mark(root,'data-sun-native-sidebar');
  fonts?.compatibility(composerMismatch,sideMismatch);
  const layoutChanged=changedPage||host!==main||box!==compose||activeEditor!==editor||valid!==unique;
  if(layoutChanged){clearState();stir()}
  const canMeasure=!!(host&&unique&&!sideMismatch&&contextOn&&ready&&!box.closest(editorSelector));
  const contextChanged=canMeasure!==contextLayout;
  contextLayout=canMeasure;
  if(contextChanged&&!contextLayout)meter.clear();
  // Keep pointer/caret tracking independent of control discovery and layout.
  miniCovered=!!(miniOn&&box&&(document.querySelector('dialog[open]')||document.querySelector('[aria-modal=true]')));
  const scope=box?.closest('[data-app-shell-active-page]')||host;
  const rails=miniOn&&box&&scope?[...new Set(railSelectors.flatMap(s=>[...scope.querySelectorAll(s)]))].filter(n=>
   host.contains(n)&&!n.contains(box)&&!n.parentElement.closest(petFrames)&&!n.matches(petFrames)):[];
  if(box!==compose){if(compose)composerSize.unobserve(compose);if(box)composerSize.observe(box)}
  for(const rail of petRails)if(!rails.includes(rail))composerSize.unobserve(rail);
  for(const rail of rails)if(!petRails.includes(rail))composerSize.observe(rail);
  petRails=rails;
  syncCards(host,box);
  selected=selection;compose=box;valid=unique;
  shellPage=page;
  useEditor(valid?activeEditor:null);
  watch(responsive()&&followPointer?host:null);
  // Share the backing with the titlebar and align its top with the navigation rail.
  const backing=workspace?.querySelector(':scope > [data-app-shell-surface-backing]');
  const split=host?.closest('[data-app-shell-workspace-layout=split]');
  // The new-chat scroller starts below the titlebar. Paint inside its owning
  // main surface, clipped to this column even when the right panel is open.
  const homeSurface=split&&host.matches('[class~="[container-name:home-main-content]"]')
   ?split.closest('[data-app-shell-main-surface]'):null;
  const shared=homeSurface||(backing&&!split?backing:null);
  const toolbar=shared&&workspace&&
   [...workspace.querySelectorAll('[data-app-shell-main-titlebar]')].find(el=>shown(el)&&inView(el));
  const stageHost=shared||host;
  if(host!==main||stageHost!==stage.parentElement){
   bind(host);size.disconnect();stage.remove();main=host;suspendClock();
   layoutKey='';
   stage.style.removeProperty('--sun-wallpaper-inset');
   if(stageHost){
    stageHost.prepend(stage);size.observe(host);
    if(shared)size.observe(shared)
   }
  }
  icons.use(host,box,side);
  if(!host){busy=false;paintControls(readControls(null));finish();return}
  const nextDark=root.matches('[data-theme=dark],.dark,[data-color-mode=dark]')||getComputedStyle(root).colorScheme==='dark';
  if(dark!==nextDark){dark=nextDark;dirty=true}
  layer.style.setProperty('--sun-art',String(backgroundPercent(backgroundLevel,customOpacity)/100));
  mark(root,'data-sun-active');if(dark)mark(root,'data-sun-dark');
  changeScene(phase());
  if(clock)expand();
  const scene=anchoredArt&&art===original?'day':rendered;
  mark(host,'data-sun-room',scene);mark(root,'data-sun-scene',scene);
  if(linked)mark(host,'data-sun-palette');
  mark(host,'data-sun-background',backgroundLevel);
  if(page){
   mark(stage,'data-sun-page-decor');
   // Plugin listings can occupy only part of a split workspace. Clear the
   // scrolling column and its ancestors, never the plugin cards or dialogs.
   const excluded='[data-plugin-impression-id],article,button,[role=listitem],.reply-chain-panel,[data-floating=true]';
   const clearPath=node=>{
    for(let p=node;p&&p!==host&&host.contains(p);p=p.parentElement){
     if(p.closest(excluded)||!shown(p))continue;
     if(p.clientHeight>=host.clientHeight*.5)mark(p,'data-sun-clear');
    }
   };
   for(const pane of host.querySelectorAll('[class~="bg-surface"],[class~="electron:bg-surface"],[data-settings-panel]')){
    if(pane.closest(excluded)||!shown(pane))continue;
    if(pane.clientWidth>=host.clientWidth*.8&&pane.clientHeight>=host.clientHeight*.65)mark(pane,'data-sun-clear');
    else if(pane.matches('.overflow-y-auto,.overflow-auto')&&pane.querySelector('[data-plugin-impression-id]'))clearPath(pane);
   }
   const dot=host.matches(messenger)?host:[...host.querySelectorAll(messenger)].find(n=>shown(n)&&inView(n));
   if(dot&&dot.clientHeight>=host.clientHeight*.5&&!dot.closest(excluded)){
    clearPath(dot);
    for(const pane of dot.querySelectorAll('.thread-pane,.composer-disclaimer')){
     if(shown(pane)&&!pane.closest(excluded)&&pane.closest('.messaging-root')===dot)mark(pane,'data-sun-clear');
    }
   }
  }
  if(shared){
   mark(stage,'data-sun-wallpaper');
   mark(stage,'data-sun-background',backgroundLevel);
   mark(toolbar,'data-sun-wallpaper-toolbar');
   for(let pane=host;pane&&pane!==(homeSurface||workspace);pane=pane.parentElement)mark(pane,'data-sun-wallpaper-path');
  }
  // Only make a containing block for a stage mounted directly in a static host.
  // During a split/drag the shell can reuse that node as an absolute pane.
  // An old !important relative override would then defeat the native insets.
  if(!shared&&(!host.style.position||host.style.position==='static')&&
     (host.hasAttribute('data-sun-pos')||getComputedStyle(host).position==='static'))mark(host,'data-sun-pos');
  mark(box,'data-sun-composer');
  if(box&&miniOn&&canAnchor){
   // Keep Codex's scoped --thread-composer anchor. Unknown app anchors
   // stay native and use the measured fallback above.
   const name=box.hasAttribute('data-sun-pet-seat')?'none':getComputedStyle(box).anchorName;
   if(name==='none'||name==='--thread-composer')mark(box,'data-sun-pet-seat');
  }
  mark(box?.closest('[data-thread-scroll-footer]'),'data-sun-composer-footer');
  if(box&&(inputFeedback||contextLayout)&&(box.hasAttribute('data-sun-composer-pos')||getComputedStyle(box).position==='static'))mark(box,'data-sun-composer-pos');
  const clean=node=>{for(let p=node?.parentElement;p&&p!==host&&host.contains(p);p=p.parentElement){
    if(!p.closest(protectedArea)&&p.clientWidth>=host.clientWidth*.65&&p.clientHeight>=host.clientHeight*.5)mark(p,'data-sun-clear')
  }};
  clean(box); if(!page)clean(host.querySelector('[data-message-author-role], [data-turn], .markdown'));
  if(thread&&host.contains(thread)){
   mark(thread,'data-sun-clear');
   clean(thread);
  }
  // Only use the boundary of the reading column. No text or message contents.
  const column=host.querySelector('article,[data-message-author-role],[data-markdown-text-style="assistant-message"]');
  const bounds=pic.getBoundingClientRect();
  dustMargin=column&&bounds.width?Math.min(125,Math.max(0,(column.getBoundingClientRect().left-bounds.left-18)*1122/bounds.width)):0;
  if(stale&&(!stale.isConnected||icons.composerAction(stale)!=='stop'))stale=null;
  updateSignal(readControls(box),layoutChanged,contextChanged,next);
  finish();
  layout();
  wakeDraw();
 }
 function wakeDraw(){
  if(frame||!main||!stage.isConnected||document.hidden||drawTimer&&!dirty||
     pauseTimer&&!dirty&&!busy&&!wasSignal)return;
  clearTimeout(drawTimer);drawTimer=0;
  frame=requestAnimationFrame(draw);
 }
 function cancelDraw(){
  clearTimeout(drawTimer);drawTimer=0;
  cancelAnimationFrame(frame);frame=0;previous=null;
 }
 // Sleep between paints, including on high refresh displays. A quiet page
 // has neither a pending animation frame nor a polling timer for the scene.
 function continueDraw(ms){
  if(ms<=16){wakeDraw();return}
  drawTimer=setTimeout(()=>{drawTimer=0;wakeDraw()},ms-6);
 }
 function draw(t){
  frame=0;
  if(!main||document.hidden||!stage.isConnected||pauseTimer&&!dirty&&!busy&&!wasSignal){previous=null;return}
  const still=motion.matches,visible=!shellPage&&!still&&backgroundLevel!=='off';
  const animate=visible&&characterMotion&&!!actor;
  const breeze=visible&&environmentMotion&&windStrength>0&&!!wind;
  const signalMoves=anchoredArt&&!still&&interaction&&characterMotion;
  // A guest may be painting continuously without mutating the host DOM.
  // Keep the scene still while it is nearby, or while a reply is running.
  const ambient=!pauseTimer&&!swapping&&focused&&!busy&&!nearbyCards.size&&t<sceneryUntil&&(animate||breeze);
  const hold=!ambient||t<yieldUntil;
  const dt=previous===null||still?0:Math.max(0,Math.min(120,t-previous));
  elapsed+=dt;
  if(!hold)sceneryTime+=dt;
  previous=t;
  view=companion.sample(elapsed,{interactive:interaction&&valid&&ready,still:!animate,focused});
  const force=dirty||moving&&!animate||wasStill!==still;
  wasStill=still;dirty=false;
  const hasSignal=anchoredArt&&(view.alpha>0||view.burst>=0&&view.burst<1);
  if(!clock){if(art)drawArt(ctx,art);clock='painted';expand()}
  const fabric=animate&&!hold&&(force||sceneryTime-lastFabric>=60);
  const windFrame=breeze&&!hold&&(force||sceneryTime-lastWind>=60);
  const air=breeze&&(fabric||windFrame)?wind.sample(sceneryTime,windStrength/100):null;
  if(!breeze)wind?.reset();
  else if(windFrame){
   wind.draw(air,{margin:dustMargin,gain:dark?.28:.68});lastWind=sceneryTime;
  }
  let quick=view.quick;
  if(animate&&!pauseTimer){
   const pose=actor.pose(elapsed,sceneryTime);
   if(air?.hair){
    pose.hair=Math.max(-1.15,Math.min(1.15,pose.hair+.6*air.hair));
    pose.sleeve=Math.max(-1.15,Math.min(1.15,pose.sleeve+.48*air.bell));
   }
   if(interaction&&valid&&ready)pose.gaze=view.gaze;
   quick||=actor.active(elapsed,pose);
   actor.drawPose(pose,fabric);moving=true;
   if(fabric)lastFabric=sceneryTime;
  }else if(moving&&!animate){actor.reset();moving=false}
  if(hasSignal||wasSignal)companion.paint(status,view,signalMoves?elapsed:0,dark);
  wasSignal=hasSignal;

  // Finish the return glance or blink before parking. Streamed text and
  // geometry notifications never extend either activity deadline.
  const responding=!pauseTimer&&animate&&(quick||t<reactionUntil||!['read','quiet','think'].includes(view.mode));
  if(!focused||!ambient&&!responding&&!(signalMoves&&hasSignal)){previous=null;return}
  if(responding&&quick)continueDraw(hold?32:16);
  else if(ambient&&hold&&!responding)continueDraw(Math.min(110,Math.max(16,yieldUntil-t)));
  else continueDraw(65);
 }
 function resume(e){
  // Focus can move inside the settings iframe without leaving this window.
  if(e.type==='blur'&&document.hasFocus()&&fonts.isEditing())return;
  if(e.type==='focus'&&focused&&document.hasFocus())return;
  focused=e.type==='focus'||(e.type!=='blur'&&document.hasFocus());
  if(document.hidden){
   cancelDraw();cancelGeometry();cancelAnimationFrame(miniFrame);miniFrame=0;pointerX=null;pet.mount(false);mini.remove();
  }
  suspendClock();clearState(options.privateOutput&&!document.hidden);sync();
 }
 function navigate(){
  stale=stopControl||stale;clearState();sync();
 }
 // Editor autosizing and moving footers can write styles on every key
 // or scroll tick. Only an outer shell change needs a trailing page check.
 // A structural/ownership change always takes the full path immediately.
 let syncFrame=0,geometryFrame=0,settleSync=0,cardsChanged=false;
 function cancelGeometry(){
  cancelAnimationFrame(geometryFrame);geometryFrame=0;cardsChanged=false;
  clearTimeout(settleSync);settleSync=0;
 }
 function scheduleSync(){
  cancelGeometry();
  if(!syncFrame&&!document.hidden)syncFrame=requestAnimationFrame(()=>{
   syncFrame=0;
   if(!document.hidden){sync();fonts.sync()}
  });
 }
 function scheduleGeometry(shell=false){
  if(syncFrame||document.hidden)return;
  if(shell||settleSync){clearTimeout(settleSync);settleSync=setTimeout(scheduleSync,160)}
  if(!geometryFrame)geometryFrame=requestAnimationFrame(()=>{
   geometryFrame=0;
   if(document.hidden)return;
   if(!valid||!main?.isConnected||!main.contains(compose)||!compose.contains(editor)||
      !compose.matches(surface)||compose.closest('.messaging-root')||!editor.matches(editorSelector)||
      main.clientHeight<280||compose.clientWidth<=100||!shown(compose)||!inView(compose)||
      !shown(editor)||!inView(editor)||alternatives.some(usableBox)||
      [...compose.querySelectorAll(editorSelector)].some(el=>el!==editor&&shown(el))||!syncControls()){
    cancelGeometry();sync();fonts.sync();return
   }
   const updateCards=cardsChanged;cardsChanged=false;
   if(updateCards)syncCards(main,compose);
   if(updateCards||!compose.hasAttribute('data-sun-pet-seat')||petRails.length||nearbyCards.size)queueMiniLayout();
  });
 }
 const regions=[surface,petControls,sidebarRoots,current,shellWorkspace,shellContent,messenger,
  '[id^=appearance-]','[data-settings-search-entry^=appearance-]',
  '[data-composer-leading-controls]',
  '[data-app-action-sidebar-thread-active]',threadScroll,editorSelector,'[aria-modal=true]','dialog'].join(',');
 // Transcript turns are excluded from composer and rail ownership. While
 // virtualizing a turn, still notice global modal overlays and check cards
 // separately. The private output guard independently checks chat identity.
 const turnRoot='[data-message-author-role],[data-turn-key],[data-final-response]';
 function containsRegion(node,inTurn){
  if(node.matches(regions))return true;
  if(!node.childElementCount)return false;
  if(inTurn||node.matches(turnRoot))return node.querySelector('dialog')||node.querySelector('[aria-modal=true]');
  return node.querySelector(regions);
 }
 const toolbarAttributes=new Set(['class','style','title','aria-label','aria-labelledby','data-tooltip','aria-disabled','aria-busy','disabled']);
 const observer=new MutationObserver(records=>{
  let deferred=false;
  for(const r of records){
   const target=r.target;
   // A chart can change hundreds of marks in a single animation frame.
   // Their paint attributes do not change host layout or control ownership.
   const chartPaint=target instanceof SVGElement&&(r.attributeName==='style'||r.attributeName==='class')&&
    !compose?.contains(target)&&!target.contains(compose);
   if(chartPaint&&deferred)continue;
   if(target.closest?.('[data-sun-context],[data-sun-context-tip],[data-sun-decor],[data-sun-mini-girl],[data-sun-fonts]'))continue;
   if(!deferred&&main?.contains(target)&&target.closest?.('[data-message-author-role],[data-turn-key],.thread-scroll-container')){
    yieldScenery();deferred=true;
   }
   if(chartPaint)continue;
   if(r.type==='attributes'){
    if(petRails.includes(target)&&!target.matches(petControls)){scheduleSync();return}
    if(frameAttrs.includes(r.attributeName)||r.attributeName==='data-wide-markdown-block-kind'){
     if(!valid){scheduleSync();return}
     if(cards.has(target)||target.matches(petFrames)){cardsChanged=true;scheduleGeometry()}
     continue
    }
    if(nearbyCards.has(target))queueMiniLayout();
    if(valid){
     const layout=r.attributeName==='style'||r.attributeName==='class';
     const toolbar=(toolbarAttributes.has(r.attributeName)||
      (r.attributeName==='aria-hidden'||r.attributeName==='hidden')&&target.closest('[data-composer-trailing-controls]'))&&compose.contains(target)&&
      !editor.contains(target)&&!target.matches(surface+','+editorSelector+','+petTargets);
     if(toolbar||layout&&(target===editor||target===compose||compose.contains(target)&&target.matches(editorSelector)||main.contains(target)&&
        (target.contains(compose)||target.matches(threadScroll))||alternatives.some(el=>target.contains(el)))){
      const shell=!compose.contains(target)&&!target.matches(threadScroll)&&
       !target.closest('[data-thread-scroll-footer],[data-thread-composer-backdrop]');
      scheduleGeometry(shell);continue
     }
    }
    if((r.attributeName==='style'||r.attributeName==='data-composer-rail-placement')&&
       petRails.some(row=>target.contains(row)))queueMiniLayout();
    // The app resizes / hides the active column via inline styles. Also
    // catch a hidden ancestor becoming visible after ownership was released.
    if(r.attributeName==='style'&&target!==editor&&!target.contains(compose)&&
       !target.matches(sidebarRoots+','+surface+','+shellContent)&&!target.contains(main)){
     if(!compose&&target.querySelector(surface)){scheduleSync();return}
     continue
    }
    if(r.attributeName==='class'&&target.closest('[data-message-author-role],pre,code')&&!target.matches(surface))continue;
    if(target===main||target===compose||target===editor||target.contains(compose)||swapping&&target.contains(paintBox)||
       target.matches(regions+',aside,[data-sun-sidebar],[data-sun-native-region]')||target===root||
       compose?.contains(target)&&!editor?.contains(target)||
       r.attributeName==='aria-current'||r.attributeName==='aria-modal'||r.attributeName==='data-app-action-sidebar-thread-active'){
     scheduleSync();return
    }
   }else{
    if((main&&!main.isConnected)||(compose&&!compose.isConnected)||(editor&&!editor.isConnected)){
     scheduleSync();return
    }
    const inControls=valid&&compose.contains(target)&&!editor.contains(target);
    const inTurn=target.closest?.(turnRoot);
    for(const nodes of [r.addedNodes,r.removedNodes])for(const n of nodes){
     if(n.nodeType!==1)continue;
     if(!n.isConnected&&n.matches('[data-sun-fonts]')){scheduleSync();return}
     if(n.matches('[data-sun-icon],[data-sun-input-glow],[data-sun-context],[data-sun-fonts]'))continue;
     if(containsRegion(n,inTurn)){scheduleSync();return}
     if(!cardsChanged&&(n.matches(petFrames)||n.childElementCount&&frameSelectors.some(s=>n.querySelector(s)))){
      if(!valid){scheduleSync();return}
      cardsChanged=true;scheduleGeometry();
     }
     if(inControls&&(n.matches('button,[data-composer-trailing-controls]')||
        n.childElementCount&&n.querySelector('button,[data-composer-trailing-controls]')))scheduleGeometry();
    }
   }
  }
 });
 let testComposer=()=>['请从本地聊天内打开设置。','Open settings from a local chat.'];
 let fonts;
 fonts=createFonts({...options,layoutHidden,onContext(mode,lang,fields){
  contextOn=options.privateOutput&&mode!=='off';
  meter.configure(mode,lang,fields);
 },createPreviewPet:node=>createMiniPet(node,options,motion,true),testComposer:(...args)=>testComposer(...args),onWhisper:whispers.set,onIconStyle:icons.setMode,previewScene,backgroundPercent,onRoomStyle(level,opacity,feedback,enabled,environment,strength,interactive,follow,choice,palette,showMini,miniPosition,manualPercent){
  miniOn=showMini;
  if(miniMode!==miniPosition)pointerX=null;
  miniMode=miniPosition;
  miniPercent=miniPosition==='manual'?manualPercent:({left:0,right:100}[miniPosition]??50);
  sceneChoice=choice||'auto';linked=palette;
  ready=true;
  if(interaction!==interactive||characterMotion!==enabled)clearState();
  interaction=interactive;followPointer=follow;
  environmentMotion=environment;windStrength=strength;
  characterMotion=enabled;dirty=true;stir();
  customOpacity=opacity;backgroundLevel=level==='custom'&&opacity===0?'off':level;inputFeedback=feedback;
  fx.style.opacity=level==='custom'?String(opacity/100):'';
  if(!feedback)clearGlow();
  sync();
 }});
 window.addEventListener('blur',resume);window.addEventListener('focus',resume);
 document.addEventListener('visibilitychange',resume);
 window.navigation?.addEventListener('currententrychange',navigate);
 // The shell can replace its styles or the whole head during a live refresh.
 // Watch only direct children. Reuse our two nodes, including saved font rules.
 const sheets=[style,fonts.sheet];
 let head=document.head;
 const watchStyles=new MutationObserver(()=>{
  if(!document.head)return;
  if(head!==document.head){
   head=document.head;watchStyles.disconnect();observeHead()
  }
  for(const node of sheets)if(!node.isConnected)head.append(node)
 });
 function observeHead(){
  watchStyles.observe(root,{childList:true});
  watchStyles.observe(head,{childList:true});
 }
 observeHead();
 observer.observe(root,{attributes:true,attributeFilter:['class','data-theme','data-color-mode','lang']});
 observer.observe(document.body,{subtree:true,childList:true,attributes:true,
  attributeFilter:['class','style','data-theme','data-color-mode','data-composer-surface-variant','data-composer-utility-rail','data-composer-request-card','data-codex-composer-request-navigation','data-composer-rail-placement',...frameAttrs,'data-wide-markdown-block-kind','data-app-action-sidebar-thread-active','data-app-action-sidebar-thread-id','data-map-composer-conversation','aria-current','data-app-shell-active-page','role','contenteditable','aria-labelledby','aria-label','aria-hidden','data-aria-hidden','data-inert-ed','aria-modal','open','aria-disabled','aria-busy','hidden','inert','disabled','title','data-tooltip','data-composer-trailing-controls']});
 window.addEventListener("resize",scheduleSync);
 const timer=setInterval(scheduleSync,65000);sync();fonts.sync();wakeDraw();
 const reset=()=>{clearState();pet.motionChanged();fonts.previewMotionChanged();dirty=true;sync()};motion.addEventListener('change',reset);contrast.addEventListener('change',reset);
 let closePrivateOutput;
 globalThis.sunroom={greet,...(options.sample||options.study?{armWhisper:whispers.arm,showWhisper:whispers.show,cancelWhisper:whispers.clear}:{}),state:(diagnostics=true)=>({canGreet:!greeted&&editorAvailable()&&focused&&!document.hidden&&ready,
  ...(diagnostics?{iconKinds:icons.kinds()}:{}),editorReady:!!editorAvailable(),composerStyled:!!compose?.hasAttribute('data-sun-composer'),
  ...(options.sample?{mode:view?.mode,alpha:view?.alpha,following:!!watching,interaction,followPointer}:{}),painted:!!clock,active:!!main,busy,composer:!!compose,css:!!style.sheet,characterMotion,characterReady:!!actor,environmentMotion,windStrength,environmentReady:!!wind,...fonts.state()}),
 fonts(...args){fonts.receive(...args);return this.state()},stop(){
  closePrivateOutput?.();meter.clear();whispers.clear();fonts.stop();icons.stop();actor=null;wind=null;
  watchStyles.disconnect();observer.disconnect();watchMath(null);watch(null);bind(null);
  window.removeEventListener('blur',resume);window.removeEventListener('focus',resume);
  window.navigation?.removeEventListener('currententrychange',navigate);
  document.removeEventListener('visibilitychange',resume);
  window.removeEventListener("resize",scheduleSync);cancelAnimationFrame(syncFrame);cancelGeometry();
  clearTimeout(paintTimer);clearInterval(timer);endGesture();cancelDraw();size.disconnect();composerSize.disconnect();cardVisibility.disconnect();cards.clear();nearbyCards.clear();motion.removeEventListener('change',reset);
  contrast.removeEventListener('change',reset);
  useEditor(null);miniEvents.abort();cancelAnimationFrame(miniFrame);pet.mount(false);mini.remove();stage.remove();paintControls(readControls(null));finish();style.remove();endFade();release(art);original?.close();delete globalThis.sunroom
 }};
 if(options.privateOutput){
  // Only the launcher's isolated-world object handle receives this port.
  // Rendered chat attributes can veto delivery. They cannot authorize a sender.
  let binding=null,closed=false,epoch=0,viewKey='',lastPage=null;
  const activePage='[data-app-shell-active-page=true]',activeRow='[data-app-action-sidebar-thread-active=true]';
  // A launcher poll visits every window. Reuse only the lists of candidate
  // elements, never their visibility, IDs, epoch, or delivery decision.
  const candidates=new Map();
  function nodes(scope,selector){
   const saved=candidates.get(selector);
   if(saved?.scope===scope&&scope.isConnected&&!closed)return saved.nodes;
   const nodes=scope.querySelectorAll(selector);
   if(!closed&&scope.isConnected)candidates.set(selector,{scope,nodes});
   return nodes;
  }
  function visibleMark(node){return !node.closest(layoutHidden)&&node.getClientRects().length>0}
  function available(page,last){
   return !!page&&!document.hidden&&!page.closest(unavailable)&&
    !last?.closest(unavailable)&&!editor?.closest(unavailable);
  }
  function lastVisibleMark(marks){
   for(let i=marks.length-1;i>=0;i--)if(visibleMark(marks[i]))return marks[i];
   return null;
  }
  function allVisibleFrom(marks,thread){
   // Matching metadata needs no layout read. A conflicting visible turn
   // must still veto delivery, including while two chats overlap.
   for(const node of marks)if((node.dataset.responseUpdateHost!=='local'||node.dataset.responseUpdateThread!==thread)&&visibleMark(node))return false;
   return true;
  }
  function matches(b){
   const rows=document.querySelectorAll(activeRow),pages=document.querySelectorAll(activePage);
   if(rows.length!==1||pages.length!==1||!document.hasFocus()||document.hidden||!busy)return false;
   const row=rows[0],page=pages[0],marks=page.querySelectorAll('[data-response-update-turn]');
   const last=lastVisibleMark(marks);
   if(!last||!available(page,last)||!allVisibleFrom(marks,b.thread))return false;
   return row===b.row&&page===b.page&&row.dataset.appActionSidebarThreadHostId==='local'&&
    row.dataset.appActionSidebarThreadId==='local:'+b.thread&&last?.dataset.responseUpdateThread===b.thread&&
    last.dataset.responseUpdateHost==='local'&&last.dataset.responseUpdateTurn===b.turn
  }
  function cancel(){
   if(!binding)return;
   clearTimeout(binding.timer);binding.guard.disconnect();binding.events.abort();binding=null;whispers.clear()
  }
  // Only the meter can use this fallback. It never authorizes whispers or a
  // test send. A virtualized conversation may have no mounted response turn.
  const localId=/^(?:local:)?([0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12})$/i;
  const ownerId=value=>value?.match(localId)?.[1]||'';
  function contextThread(page,composerPage,rows,thread,turn,standalone){
   if(!contextLayout||document.hidden||!compose?.isConnected||!editor?.isConnected)return '';
   const pane=composerPage||page||(standalone&&main?.contains(compose)?main:null);
   if(!pane||pane.closest(layoutHidden))return '';
   const owner=ownerId(compose.closest('[data-map-composer-conversation]')?.dataset.mapComposerConversation);
   // During navigation the previous turn may outlive the route change.
   const route=location.protocol==='app:'&&location.pathname.match(/^\/local\/([^/]+)\/?$/);
   const routeId=route?ownerId(route[1]):'';
   if(route&&(!routeId||(new URLSearchParams(location.search).get('hostId')||'local')!=='local'))return '';
   if(pane===page&&turn)return (!owner||owner===thread)&&(!routeId||routeId===thread)?thread:'';
   // Prefer the composer's own page over unrelated tabs or split panes. Accept
   // duplicate sidebar entries only when they identify the same local thread.
   let selected='';
   for(const el of rows){
    if(rows.length>1&&el.closest(layoutHidden))continue;
    const row=el.dataset,id=row.appActionSidebarThreadId;
    if(row.appActionSidebarThreadHostId!=='local'||!id?.startsWith('local:')||!id.slice(6))return '';
    if(selected&&selected!==id.slice(6))return '';
    selected=id.slice(6);
   }
   let body='';
   for(const mark of nodes(pane,'[data-response-update-thread],[data-response-update-turn]')){
    if(!visibleMark(mark))continue;
    const id=mark.dataset.responseUpdateThread;
    if(!id||mark.dataset.responseUpdateHost!=='local'||body&&id!==body)return '';
    body=id;
   }
   let attached=owner;
   if(!body&&!attached){
    for(const portal of pane.querySelectorAll('[data-above-composer-portal][data-above-composer-conversation-id]')){
     if(portal.closest('[hidden],[inert]:not([data-inert-ed=true]),[data-app-shell-active-page=false],[data-message-author-role]'))continue;
     const id=ownerId(portal.dataset.aboveComposerConversationId);
     if(!id)continue;
     if(attached&&attached!==id)return '';
     attached=id;
    }
   }
   const id=body||attached||routeId;
   if(!id||[selected,body,attached,routeId].some(other=>other&&other!==id))return '';
   // A row alone may still belong to the previous chat during navigation.
   return body||routeId||selected||pane.hasAttribute('data-app-shell-shared-local-frame')?id:'';
  }
  // Work can mount two copies of a pinned row, more than one active
  // surface, or just the local transcript and composer. A row or portal
  // alone is never evidence of a response. Conflicting visible IDs veto it.
  function localRow(rows){
   let selected='';
   for(const {dataset:row} of rows){
    const id=row.appActionSidebarThreadId||'';
    const value=id.startsWith('local:')?id.slice(6):ownerId(id);
    if(row.appActionSidebarThreadHostId!=='local'||!value||selected&&value!==selected)return null;
    selected=value;
   }
   return selected;
  }
  function view(){
   // A synchronous context / delivery check can precede the mutation
   // callback in this very task. Drain pending records before any lookup.
   if(guard.takeRecords().length)candidates.clear();
   const pages=[...nodes(document,activePage)].filter(n=>!n.closest(layoutHidden));
   const rows=[...nodes(document,activeRow)].filter(n=>!n.closest(layoutHidden));
   const composerPage=compose?.closest('[data-app-shell-active-page]');
   const attached=compose?.closest('[data-map-composer-conversation]');
   const owner=ownerId(attached?.dataset.mapComposerConversation);
   const scoped=valid&&main?.contains(compose)&&compose.contains(editor)&&!compose.closest(layoutHidden);
   const ordinary=pages.length===1&&composerPage===pages[0];
   // A detached footer can be a sibling of the transcript inside main.
   const pane=scoped&&(composerPage||main);
   const sibling=scoped&&!composerPage&&pages.length===1&&main.contains(pages[0]);
   const page=ordinary||sibling?pages[0]:pane&&(!pages.length||pages.includes(composerPage))?pane:null;
   const marks=page?nodes(page,'[data-response-update-turn]'):[];
   const last=lastVisibleMark(marks),mark=last?.dataset;
   const selected=localRow(rows);
   const body=mark?.responseUpdateThread||'';
   const id=selected||body;
   const consistent=selected!==null&&(!attached||owner&&owner===id)&&
    (!last||mark.responseUpdateHost==='local'&&body===id&&allVisibleFrom(marks,id));
   // In the absence of a unique active page require a confirmed local UUID
   // shared by this pane's composer (or selected row) and its actual turn.
   const corroborated=!!(last&&ownerId(body)===body&&body&&(owner===body||selected===body)&&
    main.contains(last)&&last.closest('[data-app-shell-active-page]')===(sibling?page:composerPage));
   const thread=page&&consistent&&(ordinary||corroborated)?id:'';
   const matching=!!(thread&&last);
   const turn=matching?mark.responseUpdateTurn:'';
   const samePage=!!thread;
   // A new chat can display a placeholder, but must never request another
   // thread's counters. Conflicted IDs and remote hosts still veto the meter.
   const fresh=contextLayout&&scoped&&!document.hidden&&!rows.length&&!attached&&!last&&
    main.matches('[class~="[container-name:home-main-content]"]')&&!main.querySelector('[data-response-update-thread]');
   const contextChat=fresh?'':contextThread(page,composerPage,rows,thread,turn,!pages.length);
   const key=JSON.stringify([thread,turn,document.hidden,contextChat!==thread?contextChat:'']);
   if(key!==viewKey||lastPage!==page){viewKey=key;lastPage=page;epoch++;if(sharedLine){sharedLine=null;whispers.clear()}}
   const final=!!(matching&&mark&&last.matches('[data-final-response]'));
   if(!page||!valid){
    pet.update('',false,'',false);
   }else if(miniOn&&!document.hidden){
    const status=matching?last.closest('[data-talvt-turn-state]')?.dataset.talvtTurnState:null;
    if(status==='interrupted'||status==='failed'||status==='error')pet.stopTurn();
    pet.update(samePage?thread:'',!!(samePage&&thread&&(status==='in_progress'||busy&&stopControl?.isConnected)),
               turn,final&&(!status||status==='complete'||status==='completed'));
   }
   const context=meter.track(contextChat||fresh?compose:null,editor,epoch)&&!!contextChat;
   return {chat:thread,turn,epoch,contextChat,context,contextPending:context&&meter.pending(),dismissed,hasRetained:!!sharedLine,visible:available(page,last),busy,final}
  }
  let sharedLine=null,dismissed=null,lastDrawn=null;
  refreshChatView=view;
  const attachments='[data-composer-attachment-pill],[data-attachment-id],[data-appshot-attachment],[data-office-selection-chip],[data-dependency-chip],[data-composer-attachments-row]:not(:empty),[data-visible-attachments=true]';
  // Codex renders an unaccepted prediction, including its mention icons, inside the editor.
  const prediction='span[data-cumberbatch][inert][aria-hidden=true]';
  function draftText(){
   if(editor.matches('textarea'))return editor.value;
   if(!editor.querySelector(prediction))return editor.textContent;
   const walker=document.createTreeWalker(editor,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT,{
    acceptNode:n=>n.nodeType===Node.TEXT_NODE?NodeFilter.FILTER_ACCEPT:
     n.matches(prediction)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_SKIP
   });
   let text='',n;
   while(n=walker.nextNode())text+=n.data;
   return text;
  }
  function outsidePrediction(node){
   const hint=node.closest(prediction);
   if(node.matches('img.ProseMirror-separator[alt=""]:not([src]):not([srcset])')&&
      node.previousElementSibling?.matches(prediction)&&editor.contains(node))return false;
   return !hint||!editor.contains(hint);
  }
  function canTest(chat,expected=''){
   const v=view();
   if(closed||!editorAvailable()||!v.visible||!v.turn||v.chat!==chat||!document.hasFocus())return ['请回到有消息的本地聊天再测试。','Return to a local chat that already has a message, then test again.'];
   if(v.busy||compose.querySelector('[data-sun-stop]'))return ['当前任务还在进行，等它结束后再测试。','Wait for the current task to finish, then test again.'];
   if(compose.closest(attachments)||[...compose.querySelectorAll(attachments)].some(outsidePrediction)||
      [...editor.querySelectorAll('[contenteditable=false],img,[data-node-view-wrapper]')].some(outsidePrediction))
    return ['输入框里有附件或引用，请先处理后再测试。','Send or remove the attachments or references in the composer, then test again.'];
   if(draftText()!==expected||(!expected&&[...editor.querySelectorAll('p+p')].some(outsidePrediction)))return ['输入框已有草稿，请先处理后再测试。','Send or clear your draft before testing.'];
   return '';
  }
  async function sendTest(chat,line,current){
   const prompt=fonts.translate(
    '晴空之室收尾气泡连接测试。请调用 sunroom_whisper 的 whisper 工具一次，phase 选 closing，text 填「'+line+'」。然后简短结束本轮。',
    'Sunroom closing whisper test. Call the whisper tool from sunroom_whisper once with phase set to closing and text set to this exact marker: “'+line+'”. Then finish with a short reply.'
   );
   const reason=canTest(chat);
   if(reason)return reason;
   const box=editor,initial=view().epoch;
   box.focus({preventScroll:true});
   if(!document.execCommand('insertText',false,prompt))return ['当前输入框无法填入测试消息。','The test message could not be inserted into the composer.'];
   for(let i=0;i<12;i++){
    await new Promise(r=>setTimeout(r,40));
    if(!current()||editor!==box||document.activeElement!==box||view().epoch!==initial||canTest(chat,prompt))
     return ['输入框或聊天已变化，已停止自动发送。','The composer or chat changed. Automatic sending stopped.'];
    const buttons=[...compose.querySelectorAll('[data-composer-trailing-controls] button')].filter(b=>
     !b.closest(unavailable)&&shown(b)&&inView(b)&&icons.composerAction(b)==='send'&&!b.matches(':disabled,[aria-disabled=true],[aria-busy=true]'));
    if(buttons.length===1){buttons[0].click();return ''}
   }
   return 'manual';
  }
  testComposer=(chat,line,current)=>line?sendTest(chat,line,current):canTest(chat);
  // Replacing formula, image or SVG children isn't a change of chat. Inspect
  // only changed subtrees for ownership markers, never rescan the page for
  // every paint. All output entry points still verify the live view directly.
  const mask=['hidden','inert','aria-hidden'];
  const ownership=[activePage,activeRow,'[data-response-update-thread]','[data-response-update-turn]',
   '[data-above-composer-conversation-id]','[data-map-composer-conversation]','[data-talvt-turn-state]'].join(',');
  function carriesView(n){
   return n.nodeType===Node.ELEMENT_NODE&&(n===editor||n.contains(compose)||n.contains(editor)||
    n.matches(ownership)||n.childElementCount>0&&n.querySelector(ownership));
  }
  function viewChanged(records){
   for(const r of records){
    if(r.type==='attributes'){
     if(!mask.includes(r.attributeName)||carriesView(r.target))return true;
    }else{
     for(const n of r.addedNodes)if(carriesView(n))return true;
     for(const n of r.removedNodes)if(carriesView(n))return true;
    }
   }
   return false;
  }
  const guard=new MutationObserver(records=>{
   if(viewChanged(records)){candidates.clear();view()}
  });
  guard.observe(document,{childList:true,subtree:true,attributes:true,attributeFilter:[
   'data-app-shell-active-page','data-app-action-sidebar-thread-active','data-app-action-sidebar-thread-id',
   'data-app-action-sidebar-thread-host-id','data-response-update-thread','data-response-update-turn','data-response-update-host','data-final-response','data-talvt-turn-state',
   'data-map-composer-conversation','data-above-composer-conversation-id',...mask]});
  function moved(e){
   candidates.clear();
   epoch++;meter.clear();sharedLine=null;whispers.clear();
   if(e.type==='visibilitychange'&&!document.hidden)view();
  }
  window.navigation?.addEventListener('currententrychange',moved);
  document.addEventListener('visibilitychange',moved);
  closePrivateOutput=()=>{closed=true;cancel();guard.disconnect();candidates.clear();window.navigation?.removeEventListener('currententrychange',moved);document.removeEventListener('visibilitychange',moved)};
  return Object.freeze({view,connectionRequest:fonts.connectionRequest,connectionReply:fonts.connectionReply,context(chat,expected,usage){
   if(closed)return false;
   const v=view();
   return !!(v.context&&v.contextChat===chat&&v.epoch===expected&&meter.receive(expected,usage))
  },finalSeen(chat,turn){
   const v=view();if(!chat||v.chat!==chat||v.turn===turn&&v.busy)return false;
   return !!lastPage&&[...lastPage.querySelectorAll('[data-final-response][data-response-update-turn]')].some(n=>
    visibleMark(n)&&n.dataset.responseUpdateThread===chat&&n.dataset.responseUpdateTurn===turn&&n.dataset.responseUpdateHost==='local')
  },retain(chat,expected,id,line){
   const v=view();if(closed||v.chat!==chat||v.epoch!==expected||!v.visible||id&&!v.turn)return false;
   if(!id){if(sharedLine){sharedLine=null;whispers.dissolve()}return true}
   if(dismissed?.id===id)return false;
   if(sharedLine?.id===id&&whispers.retained()){
    if(line.phase==='closing')fonts.displayed(chat,line.text,whispers.visible);
    return true
   }
   const token=whispers.arm(true,()=>{dismissed={chat,id};sharedLine=null},lastDrawn!==id);
   if(!token)return false;
   if(!whispers.show(token,line))return false;
   sharedLine={chat,id};lastDrawn=id;return true
  },policy(chat,muted,revision){
   if(view().chat!==chat)return false;
   fonts.chatPolicy(chat,muted,revision);if(muted){sharedLine=null;whispers.clear()}return true
  },deliver(chat,turn,expected,line){
   const v=view();
   if(closed||!chat||!turn||!v.visible||v.chat!==chat||v.turn!==turn||expected!==v.epoch||
      (line.phase==='working'?!v.busy:v.busy||!v.final))return false;
   const token=whispers.arm(true);if(!token)return false;
   sharedLine={chat,turn};return whispers.show(token,line)
  },arm(thread,turn){
   cancel();
   if(closed)return null;
   const b={thread,turn,row:document.querySelector(activeRow),page:document.querySelector(activePage)};
   if(!matches(b))return null;
   const token=whispers.arm();if(!token)return null;
   b.token=token;b.events=new AbortController();
   b.guard=new MutationObserver(changes=>{
    if(changes.some(c=>c.type==='attributes'&&(c.target===b.row||c.target===b.page)||
     [...c.removedNodes].some(n=>n===b.row||n===b.page||n.contains?.(b.row)||n.contains?.(b.page)))||!matches(b))cancel()
   });
   binding=b;
   b.timer=setTimeout(cancel,10000);
   b.guard.observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:[
    'data-app-shell-active-page','data-app-action-sidebar-thread-active','data-app-action-sidebar-thread-id','data-response-update-turn']});
   for(const name of ['blur','pagehide','visibilitychange','beforeinput','compositionstart','pointerdown','keydown'])
    window.addEventListener(name,cancel,{capture:true,signal:b.events.signal});
   window.navigation?.addEventListener('currententrychange',cancel,{signal:b.events.signal});
   return token
  },show(token,line){
   if(!binding||binding.used||binding.token!==token)return false;
   if(!matches(binding)||line?.phase!=='working'){cancel();return false}
   binding.used=true;
   return whispers.show(token,line)
  }})
 }
 return 'ready'
})
