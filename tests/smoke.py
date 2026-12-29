"""Offline structural and renderer check from a new directory with only listed files."""
import argparse
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SOURCE = Path(__file__).resolve().parents[1]


def rendering(root, edge):
    sys.path.insert(0, str(root))
    import engine
    import fontprefs
    assert engine.here == root
    faces = engine.local_faces()
    assert {key:face[:2] for key, face in faces.items()} == {
        'SunroomCloudRound': ['云朵圆体', 308],
        'SunroomLilyNote': ['铃兰手札', 70],
        'SunroomHornPudding': ['龙角布丁', 70],
    }
    assert faces['SunroomCloudRound'][4] == 6763
    supplement = root / 'sunroom-cloud-supplement.woff2'
    supplement.write_bytes(b'synthetic invalid supplement')
    assert engine.local_faces()['SunroomCloudRound'] == faces['SunroomCloudRound'][:3]
    supplement.write_bytes(base64.b64decode(faces['SunroomCloudRound'][3]))
    assert not engine.accepted('https://example.invalid/') and not engine.accepted('app://-/browser')
    assert engine.accepted('app://-/local/example') and not engine.accepted('app://other/local/example')
    assert fontprefs.read(root / 'fonts.v1.json') == (fontprefs.DEFAULT, False)
    background = base64.b64encode((root / 'window.png').read_bytes()).decode('ascii')
    assert engine.art_payload() == (background, True)
    assert 'data:image/webp;base64,' in engine.payload(sample=True)
    override = root / 'local-art.png'
    override.write_bytes(b'not an image')
    assert engine.art_payload() == (background, True)
    override.write_bytes((root / 'mascot.png').read_bytes())
    assert engine.art_payload() == (base64.b64encode(override.read_bytes()).decode('ascii'), False)
    override.unlink()
    assert engine.art_payload() == (background, True)
    animated = engine.payload(sample=True, private_output=True) if edge else None
    (root / 'window.png').unlink()
    assert engine.art_payload()[0] and not engine.art_payload()[1]
    (root / 'placeholder.png').unlink()
    assert engine.art_payload() == ('', False)
    page = root / 'synthetic.html'
    fixture = '''<!doctype html><meta charset="utf-8"><title>合成聊天</title>
<style>body{display:flex;height:100vh}aside{width:210px}main{width:72%;height:92vh}
[data-sun-fonts][data-place=sidebar]{width:100%;margin:0;padding:0}
article{padding:32px}footer{height:100px;width:82%;margin:90px auto}button{min-width:30px}
.footer-A8ZvKV:has([data-thread-composer-backdrop] [data-composer-body])::before{content:"";background:linear-gradient(to bottom,transparent,white)}
.footer-A8ZvKV:has([data-thread-composer-backdrop] [data-composer-body])::after{content:"";background-color:white}
[data-app-shell-surface-backing]::after{content:"";box-shadow:inset 0 0 0 1px gray}
.sticky.bg-surface{background:white}
[class~="after:from-surface"]::after{content:"";background:linear-gradient(white,transparent)}</style>
<div id="shell" style="display:contents"><aside class="app-shell-left-panel"><button aria-label="设置">设置</button></aside>
<main><div class="thread-scroll-container" data-mcp-app-scroll-host><article data-message-author-role="assistant">合成回复。𠮷，繁體，🙂。<pre>print('test')</pre></article></div>
<div class="footer-A8ZvKV absolute pointer-events-none"><div data-thread-scroll-footer="true"><div data-thread-composer-backdrop>
<footer data-composer-surface-variant="default">
<div id="footer-fade" aria-hidden="true" class="background-uNUrfY fade-AcMqqj absolute pointer-events-none from-surface" style="background-image:linear-gradient(transparent,white)"></div>
<div id="footer-fill" aria-hidden="true" class="background-uNUrfY surface-nr8PSS absolute pointer-events-none bg-surface" style="background-color:white"></div>
<div data-composer-body contenteditable="true">合成草稿</div>
<div data-composer-trailing-controls><button aria-label="发送" data-testid="send-button"><svg width="16" height="16"><path d="M0 0 L16 16"/></svg></button></div></footer></div></div></div></main></div>
<output id="result">pending</output><script>window.onerror=()=>{document.querySelector('#result').textContent='error'};
// Headless DOM dumping advances virtual timers while display frames can be suspended.
window.requestAnimationFrame=callback=>setTimeout(()=>callback(performance.now()),16);
window.cancelAnimationFrame=clearTimeout;
// Virtual timers can finish before a single ResizeObserver delivery.
// Supply the real content box for the zero-padding formula fixture only.
window.ResizeObserver=class extends ResizeObserver{
 constructor(callback){super(callback);this.deliver=callback}
 observe(target,options){
  if(!target.hasAttribute('data-test-math'))return super.observe(target,options);
  this.deliver([{target,contentRect:{width:target.clientWidth,height:target.clientHeight}}]);
 }
};
(async()=>{
 const result=document.querySelector('#result');
 const english=location.hash.startsWith('#en');
 document.documentElement.lang=english?'en-US':'zh-CN';
 result.textContent='starting theme';
 if(location.hash==='#motion'){
  document.hasFocus=()=>true;
  // Exercise the active path even on a runner with desktop animations
  // disabled. The separate en-reduced fixture covers the OS preference.
  const query=window.matchMedia.bind(window);
  window.matchMedia=q=>query(q==='(prefers-reduced-motion: reduce)'?'not all':q);
  // The dump-dom virtual clock can expire while the PNG decoder works
  // on another thread. Use a synchronous bitmap for the scheduling test.
  window.createImageBitmap=async()=>{
   const bitmap=new OffscreenCanvas(1122,1402);
   bitmap.getContext('2d').fillRect(0,0,1122,1402);
   return bitmap.transferToImageBitmap();
  };
 }
 const routeFixture=new URL('app://-/index.html');
 const port=await ((location)=>PAYLOAD)(routeFixture);
 if(!port?.view||!port?.context)throw Error('startup');
 if(location.hash==='#motion'){
  // Count paints under virtual time on a synthetic composer.
  const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
  const main=document.querySelector('main'),button=main.querySelector('footer button');
  const editor=main.querySelector('[contenteditable]');
  const click=()=>main.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));
  const proto=CanvasRenderingContext2D.prototype,write=proto.putImageData;
  let patches=0,frames=0;
  proto.putImageData=function(...args){
   if(this.canvas.hasAttribute('data-sun-scenery')&&args[0].width>200)patches++;
   return write.apply(this,args);
  };
  const raf=window.requestAnimationFrame;
  window.requestAnimationFrame=fn=>{if(fn.name==='draw')frames++;return raf(fn)};
  sunroom.fonts({backgroundLevel:'soft',characterMotion:true,environmentMotion:true,interaction:true},false,1,null);
  await pause(650);
  if(!patches||!sunroom.state(false).environmentReady)throw Error('inactive artwork fixture');
  const card=document.createElement('div');
  card.dataset.visualizationFrameAnchor='test';
  card.style.cssText='position:fixed;top:10px;left:420px;width:230px;height:80px';
  main.querySelector('article').append(card);await pause(220);
  patches=0;click();await pause(560);
  if(patches)throw Error('heavy paint behind interactive card');
  card.remove();await pause(180);click();await pause(650);
  if(!patches)throw Error('scene did not resume');
  const ring=document.querySelector('[data-sun-signal]');
  const visible=()=>ring.getContext('2d').getImageData(0,0,ring.width,ring.height).data.some((v,i)=>i%4===3&&v);
  button.setAttribute('aria-label','stop');await pause(380);patches=0;click();await pause(400);
  if(patches||!visible()||ring.width>180||ring.height>180)throw Error('busy ring or scene');
  button.setAttribute('aria-label','send');await pause(4200);
  frames=patches=0;await pause(420);
  if(visible()||frames||patches)throw Error('idle paint loop');
  editor.dispatchEvent(new InputEvent('input',{bubbles:true,data:'x'}));await pause(280);
  if(sunroom.state(false).mode!=='input')throw Error('missing input response');
  await pause(2400);
  if(sunroom.state(false).mode!=='read')throw Error('gaze did not settle');
  window.dispatchEvent(new Event('blur'));await pause(200);frames=patches=0;await pause(400);
  if(frames||patches)throw Error('background paint loop');
  window.dispatchEvent(new Event('focus'));await pause(650);
  if(!patches)throw Error('lost scene on resume');
  // A retained cloud should sit out the scroll burst and do one
  // collision pass after it. Navigation must still clear it immediately.
  const thread=main.querySelector('.thread-scroll-container'),reply=thread.querySelector('article');
  const id='aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee';
  main.dataset.appShellActivePage='true';
  Object.assign(reply.dataset,{responseUpdateThread:id,responseUpdateTurn:'t',responseUpdateHost:'local',finalResponse:''});
  sunroom.fonts({backgroundLevel:'soft',whisperMode:'natural',whisperClosing:true},false,2,null);
  await pause(220);
  const current=port.view(),line={phase:'closing',text:'一起出发'};
  if(!port.policy(id,false,1)||!port.retain(id,current.epoch,'cloud',line))throw Error('retained cloud fixture');
  await pause(900);
  const cloud=document.querySelector('[data-sun-whisper]');
  if(!cloud||!port.view().hasRetained)throw Error('missing retained cloud');
  const scene=main.querySelector('[data-sun-scenery]');
  const queryAll=main.querySelectorAll,rect=scene.getBoundingClientRect;
  let scans=0,measurements=0;
  scene.getBoundingClientRect=function(){measurements++;return rect.call(this)};
  main.querySelectorAll=function(selector){
   if(selector.includes('[data-whisper-avoid]'))scans++;
   return queryAll.call(this,selector);
  };
  patches=0;
  for(let i=0;i<12;i++){
   main.querySelector('[data-thread-scroll-footer]').style.setProperty('--offset',String(i));
   thread.dispatchEvent(new Event('scroll'));
   await pause(22);
   if(scans||measurements||patches||getComputedStyle(cloud).visibility!=='hidden')throw Error('work during continuous scroll');
  }
  await pause(260);
  if(scans||measurements!==1||!cloud.isConnected||getComputedStyle(cloud).visibility!=='visible')
   throw Error('cloud did not reuse targets '+scans+'/'+measurements);
  const obstacle=document.createElement('div');
  obstacle.hidden=true;main.append(obstacle);
  thread.dispatchEvent(new Event('scroll'));await pause(200);
  if(scans!==1||!cloud.isConnected)throw Error('new obstacle did not invalidate cloud targets');
  obstacle.dataset.whisperAvoid='';
  thread.dispatchEvent(new Event('scroll'));await pause(200);
  if(scans!==2||!cloud.isConnected)throw Error('changed obstacle did not invalidate cloud targets');
  delete scene.getBoundingClientRect;
  thread.dispatchEvent(new Event('scroll'));
  reply.dataset.responseUpdateThread='bbbbbbbb-bbbb-4ccc-8ddd-eeeeeeeeeeee';
  if(port.view().hasRetained||cloud.isConnected)throw Error('old cloud retained during scroll');
  await pause(200);
  if(scans!==2||document.querySelector('[data-sun-whisper]'))throw Error('stale cloud returned');
  delete main.querySelectorAll;
  sunroom.stop();frames=0;await pause(250);
  if(frames)throw Error('scene timer survived stop');
  result.textContent='passed';return;
 }
 if(location.hash==='#desktop'){
  // Actual private-output mode, backed by synthetic policies only.
  const id='aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee';
  document.querySelector('main').dataset.appShellActivePage='true';
  Object.assign(document.querySelector('article').dataset,{responseUpdateThread:id,responseUpdateTurn:'t',responseUpdateHost:'local'});
  const settings=(mode,closing,rev)=>sunroom.fonts({whisperMode:mode,whisperWorking:false,whisperClosing:closing},false,rev,null);
  settings('off',true,1);
  for(let i=0;i<4;i++)await new Promise(requestAnimationFrame);
  const root=document.querySelector('[data-sun-fonts]').shadowRoot;
  root.querySelector('[aria-haspopup=dialog]').click();
  const panel=root.querySelector('iframe').contentDocument.body.firstElementChild.shadowRoot;
  const master=panel.querySelector('#whisper-enabled'),mute=panel.querySelector('#whisper-muted');
  if(master.disabled||master.checked||!mute.disabled)throw Error('relay-off settings');
  settings('natural',true,2);
  if(!port.policy(id,true,3)||!mute.checked||mute.disabled)throw Error('failed to receive mute');
  mute.click();
  settings('off',true,3);settings('natural',true,4);
  if(!mute.disabled||mute.checked)throw Error('stale relay policy on re-enable');
  if(!port.policy(id,true,3)||!mute.checked||mute.disabled)throw Error('fresh mute not accepted');
  settings('natural',false,5);settings('natural',true,6);
  if(!mute.disabled||mute.checked)throw Error('stale policy after disabling both phases');
  panel.querySelector('#cancel').click();
  sunroom.stop();result.textContent='passed';return;
 }
 for(let i=0;i<3;i++)await new Promise(requestAnimationFrame);
 const s=sunroom.state();
 if(!s.painted||!s.composerStyled||s.characterReady||s.environmentReady)throw Error('empty artwork fallback '+JSON.stringify(s));
 if(document.querySelectorAll('[data-sun-decor]').length!==1)throw Error('duplicate decor');
 // The host can drop stylesheet nodes without replacing any chat elements.
 const sheets=['sky-room-css','sun-font-overrides'].map(id=>document.getElementById(id));
 for(const el of sheets)el.remove();
 await Promise.resolve();
 if(sheets.some(el=>el.parentNode!==document.head||!el.sheet))throw Error('missing style after shell refresh');
 const settingsRoot=document.querySelector('[data-sun-fonts]').shadowRoot;
 const entry=settingsRoot.querySelector('[aria-haspopup=dialog]');
 entry.click();
 const settingsDoc=settingsRoot.querySelector('iframe').contentDocument;
 let panel=settingsDoc.body.firstElementChild.shadowRoot;
 const label=(id,expected)=>{if(panel.querySelector(id).textContent!==expected)throw Error('settings label '+id)};
 label('#title',english?'Sunroom settings':'晴空之室设置');
 label('#connect-whisper',english?'Connect and test':'连接并测试');
 const panelColor=id=>getComputedStyle(panel.querySelector(id)).backgroundColor;
 if(panelColor('#panel')!=='rgb(247, 248, 255)'||panelColor('.paper')!=='rgb(251, 250, 255)')throw Error('light settings palette');
 settingsDoc.body.firstElementChild.setAttribute('dark','');
 if(panelColor('#panel')!=='rgb(38, 43, 66)'||panelColor('.paper')!=='rgb(44, 48, 71)')throw Error('dark settings palette');
 settingsDoc.body.firstElementChild.removeAttribute('dark');
 const selectLanguage=value=>{
  const control=panel.querySelector('#language');
  control.value=value;control.dispatchEvent(new Event('change'));
 };
 const reopen=()=>{
  entry.click();panel=settingsRoot.querySelector('iframe').contentDocument.body.firstElementChild.shadowRoot;
 };
 const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
 // Capture only the synthetic preview's renderer to check the poses actually drawn.
 const preview=panel.querySelector('#preview-pet'),attachPreview=preview.attachShadow.bind(preview);
 let sprites;
 preview.attachShadow=init=>(sprites=attachPreview(init));
 panel.querySelector('#tab-dragon').click();
 if(panel.querySelector('#pane-dragon').hidden||!panel.querySelector('#pane-dragon #mini-dragon'))throw Error('dragon tab');
 const track=preview.parentElement;
 const play=name=>panel.querySelector('.preview-actions [data-pose="'+name+'"]').click();
 const pose=()=>sprites.querySelector('.pose.active').dataset.pose;
 const previewTravel=sprites.querySelector('#travel'),figure=sprites.querySelector('#figure');
 const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
 if(location.hash.endsWith('reduced')&&!still)throw Error('reduced motion fixture');
 track.style.width='114px';
 result.textContent='loading preview images';
 async function loadedImage(image){
  if(!image.complete)await new Promise((resolve,reject)=>{image.onload=resolve;image.onerror=()=>reject(Error('preview image load'))});
  if(!image.naturalWidth)throw Error('empty preview image');
 }
 for(const image of sprites.querySelectorAll('img'))await loadedImage(image);
 result.textContent='loading preview sheets';
 for(const cell of sprites.querySelectorAll('.cel')){
  const image=new Image();image.src=cell.style.backgroundImage.slice(5,-2);await loadedImage(image);
 }
 const checkPose=async(action,expected)=>{
  result.textContent='playing '+action;
  play(action);await sleep(230);
  if(preview.dataset.petState!==action||pose()!==expected)throw Error('preview pose '+action);
 };
 await checkPose('wave','wave');
 await checkPose('wave','wave');
 await checkPose('nap','sleep');
 if(!sprites.querySelector('.active .snore'))throw Error('missing nap detail');
 await checkPose('stretch','stretch');
 play('jump');await sleep(600);
 if(pose()!=='jump'||(!still&&!figure.style.transform.includes('translateY(-')))throw Error('preview jump');
 await sleep(1100);
 if(preview.dataset.petState!=='rest')throw Error('jump did not land');
 await checkPose('walk','walk');
 if(!still){
  const edge=track.clientWidth-preview.offsetLeft-preview.offsetWidth-4;
  let peak=0,turned=false;
  for(let i=0;i<60&&preview.dataset.petState==='walk';i++){
   const x=parseFloat(previewTravel.style.transform.slice(11))||0;
   if(x>edge+1)throw Error('preview walk escaped track');
   peak=Math.max(peak,x);
   turned||=peak>5&&x<peak-2;
   await sleep(100);
  }
  if(Math.abs(peak-edge)>1||!turned)throw Error('preview walk missed edge or return');
 }else{
  if(figure.style.transform||previewTravel.style.transform)throw Error('reduced motion preview moved');
  await sleep(800);
 }
 if(preview.dataset.petState!=='rest'||previewTravel.style.transform)throw Error('preview did not return to rest');
 track.style.width='';
 play('nap');panel.querySelector('#tab-room').click();
 if(preview.dataset.petState!=='rest')throw Error('preview continued on hidden tab');
 panel.querySelector('#tab-dragon').click();
 const position=panel.querySelector('#mini-dragon-position');
 if(position.selectedOptions[0].textContent!==(english?'Follow the cursor':'跟随光标'))throw Error('pet position');
 position.value='manual';position.dispatchEvent(new Event('change'));
 const slider=panel.querySelector('#mini-dragon-percent');
 if(slider.parentElement.hidden||slider.getAttribute('aria-label')!==(english?'Horizontal position':'水平位置'))throw Error('manual pet position');
 slider.value='34';slider.dispatchEvent(new Event('input'));
 selectLanguage(english?'zh-CN':'en');
 label('#tab-dragon',english?'小龙娘':'Little Dragon');
 label('#connect-whisper',english?'连接并测试':'Connect and test');
 if(panel.querySelector('#pane-dragon').hidden||position.value!=='manual'||slider.value!=='34')throw Error('language switch lost draft');
 const settingsFrame=settingsRoot.querySelector('iframe');
 settingsFrame.style.width='310px';
 const tabBar=panel.querySelector('.tabs');
 if(tabBar.scrollWidth>tabBar.clientWidth+1||!slider.getBoundingClientRect().width)throw Error('narrow dragon settings '+[tabBar.scrollWidth,tabBar.clientWidth,slider.getBoundingClientRect().width]);
 settingsFrame.style.width='';
 play('jump');panel.querySelector('#cancel').click();await sleep(300);
 if(preview.dataset.petState!=='rest'||pose()!=='rest')throw Error('preview continued after close');
 reopen();
 label('#title',english?'Sunroom settings':'晴空之室设置');
 if(panel.querySelector('#language').value!=='auto'||position.value!=='follow')throw Error('cancel language or pet changes');
 const override=english?'zh-CN':'en';
 selectLanguage(override);
 panel.querySelector('#save').click();reopen();
 label('#title',english?'晴空之室设置':'Sunroom settings');
 if(panel.querySelector('#language').value!==override||JSON.parse(localStorage.getItem('sunroom.demo.v1')).language!==override)throw Error('saved language');
 selectLanguage('auto');
 panel.querySelector('#save').click();reopen();
 panel.querySelector('#tab-fonts').click();
 label('[data-key=body] span',english?'Use Codex default':'跟随 Codex');
 panel.querySelector('#cancel').click();
 const composerBox=document.querySelector('[data-composer-surface-variant]');
 const inputBox=composerBox.querySelector('[contenteditable]');
 // Exercise the private port with synthetic chat IDs only. No rollout is opened.
 result.textContent='testing context window';
 const currentRow=document.querySelector('aside button'),reply=document.querySelector('article');
 document.querySelector('main').dataset.appShellActivePage='true';
 Object.assign(currentRow.dataset,{appActionSidebarThreadActive:'true',appActionSidebarThreadId:'local:a',appActionSidebarThreadHostId:'local'});
 Object.assign(reply.dataset,{responseUpdateThread:'a',responseUpdateTurn:'a1',responseUpdateHost:'local'});
 const meter=()=>document.querySelector('[data-sun-context]'),chip=()=>meter()?.firstChild;
 const selectDisplay=mode=>panel.querySelector('#context-display input[value='+mode+']').click();
 const openRoom=()=>{reopen();panel.querySelector('#tab-room').click()};
 const v=port.view();
 if(!v.context||!port.context('a',v.epoch,[32001,100000]))throw Error('missing current context');
 await sleep(60);
 if(chip().innerText.trim()!=='32%'||!chip().getAttribute('aria-label').includes('32,001'))throw Error('compact context');
 // The strip is outside the native surface and never steals typing space.
 const beforeHeight=composerBox.offsetHeight;
 if(!port.context('a',v.epoch,[90000,100000,872000000,1790000,784800000,45.5]))throw Error('extended usage');
 await sleep(80);
 const summary=chip().textContent;
 // The label, numbers and units follow UI type changes without reloading.
 const digit=chip().querySelector('b');
 for(const family of ['monospace','serif']){
  document.documentElement.style.setProperty('--font-ui-family',family);
  if(getComputedStyle(digit).fontFamily!==family||getComputedStyle(chip()).fontFamily!==family)
   throw Error('meter font diverged from Codex');
 }
 document.documentElement.style.removeProperty('--font-ui-family');
 if(!meter().hasAttribute('data-near-limit')||!['872M','1.79M','90%','≈45.5 t/s'].every(n=>summary.includes(n)))
  throw Error('bad usage summary '+summary);
 if(chip().getBoundingClientRect().top<composerBox.getBoundingClientRect().bottom||beforeHeight!==composerBox.offsetHeight)
  throw Error('strip inside editor');
 const metric=key=>panel.querySelector('#context-fields input[value='+key+']');
 const fieldKeys=['input','output','cache','rate','window'];
 openRoom();
 for(const key of fieldKeys){
  if(!metric(key)?.checked)throw Error('missing default field '+key);
  metric(key).click();
  if(!panel.querySelector('[data-preview='+key+']').hidden)throw Error('field preview '+key);
  metric(key).click();
 }
 // Cancel must leave the bar untouched. Narrow displays must never hide the last field.
 metric('input').click();panel.querySelector('#cancel').click();openRoom();
 if(!metric('input').checked)throw Error('field cancel');
 for(const key of fieldKeys)if(key!=='rate')metric(key).click();
 if(!metric('rate').disabled)throw Error('empty selection allowed');
 panel.querySelector('#save').click();await sleep(60);
 if(JSON.parse(localStorage.getItem('sunroom.demo.v1')).contextFields.join()!=='rate')throw Error('fields not saved');
 const aria=()=>chip().getAttribute('aria-label');
 if(!aria().includes('45.5')||['872','1,790','90%','100,000'].some(n=>aria().includes(n))||meter().hasAttribute('data-near-limit'))
  throw Error('disabled fields leaked into details');
 composerBox.style.width='129px';await sleep(90);
 if(!chip().innerText.includes('45.5')||chip().offsetWidth>meter().clientWidth)throw Error('rate only at 129px');
 if(!port.context('a',v.epoch,[871,1000])||!chip().innerText.trim()||aria().includes('871'))throw Error('legacy packet with hidden context');
 composerBox.style.width='';openRoom();
 selectDisplay('detailed');
 if(!metric('window').checked||panel.querySelector('#context-remaining').hidden)throw Error('detailed requires window');
 metric('window').click();
 if(!panel.querySelector('#context-display input[value=compact]').checked)throw Error('compact selection');
 selectDisplay('off');panel.querySelector('#save').click();
 openRoom();selectDisplay('compact');
 if(metric('window').checked||!metric('rate').checked)throw Error('off lost field choice');
 panel.querySelector('#reset-room').click();
 if(fieldKeys.some(key=>!metric(key).checked))throw Error('reset field choice');
 panel.querySelector('#save').click();port.view();await sleep(60);
 if(port.context('a',v.epoch,[8,10,1,2,2,1])||port.context('a',v.epoch,[8,10,1,2,1,-1]))throw Error('invalid usage');
 if(!port.context('a',v.epoch,[32001,100000])||meter().hasAttribute('data-near-limit'))throw Error('reset threshold');
 await sleep(50);
 // Model the paired accessibility attributes placed outside a menu or image
 // preview. Keep the very same nodes during event-driven reconciliation.
 const shell=document.querySelector('#shell');
 const kept=['[data-sun-decor]','[data-sun-icon]','[data-sun-fonts]','[data-sun-mini-girl]','[data-sun-context]']
  .map(selector=>document.querySelector(selector));
 if(kept.some(n=>!n))throw Error('missing overlay fixture');
 let detached=false;
 const removed=new MutationObserver(records=>{
  if(records.some(r=>[...r.removedNodes].some(n=>kept.includes(n))))detached=true;
 });
 removed.observe(document.body,{subtree:true,childList:true});
 for(const [role,attr,flag] of [['menu','aria-hidden','data-aria-hidden'],['dialog','aria-hidden','data-aria-hidden'],['dialog','inert','data-inert-ed']]){
  const popup=document.createElement('div');
  popup.setAttribute('role',role);popup.tabIndex=-1;
  if(role==='dialog')popup.setAttribute('aria-modal','true');
  else popup.dataset.radixMenuContent='';
  popup.style.cssText='position:fixed;inset:40px 50px auto auto;width:260px';
  popup.innerHTML='<main style="height:300px"><div data-composer-surface-variant><textarea></textarea></div></main>';
  document.body.append(popup);popup.focus();
  shell.setAttribute(flag,'true');shell.setAttribute(attr,'true');
  await sleep(720);
  const covered=port.view();
  if(covered.visible||sunroom.state().editorReady||covered.epoch!==v.epoch||chip()?.innerText.trim()!=='32%'||
     !composerBox.hasAttribute('data-sun-composer')||!shell.querySelector('[data-sun-sidebar]')||
     shell.getAttribute(attr)!=='true'||popup.querySelector('[data-sun-room],[data-sun-composer]')||
     kept.some(n=>!n.isConnected))throw Error('lost theme or exposed input under '+role+' '+attr);
  if(role==='dialog'&&getComputedStyle(kept[3]).visibility!=='hidden')throw Error('pet covers preview');
  shell.removeAttribute(attr);shell.removeAttribute(flag);popup.remove();
  await sleep(60);
  if(!port.view().visible||!sunroom.state().editorReady||port.view().epoch!==v.epoch||
     getComputedStyle(kept[3]).visibility==='hidden'||chip()?.innerText.trim()!=='32%')throw Error('overlay recovery');
 }
 removed.disconnect();
 if(detached)throw Error('overlay remounted the theme');
 chip().focus();
 if(!document.querySelector('[data-sun-context-tip]')?.textContent.includes('67,999'))throw Error('keyboard context');
 chip().blur();
 openRoom();
 label('#context-title',english?'Context window':'上下文占用');
 const opacity=panel.querySelector('#background-opacity');
 for(const n of [0,100,48]){
  opacity.value=n;opacity.dispatchEvent(new Event('input'));
  if(Number(panel.querySelector('#scene-preview').style.opacity)!==n/100)throw Error('opacity preview');
 }
 selectDisplay('off');panel.querySelector('#cancel').click();
 openRoom();
 if(panel.querySelector('#context-display input:checked').value!=='compact')throw Error('cancel context');
 if(opacity.value!=='35')throw Error('cancel opacity');
 opacity.value=48;opacity.dispatchEvent(new Event('input'));
 selectDisplay('detailed');panel.querySelector('#save').click();await sleep(60);
 if(getComputedStyle(document.querySelector('.sun-layer')).opacity!=='0.48')throw Error('save opacity');
 if(!chip().innerText.includes(english?'68k left':'剩余 68k')||JSON.parse(localStorage.getItem('sunroom.demo.v1')).contextDisplay!=='detailed')throw Error('detailed context');
 composerBox.style.width='260px';await sleep(750);
 if(chip().innerText.trim()!=='32%')throw Error('narrow context '+composerBox.offsetWidth+' '+chip().innerText);
 composerBox.style.width='';
 openRoom();selectDisplay('off');panel.querySelector('#save').click();
 if(meter()||port.view().context||port.context('a',v.epoch,[1,2]))throw Error('disabled context');
 openRoom();panel.querySelector('#reset-room').click();
 if(opacity.value!=='35')throw Error('reset opacity');
 if(!panel.querySelector('#context-display input[value=compact]').checked)throw Error('reset context');
 panel.querySelector('#save').click();
 sunroom.fonts({miniDragon:false,whisperMode:'off'},false,21,null);await sleep(80);
 const a=port.view();
 if(document.querySelector('[data-sun-mini-girl]')||!port.context('a',a.epoch,[5,10])||chip().innerText.trim()!=='50%')throw Error('context requires a pet');
 currentRow.dataset.appActionSidebarThreadId='local:b';await sleep(10);
 if(meter()||port.context('a',a.epoch,[5,10]))throw Error('conflicting sidebar');
 reply.dataset.responseUpdateThread='b';
 const b=port.view();
 const pending=english?'Pending':'待更新';
 if(!b.context||chip().innerText.trim()!==pending||port.context('a',a.epoch,[5,10]))throw Error('old chat reading');
 if(!port.context('b',b.epoch,[3,10])||!port.context('b',b.epoch,null)||chip().innerText.trim()!==pending)throw Error('compaction reset');
 chip().focus();
 const tipText=()=>document.querySelector('[data-sun-context-tip]')?.textContent;
 if(!tipText()?.includes(english?'Waiting':'正在等待')||getComputedStyle(chip()).cursor==='help')throw Error('missing pending tooltip');
 if(!port.context('b',b.epoch,'unavailable')||!tipText().includes(english?'retry':'重试'))throw Error('missing log status');
 if(!port.context('b',b.epoch,[12345,null])||!tipText().includes('12,345')||tipText().includes('%')||chip().innerText.includes('%'))throw Error('unknown limit');
 if(!port.context('b',b.epoch,[12345,20000])||!tipText().includes('62%'))throw Error('measurement recovery');
 chip().blur();
 reply.dataset.responseUpdateTurn='b2';
 if(port.context('b',b.epoch,[1,10]))throw Error('stale epoch');
 reply.removeAttribute('data-response-update-turn');
 if(port.view().contextChat!=='b'||port.view().turn)throw Error('meter requires a mounted turn');
 const pane=document.querySelector('main');
 delete pane.dataset.appShellActivePage;
 delete currentRow.dataset.appActionSidebarThreadActive;
 if(port.view().contextChat!=='b'||port.view().chat)throw Error('standalone local transcript');
 currentRow.dataset.appActionSidebarThreadActive='true';
 pane.dataset.appShellActivePage='true';
 reply.removeAttribute('data-response-update-thread');
 if(port.view().context||meter())throw Error('sidebar alone identified a chat');
 const owner='aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee';
 currentRow.dataset.appActionSidebarThreadId='local:'+owner;
 const frameOwner=composerBox.parentElement;
 frameOwner.dataset.mapComposerConversation=owner;
 // Work's local pane may have no active-page wrapper or sidebar row.
 const workTurn='bbbbbbbb-bbbb-4ccc-8ddd-eeeeeeeeeeee';
 delete pane.dataset.appShellActivePage;
 delete currentRow.dataset.appActionSidebarThreadActive;
 Object.assign(reply.dataset,{responseUpdateThread:owner,responseUpdateTurn:workTurn,finalResponse:''});
 sunroom.fonts({whisperMode:'natural',whisperClosing:true},false,22,null);
 await sleep(40);
 const work=port.view(),line={phase:'closing',text:'小云收到试信啦。'};
 if(work.chat!==owner||work.turn!==workTurn||!work.visible||!work.final||!port.finalSeen(owner,workTurn))
  throw Error('Work local turn');
 if(!port.policy(owner,false,1)||!port.retain(owner,work.epoch,'example',line)||!port.view().hasRetained)
  throw Error('Work missing whisper');
 frameOwner.dataset.mapComposerConversation=workTurn;
 if(port.view().chat||port.view().hasRetained||port.retain(owner,work.epoch,'old',line))
  throw Error('Work composer changed');
 frameOwner.dataset.mapComposerConversation=owner;
 reply.dataset.responseUpdateHost='remote';
 if(port.view().chat||port.finalSeen(owner,workTurn))throw Error('Work remote response');
 reply.dataset.responseUpdateHost='local';
 routeFixture.pathname='/local/'+workTurn;
 if(port.view().context||meter())throw Error('navigation kept previous thread counters');
 routeFixture.pathname='/local/'+owner;
 routeFixture.search='?hostId=remote';
 if(port.view().context||meter())throw Error('remote route exposed local counters');
 routeFixture.search='';
 if(port.view().contextChat!==owner)throw Error('matching local route rejected');
 routeFixture.pathname='/index.html';
 const workBody=reply.parentElement;
 workBody.dataset.appShellActivePage='true';
 if(port.view().chat!==owner||!port.finalSeen(owner,workTurn))throw Error('Work sibling footer');
 delete workBody.dataset.appShellActivePage;
 const oldPage=document.createElement('section');
 oldPage.dataset.appShellActivePage='true';document.body.append(oldPage);
 pane.dataset.appShellActivePage='true';currentRow.dataset.appActionSidebarThreadActive='true';
 const pinned=currentRow.cloneNode(true);currentRow.after(pinned);
 if(port.view().chat!==owner||!port.finalSeen(owner,workTurn))throw Error('Work duplicate row or background tab');
 pinned.dataset.appActionSidebarThreadId='local:'+workTurn;
 if(port.view().chat)throw Error('Work conflicting selection');
 pinned.remove();oldPage.remove();
 reply.hidden=true;
 if(port.view().turn||port.finalSeen(owner,workTurn))throw Error('hidden Work turn');
 reply.hidden=false;
 if(port.retain(owner,work.epoch,'old',line))throw Error('Work stale view');
 if(!port.policy(owner,true,2)||port.retain(owner,port.view().epoch,'muted',line))throw Error('Work mute ignored');
 port.policy(owner,false,3);
 sunroom.fonts({whisperMode:'off'},false,23,null);
 delete reply.dataset.responseUpdateThread;delete reply.dataset.responseUpdateTurn;delete reply.dataset.finalResponse;
 const noReply=port.view();
 if(noReply.contextChat!==owner||noReply.turn||!port.context(owner,noReply.epoch,[1,5]))throw Error('composer identity');
 const duplicateRow=currentRow.cloneNode(true);currentRow.after(duplicateRow);
 if(port.view().contextChat!==owner)throw Error('duplicate sidebar item');
 duplicateRow.dataset.appActionSidebarThreadId='local:b';
 if(port.view().contextChat||meter())throw Error('ambiguous selection');
 duplicateRow.remove();
 const extraPage=document.createElement('div');
 extraPage.dataset.appShellActivePage='true';document.body.append(extraPage);
 if(port.view().contextChat!==owner||port.view().chat)throw Error('unrelated page interfered');
 extraPage.remove();
 currentRow.dataset.appActionSidebarThreadId='local:b';
 if(port.view().context||meter()||port.context(owner,noReply.epoch,[1,5]))throw Error('composer switch leaked context');
 delete frameOwner.dataset.mapComposerConversation;
 const portal=document.createElement('div');
 portal.dataset.aboveComposerPortal='';portal.dataset.aboveComposerConversationId=owner;
 frameOwner.append(portal);
 currentRow.dataset.appActionSidebarThreadId='local:'+owner;
 portal.setAttribute('aria-hidden','true');
 if(port.view().contextChat!==owner)throw Error('composer portal identity');
 pane.classList.add('[container-name:home-main-content]');
 pane.dataset.appShellSharedLocalFrame='';
 delete currentRow.dataset.appActionSidebarThreadActive;
 const homeView=port.view();
 if(homeView.contextChat||homeView.context||!meter()||chip().innerText.trim()!==pending)
  throw Error('new chat reused previous portal counters');
 pane.classList.remove('[container-name:home-main-content]');
 delete pane.dataset.appShellSharedLocalFrame;
 currentRow.dataset.appActionSidebarThreadActive='true';
 currentRow.dataset.appActionSidebarThreadHostId='remote';
 if(port.view().context||meter())throw Error('remote chat accepted');
 currentRow.dataset.appActionSidebarThreadHostId='local';
 portal.remove();
 currentRow.dataset.appActionSidebarThreadId='local:b';
 reply.dataset.responseUpdateThread='b';
 reply.dataset.responseUpdateTurn='b2';
 sunroom.fonts({miniDragon:true},false,24,null);await sleep(80);
 const mini=document.querySelector('[data-sun-mini-girl]');
 mini.style.transition='none';
 // A virtual desktop switch can remount the meter after the fixed pet has
 // measured the composer. The margin shifts the footer without resizing it.
 {
  const outer=composerBox.closest('[data-thread-scroll-footer]'),wrap=composerBox.parentElement;
  const restore=[outer,wrap,composerBox].map(n=>n.style.cssText);
  outer.style.cssText='position:fixed;bottom:16px;left:250px;width:640px;anchor-scope:--thread-composer';
  wrap.style.cssText='display:flex;flex-direction:column;--thread-composer-anchor:--thread-composer';
  composerBox.style.cssText='height:110px;width:600px;margin:0';
  const css=document.createElement('style');
  css.textContent='[data-thread-composer-backdrop] footer {anchor-name:var(--thread-composer-anchor)}';
  document.head.prepend(css);
  const gap=()=>mini.getBoundingClientRect().bottom-composerBox.getBoundingClientRect().top;
  const assertSeat=phase=>{
   if(!mini.isConnected||Math.abs(gap()-5)>1)throw Error('stale pet after '+phase+' gap '+gap());
  };
  await sleep(100);assertSeat('footer mount');
  if(getComputedStyle(composerBox).backdropFilter!=='none')throw Error('composer resamples scrolling background');
  for(let pass=0;pass<2;pass++){
   Object.defineProperty(document,'hidden',{configurable:true,value:true});
   window.dispatchEvent(new Event('blur'));document.dispatchEvent(new Event('visibilitychange'));port.view();
   if(mini.isConnected||meter())throw Error('stale pet or meter on hidden desktop');
   delete document.hidden;
   document.dispatchEvent(new Event('visibilitychange'));window.dispatchEvent(new Event('focus'));
   await sleep(80);const active=port.view();
   if(!port.context('b',active.epoch,[3,10]))throw Error('desktop usage binding');
   await sleep(100);assertSeat('desktop return');
  }
  if(CSS.supports('top:anchor(--seat top)')){
   if(!getComputedStyle(composerBox).anchorName.includes('--thread-composer'))throw Error('native composer anchor replaced');
   css.sheet.insertRule('[data-thread-scroll-footer]{bottom:52px!important}',1);
   await sleep(75);assertSeat('position-only shift');
  }
  css.remove();
  [outer,wrap,composerBox].forEach((n,i)=>n.style.cssText=restore[i]);
  await sleep(100);assertSeat('footer restore');
 }
 const boxRect=composerBox.getBoundingClientRect(),spriteWidth=mini.getBoundingClientRect().width;
 const start=boxRect.left+3,travel=boxRect.width-spriteWidth-6;
 const step=()=>new Promise(requestAnimationFrame);
 const miniLeft=()=>mini.getBoundingClientRect().left;
 function movePointer(x){inputBox.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,clientX:x}))}
 function checkPosition(expected){if(Math.abs(miniLeft()-expected)>1)throw Error('mini position '+miniLeft()+' expected '+expected)}
 movePointer(boxRect.right);await step();checkPosition(start+travel);
 inputBox.focus();
 document.getSelection().collapse(inputBox.firstChild,0);
 document.dispatchEvent(new Event('selectionchange'));await step();checkPosition(start);
 document.getSelection().collapse(inputBox.firstChild,inputBox.firstChild.length);
 inputBox.dispatchEvent(new Event('input',{bubbles:true}));await step();
 if(miniLeft()<=start)throw Error('mini did not follow the typing caret');
 {
  // Keep repeat input off the full discovery path, even when the host
  // moves its footer and changes button classes/labels on every key.
  await sleep(210);
  const actions=composerBox.querySelector('[data-composer-trailing-controls]');
  const button=actions.querySelector('button'),bar=composerBox.closest('[data-thread-scroll-footer]');
  let currentButton=button;
  const queryAll=document.querySelectorAll,measure=Range.prototype.getClientRects;
  let full=0,reads=0;
  document.querySelectorAll=function(selector){
   if(selector.includes('ComposerLayoutRoot'))full++;
   return queryAll.call(this,selector);
  };
  Range.prototype.getClientRects=function(){reads++;return measure.call(this)};
  document.getSelection().collapse(inputBox.firstChild,0);
  for(let i=0;i<12;i++){
   inputBox.dispatchEvent(new KeyboardEvent('keydown',{key:'Delete',repeat:i>0,bubbles:true}));
   inputBox.style.setProperty('--draft-rev',String(i));
   bar.style.setProperty('--offset',String(i));
   actions.classList.toggle('editing');
   const oldButton=currentButton;
   currentButton=i===11?button:document.createElement('button');
   currentButton.setAttribute('aria-label',i%2?'发送':'发送消息');
   oldButton.replaceWith(currentButton);
   inputBox.dispatchEvent(new InputEvent('input',{inputType:'deleteContentForward',bubbles:true}));
   document.dispatchEvent(new Event('selectionchange'));
   await sleep(22);
   if(oldButton.hasAttribute('data-sun-send')||!currentButton.hasAttribute('data-sun-send'))throw Error('send marker did not move');
   if(full||reads||composerBox.querySelector('[data-sun-input-glow]'))throw Error('extra work on repeat '+full+'/'+reads);
  }
  await sleep(240);
  if(!reads||full)throw Error('repeat did not settle locally '+full+'/'+reads);
  checkPosition(start);
  reads=0;
  inputBox.dispatchEvent(new CompositionEvent('compositionstart',{bubbles:true}));
  for(let i=0;i<6;i++){
   inputBox.dispatchEvent(new InputEvent('input',{inputType:'insertCompositionText',isComposing:true,bubbles:true}));
   document.dispatchEvent(new Event('selectionchange'));
   await sleep(18);
  }
  if(reads||full)throw Error('measured provisional composition');
  inputBox.dispatchEvent(new CompositionEvent('compositionend',{bubbles:true}));
  await sleep(220);
  if(!reads||full)throw Error('composition did not settle');
  button.setAttribute('aria-label','stop');await sleep(60);
  if(full||!sunroom.state(false).busy||!composerBox.hasAttribute('data-sun-composer-busy'))throw Error('send transition');
  button.setAttribute('aria-label','发送');await sleep(60);
  if(full||sunroom.state(false).busy||composerBox.hasAttribute('data-sun-composer-busy'))throw Error('stop transition');
  // A visualization can acquire its markers after insertion and become
  // nested. Both directions must update pet clearance without a page scan.
  const frame=document.createElement('div'),inner=document.createElement('div');
  const seat=composerBox.getBoundingClientRect();
  frame.style.cssText='position:fixed;top:'+(seat.top-128)+'px;left:'+seat.left+'px;width:'+seat.width+'px;height:128px';
  inner.style.cssText='width:100%;height:100%';
  frame.append(inner);reply.append(frame);await sleep(60);
  for(let i=0;i<3;i++){
   inner.dataset.visualizationThreadFrame='probe';
   await sleep(65);
   if(getComputedStyle(mini).visibility!=='hidden')throw Error('late visualization covered '+i);
   frame.dataset.visualizationFrameAnchor='probe';await sleep(60);
   if(getComputedStyle(mini).visibility!=='hidden')throw Error('nested visualization lost');
   frame.remove();await sleep(65);
   if(getComputedStyle(mini).visibility==='hidden')throw Error('removed visualization left pet hidden');
   delete inner.dataset.visualizationThreadFrame;delete frame.dataset.visualizationFrameAnchor;
   reply.append(frame);
  }
  frame.remove();await sleep(210);
  if(full)throw Error('full page scan for a visualization');
  delete document.querySelectorAll;Range.prototype.getClientRects=measure;
  inputBox.style.removeProperty('--draft-rev');bar.style.removeProperty('--offset');
  button.setAttribute('aria-label','stop');await sleep(55);
  if(!sunroom.state(false).busy)throw Error('deferred stop detection');
  button.disabled=true;await sleep(55);
  if(sunroom.state(false).busy)throw Error('deferred disabled stop');
  button.disabled=false;button.setAttribute('aria-label','发送');await sleep(55);
  const duplicate=inputBox.cloneNode(true);
  duplicate.style.display='none';inputBox.after(duplicate);await sleep(50);
  if(!sunroom.state(false).composerStyled)throw Error('hidden editor took ownership');
  duplicate.style.display='';await sleep(55);
  if(sunroom.state(false).composerStyled)throw Error('deferred ambiguous editor');
  duplicate.remove();await sleep(55);
 }
 let rev=2;
 for(const [mode,percent] of [['left',0],['center',50],['right',100],['manual',32]]){
  sunroom.fonts({miniDragonPosition:mode,miniDragonPercent:32},false,rev++,null);
  movePointer(boxRect.right);inputBox.dispatchEvent(new Event('input',{bubbles:true}));
  await step();checkPosition(start+travel*percent/100);
 }
 sunroom.fonts({miniDragonPosition:'follow'},false,rev++,null);
 movePointer(boxRect.left);await step();checkPosition(start);
 inputBox.blur();
 const footerFade=document.querySelector('#footer-fade'),footerFill=document.querySelector('#footer-fill');
 const footer=document.querySelector('.footer-A8ZvKV');
 if(getComputedStyle(footerFade).backgroundImage!=='none'||getComputedStyle(footerFill).backgroundColor!=='rgba(0, 0, 0, 0)')
  throw Error('native footer covers the theme');
 if(getComputedStyle(footer,'::before').backgroundImage!=='none'||getComputedStyle(footer,'::after').backgroundColor!=='rgba(0, 0, 0, 0)')
  throw Error('anchored composer footer covers the theme');
 if(getComputedStyle(document.querySelector('.thread-scroll-container')).maskImage==='none')throw Error('transcript top fade missing');
 if(getComputedStyle(footerFill.parentElement).backgroundImage==='none')throw Error('composer lost its own surface');
 // No input ownership during remount. Keep the visual surface and clear the
 // old counters even when a transient duplicate, disabled or inert input exists.
 {
  const checkPaint=()=>{
   if(getComputedStyle(composerBox).backgroundImage==='none'||getComputedStyle(footerFill).backgroundColor!=='rgba(0, 0, 0, 0)'||
      getComputedStyle(footer,'::before').backgroundImage!=='none')throw Error('native flash during submit');
   if(sunroom.state().editorReady||port.view().context||meter())throw Error('retained actions during submit');
  };
  if(getComputedStyle(composerBox).transitionProperty.includes('border-color'))throw Error('native border flashes on mount');
  const margin=getComputedStyle(composerBox).marginBlockEnd;
  inputBox.contentEditable='false';await sleep(50);checkPaint();
  // The same footer can remain read-only beyond both the swap paint
  // timeout and the unsupported-layout notice delay.
  await sleep(1900);checkPaint();
  if(document.querySelector('[data-sun-compat-notice]'))throw Error('compatibility notice during send');
  if(getComputedStyle(composerBox).marginBlockEnd!==margin)throw Error('composer jumped during send');
  inputBox.contentEditable='true';await sleep(55);
  if(!sunroom.state().editorReady)throw Error('editor not restored');
  composerBox.inert=true;await sleep(40);checkPaint();
  composerBox.inert=false;await sleep(50);
  const dual=inputBox.cloneNode(true);inputBox.after(dual);await sleep(45);checkPaint();
  dual.remove();await sleep(60);
  const temporary=document.createElement('div');
  temporary.dataset.composerSurfaceVariant='default';
  composerBox.replaceWith(temporary);
  if(getComputedStyle(temporary).backgroundImage==='none')throw Error('new native surface visible before animation frame');
  await sleep(650);
  if(getComputedStyle(temporary).backgroundImage==='none'||getComputedStyle(temporary).marginBlockEnd!==margin||
     sunroom.state().editorReady||port.view().context)throw Error('replacement flash');
  temporary.replaceWith(composerBox);await sleep(95);
  if(!sunroom.state().editorReady||!meter())throw Error('new composer did not resume');
 }
 // CSS-module footers may omit both utility classes on the outer wrapper.
 const footerClasses=footer.className;
 footer.className='footer-A8ZvKV';
 if(getComputedStyle(footer,'::before').backgroundImage!=='none'||getComputedStyle(footer,'::after').backgroundColor!=='rgba(0, 0, 0, 0)')
  throw Error('native footer band visible without utility classes');
 footer.className=footerClasses;
 // Match the real utility rail and request card without inspecting their labels.
 {
  const rect=composerBox.getBoundingClientRect();
  const strip=document.createElement('div'),card=document.createElement('div');
  const place=(el,top,height)=>{
   el.style.cssText='position:fixed;left:'+rect.left+'px;top:'+top+'px;width:'+rect.width+'px;height:'+height+'px;background:#f5f3ed';
  };
  strip.dataset.composerUtilityRail='';strip.dataset.composerRailPlacement='above';
  strip.innerHTML='<button>device</button>';
  card.dataset.composerRequestCard='';card.dataset.codexComposerRequestNavigation='true';
  card.innerHTML='<button role="radio" aria-checked="true">choice</button><textarea></textarea><button data-request-input-submit disabled>submit</button>';
  const checkTop=node=>{
   if(!mini.isConnected||Math.abs(mini.getBoundingClientRect().bottom-node.getBoundingClientRect().top)>1)
    throw Error('pet overlaps native controls '+node.tagName+' '+mini.getBoundingClientRect().bottom+' '+node.getBoundingClientRect().top);
  };
  place(strip,rect.top-38,45);
  strip.style.left=rect.left+16+'px';strip.style.width=rect.width-32+'px';
  composerBox.before(strip);await sleep(90);
  checkTop(strip);
  if(miniLeft()<strip.getBoundingClientRect().left)throw Error('pet overhangs narrow rail');
  if(getComputedStyle(strip).backgroundImage==='none')throw Error('unthemed utility rail');
  place(card,rect.top-118,72);strip.before(card);await sleep(90);
  checkTop(card);
  const light=getComputedStyle(card).backgroundImage;
  if(light==='none'||!sunroom.state().editorReady||!card.lastChild.disabled||
     getComputedStyle(card.firstChild).backgroundColor==='rgba(0, 0, 0, 0)')throw Error('question card state or background');
  document.documentElement.dataset.theme='dark';await sleep(75);
  if(getComputedStyle(card).backgroundImage===light||getComputedStyle(card).backgroundImage==='none')throw Error('dark question card');
  document.documentElement.removeAttribute('data-theme');
  place(card,24,rect.top-70);await sleep(80);
  if(mini.isConnected)throw Error('pet squeezed above tall card');
  card.remove();strip.dataset.composerRailPlacement='below';place(strip,rect.bottom+8,40);await sleep(95);
  if(!mini.isConnected||Math.abs(mini.getBoundingClientRect().bottom-rect.top-5)>1)throw Error('below rail moved pet');
  strip.remove();await sleep(45);
 }
 const probe=document.createElement('div');
 probe.style.cssText='position:absolute;top:0;left:0;width:260px';
 probe.innerHTML='<table><thead><tr><th>左</th><th>右</th></tr></thead><tbody><tr><td>一</td><td>二</td></tr></tbody></table>'+
  '<blockquote>quote</blockquote><div data-diff-view><table><tbody><tr><td>diff</td></tr></tbody></table></div>';
 reply.append(probe);
 const inset=(el,side='paddingInlineStart')=>parseFloat(getComputedStyle(el)[side]);
 for(const row of probe.firstElementChild.rows){
  if(inset(row.cells[0])<10||inset(row.cells[1],'paddingInlineEnd')<10)throw Error('flush table edge');
 }
 if(inset(probe.querySelector('[data-diff-view] td'))>=10)throw Error('diff table restyled');
 if(inset(reply.querySelector('pre'))<10||inset(probe.querySelector('blockquote'))<10)throw Error('flush Markdown block');
 probe.remove();
 // The native Plain text renderer can be a source div with no pre at all.
 {
  const native='background:linear-gradient(#edeae3,#edeae3) #f5f3ed';
  const article=document.createElement('div');
  article.style.cssText='position:absolute;top:0;width:260px';
  article.dataset.markdownTextStyle='assistant-message';
  article.innerHTML='<div data-markdown-copy="code-block"><pre class="CodeBlockPlaceholder-next" data-horizontal-scroll>stream</pre></div>'+
   '<div data-code-block data-markdown-copy="code-block" class="CodeSurface-next">'+
   '<div class="sticky StickyActionBar-next" style="position:sticky;top:0" contenteditable="false" data-markdown-copy="exclude">Plain text<button>copy</button></div>'+
   '<div data-code-block-source style="overflow-x:auto">R → C</div></div>'+
   '<code class="InlineCode-next">inline</code>'+
   '<button class="group/scroll-to-bottom"><span class="rounded-full bg-surface"><svg class="text-default"></svg></span></button>'+
   '<table data-d-sticky-header><thead><tr><th>heading</th></tr></thead></table>';
  reply.append(article);
  const [stream,block,inline,down,table]=article.children,[bar,source]=block.children;
  for(const el of [block,bar,inline,stream.firstChild])el.style.cssText+=';'+native;
  const bg=el=>getComputedStyle(el).backgroundColor,fill=el=>getComputedStyle(el).backgroundImage;
  const portal=document.createElement('div');
  portal.innerHTML='<div class="command-menu-dialog codex-dialog bg-transparent" role="dialog"><div data-cmdk-root></div></div>'+
   '<div data-radix-menu-content role="menu"></div><div role="tooltip"></div>';
  const [shell,menu,tip]=portal.children;
  document.body.append(portal);
  const original=fill(block);
  if(!original.includes('248, 250, 255')||fill(stream.firstChild)!==original||!fill(bar).includes('gradient')||
     bg(bar)!=='rgb(248, 250, 255)'||getComputedStyle(bar).position!=='sticky')throw Error('plain text card or toolbar');
  if(bg(inline)!=='rgb(241, 242, 250)'||fill(inline)!=='none'||bg(down.firstChild)!=='rgb(251, 250, 255)'||
     bg(table.querySelector('th'))!==bg(inline))throw Error('inline code, sticky header or scroll control');
  if(bg(menu)!=='rgb(251, 250, 255)'||bg(shell.firstChild)!==bg(menu)||bg(shell)!==bg(tip)||bg(tip)!=='rgba(0, 0, 0, 0)')
   throw Error('menu or transparent portal');
  source.innerHTML='<pre><code><span style="color:#cb3578">keyword</span></code></pre>';
  if(fill(source.firstChild)!=='none'||getComputedStyle(source.firstChild).boxShadow!=='none'||
     getComputedStyle(source.querySelector('span')).color!=='rgb(203, 53, 120)'||getComputedStyle(source).overflowX!=='auto')
   throw Error('double card, changed syntax token or scroll behavior');
  for(const attr of ['data-diff-view','data-terminal','data-code-block-preview','data-markdown-file-preview','data-mcp-app-scroll-host','data-sun-native-region']){
   const guard=document.createElement('div');guard.setAttribute(attr,'');
   guard.append(block.cloneNode(true));article.append(guard);
   if(!fill(guard.firstChild).includes('237, 234, 227'))throw Error('leaked code theme into '+attr);
   guard.remove();
  }
  // Expensive text blocks can be isolated without clipping overflowing
  // formulas, hiding syntax text or changing the scroller's dimensions.
  const long=document.createElement('div');
  long.className='markdown';
  long.innerHTML='<p><span class="katex" style="display:inline-block;width:700px">x + y</span></p>'+
   '<div data-code-block><pre data-code-block-source style="overflow:auto;width:200px"><code></code></pre></div>';
  article.append(long);
  const para=long.firstChild,pre=long.querySelector('pre'),code=pre.firstChild;
  code.textContent='format(42) '.repeat(50);
  if(getComputedStyle(para).isolation!=='isolate'||getComputedStyle(pre).isolation!=='isolate'||
     getComputedStyle(para).overflowX!=='visible'||para.scrollWidth<700||pre.scrollWidth<=pre.clientWidth)
   throw Error('math or code overflow');
  pre.scrollLeft=57;
  const selection=document.getSelection(),range=document.createRange();
  range.selectNodeContents(code);selection.removeAllRanges();selection.addRange(range);
  if(selection.toString()!==code.textContent||pre.scrollLeft!==57)throw Error('code selection or horizontal scroll');
  selection.removeAllRanges();long.remove();
  const math=document.createElement('div');math.dataset.mathDisplay='true';
  math.dataset.testMath='';
  math.innerHTML='<span class="katex-display" style="display:block;overflow:auto hidden;width:175px">'+
   '<span class="katex" style="display:block;height:42px;width:650px">x + y</span></span>';
  const formula=math.firstChild;
  article.append(math);
  const originalHeight=math.offsetHeight;
  await sleep(220);
  const fs=getComputedStyle(math);
  if(fs.contentVisibility!=='auto'||math.offsetHeight!==originalHeight||
     fs.containIntrinsicBlockSize!=='auto '+originalHeight+'px')throw Error('unmeasured display math');
  formula.scrollLeft=66;range.selectNodeContents(formula);selection.addRange(range);
  if(formula.scrollLeft!==66||selection.toString()!=='x + y')throw Error('math scroll or selection');
  selection.removeAllRanges();
  math.remove();await Promise.resolve();
  if(math.hasAttribute('data-sun-math-height'))throw Error('detached math still sized');
  math.dataset.codeBlockPreview='';article.append(math);await sleep(100);
  if(getComputedStyle(math).contentVisibility!=='visible')throw Error('math escaped into preview');
  math.remove();
  block.dataset.sourceVisible='false';source.hidden=true;
  if(!fill(block).includes('237, 234, 227'))throw Error('covered live preview');
  source.hidden=false;block.dataset.sourceVisible='true';
  document.documentElement.dataset.theme='dark';await sleep(85);
  if(!fill(block).includes('35, 41, 64')||bg(bar)!=='rgb(35, 41, 64)'||bg(menu)!=='rgb(44, 48, 71)'||
     bg(down.firstChild)!==bg(menu)||bg(inline)!=='rgb(39, 38, 59)')throw Error('dark code or portal palette');
  document.documentElement.removeAttribute('data-theme');await sleep(85);
  if(fill(block)!==original)throw Error('light code palette did not return');
  article.remove();portal.remove();
 }
 // Inline visualizations and embedded apps sample colors on a hidden body child
 // before rendering in another document. Never read a real guest to test this.
 const nativeColors=document.createElement('style');
 nativeColors.textContent=':root,body{--color-surface:#f5f3ed;--app-color-background-surface:#f5f3ed;'+
  '--color-surface-elevated-secondary:white;--color-text:#333;--color-codex-description:#999;'+
  '--color-border:#eee;--color-border-primary-outline:#ddd;--color-text-warning:#c50;--codex-theme-accent-text:#276}';
 document.head.append(nativeColors);
 function sampleColor(key,property='backgroundColor'){
  if(!getComputedStyle(document.documentElement).getPropertyValue(key).trim())throw Error('missing native '+key);
  const el=document.createElement('div');
  el.style.display='none';el.setAttribute('aria-hidden','true');document.body.append(el);
  el.style[property]='var('+key+')';
  const value=getComputedStyle(el)[property];el.remove();return value;
 }
 {
  const root=document.documentElement,plain=document.createElement('div');
  plain.style.backgroundColor='var(--color-surface)';document.body.append(plain);
  function palette(){
   return [sampleColor('--color-surface'),sampleColor('--app-color-background-surface','color'),
    sampleColor('--color-surface-elevated-secondary'),sampleColor('--color-text','color'),
    sampleColor('--color-codex-description','color'),sampleColor('--color-border','color'),
    sampleColor('--color-border-primary-outline','color')];
  }
  const light=palette();
  if(light[0]!=='rgb(247, 248, 255)'||light[1]!==light[0]||light[3]!=='rgb(39, 39, 64)'||
     light[6]==='rgb(221, 221, 221)')throw Error('unmatched light guest palette '+light);
  const rect=composerBox.getBoundingClientRect();
  const scroll=document.createElement('div');
  scroll.style.cssText='position:fixed;left:'+rect.left+'px;top:'+(rect.top-128)+'px;width:'+rect.width+'px;height:128px;overflow:auto';
  scroll.innerHTML='<div data-visualization-frame-anchor="sample"><div data-visualization-thread-frame="sample">'+
   '<div class="relative isolate" style="--visualize-paint-gutter:5px"><div role="group" data-visualization-loading style="height:128px;overflow:hidden">'+
   '<iframe style="width:100%;height:100%;border:0"></iframe></div><div data-visualization-content-bounds><button>Menu</button></div></div></div></div>'+
   '<div style="height:180px" data-code-block-preview><iframe style="background:var(--color-surface)"></iframe></div>';
  const group=scroll.querySelector('[role=group]'),guest=group.firstChild,unrelated=scroll.lastChild.firstChild;
  guest.srcdoc='<style>html{background:var(--background)}select{border:1px solid var(--input)}</style>'+
   '<select><option>All</option><option>Local</option></select><b style="color:#178052">42</b>';
  reply.append(scroll);await sleep(100);
  if(getComputedStyle(group).backgroundColor!==light[0]||!parseFloat(getComputedStyle(group).borderRadius))
   throw Error('visualization loading surface');
  group.removeAttribute('data-visualization-loading');
  const doc=guest.contentDocument,filter=doc.querySelector('select');
  function verifyGuest(colors){
   const surface=doc.documentElement;
   surface.style.setProperty('--background',colors[0]);surface.style.setProperty('--input',colors[6]);
   if(getComputedStyle(surface).backgroundColor!==colors[0]||getComputedStyle(filter).borderTopColor!==colors[6]||
      getComputedStyle(doc.querySelector('b')).color!=='rgb(23, 128, 82)')throw Error('guest form palette');
   if(getComputedStyle(group).backgroundColor!==colors[0]||group.offsetHeight!==128||getComputedStyle(group.parentNode).overflow!=='visible'||
      !parseFloat(getComputedStyle(group).borderRadius)||getComputedStyle(unrelated).borderRadius!=='0px'||
      getComputedStyle(plain).backgroundColor!=='rgb(245, 243, 237)'||sampleColor('--color-text-warning','color')!=='rgb(204, 85, 0)'||
      sampleColor('--codex-theme-accent-text','color')!=='rgb(34, 119, 102)')throw Error('visualization bounds or scope');
  }
  verifyGuest(light);
  let changed=false;
  filter.onchange=()=>{changed=true};
  filter.selectedIndex=1;filter.dispatchEvent(new Event('change'));
  if(!changed)throw Error('visualization filter event');
  if(getComputedStyle(mini).visibility!=='hidden')throw Error('pet covers an inline visualization');
  // The client samples synchronously, before the room refreshes its own dark marker.
  root.dataset.theme='dark';
  const dark=palette();await sleep(80);
  if(dark[0]!=='rgb(38, 43, 66)'||dark[1]!==dark[0]||dark.some((c,i)=>c===light[i]))throw Error('stale dark guest palette '+dark);
  verifyGuest(dark);
  root.dataset.theme='light';
  if(palette().join()!==light.join()||filter.selectedIndex!==1)throw Error('guest theme or selection reset');
  scroll.scrollTop=160;scroll.dispatchEvent(new Event('scroll'));await sleep(85);
  if(getComputedStyle(mini).visibility==='hidden')throw Error('pet hidden after card scrolled away');
  scroll.scrollTop=0;scroll.dispatchEvent(new Event('scroll'));await sleep(75);
  if(getComputedStyle(mini).visibility!=='hidden')throw Error('pet did not follow nested scroll');
  scroll.remove();plain.remove();nativeColors.remove();root.removeAttribute('data-theme');await sleep(80);
  if(getComputedStyle(mini).visibility==='hidden')throw Error('pet hidden after card unmount');
  // The non-retained renderer has no thread frame or anchor.
  const inline=group.parentElement;
  reply.append(inline);
  if(!parseFloat(getComputedStyle(group).borderRadius))throw Error('inline guest without thread anchor');
  const preview=document.createElement('div');
  preview.dataset.codeBlockPreview='';preview.append(inline);reply.append(preview);
  if(parseFloat(getComputedStyle(group).borderRadius))throw Error('code preview picked up visualization frame');
  preview.remove();
 }
 const quickSlot=document.querySelector('aside [data-sun-fonts]');
 const quickRect=quickSlot.shadowRoot.querySelector('#sun-quick').getBoundingClientRect(),slotRect=quickSlot.getBoundingClientRect();
 if(Math.min(quickRect.left-slotRect.left,slotRect.right-quickRect.right,slotRect.bottom-quickRect.bottom)<8)
  throw Error('sidebar button touches the window frame');
 // Replace one region at a time, as a new Codex build or page transition could.
 const sidebar=document.querySelector('aside.app-shell-left-panel');
 {
  const rows=document.createElement('div');
  rows.style.cssText='position:absolute;top:0;left:0;pointer-events:none';
  const plain='<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M4.8125 2.1375c0 0 1 1 2 2"/></svg>';
  rows.innerHTML='<div role="button" data-sidebar-project-mode="codex" aria-expanded="true">'+
   '<span data-sidebar-project-drop-zone="project-icon" style="display:none">'+plain+'</span>'+
   '<button data-avatar><svg role="img" style="color:red"><use/></svg></button></div>'+
   '<div role="button" data-sidebar-project-mode="chatgpt" aria-expanded="true">'+
   '<span data-sidebar-project-container-id="project:example"><span class="text-codex-icon">'+plain+'</span></span></div>';
  const [project,linked]=rows.children,slot=project.firstElementChild,wrapper=linked.querySelector('span.text-codex-icon');
  const kind=node=>node.querySelector('[data-sun-icon]')?.dataset.sunIcon;
  sidebar.append(rows);await sleep(35);
  slot.style.display='';
  if(kind(slot)!=='folder-open'||kind(linked)!=='folder-open'||kind(project.lastElementChild))
   throw Error('default folder missed or project status replaced');
  project.setAttribute('aria-expanded','false');wrapper.style.color='red';await sleep(35);
  if(kind(slot)!=='folder'||kind(linked))throw Error('folder collapse or custom color');
  slot.dataset.projectIconCustom='';wrapper.style.color='';wrapper.querySelector('path').setAttribute('d','M0 0h12v12Z');await sleep(35);
  if(kind(slot)||kind(linked))throw Error('custom project symbol replaced');
  delete slot.dataset.projectIconCustom;slot.dataset.sidebarProjectKind='remote';await sleep(35);
  if(kind(slot))throw Error('remote project marker replaced');
  rows.remove();
 }
 sidebar.firstElementChild.dataset.sidebarDestination='settings';
 const notice=()=>document.querySelector('[data-sun-compat-notice]');
 const confirmRegion=async(which)=>{
  result.textContent='testing '+which;
  await sleep(2600);
  const title={composer:english?'composer':'输入框',sidebar:english?'sidebar':'侧栏',both:english?'composer and sidebar':'输入框和侧栏'}[which];
  if(!notice()?.textContent.includes(title))throw Error('missing compatibility notice for '+which);
  if(!document.querySelector('main[data-sun-room] [data-sun-decor]'))throw Error('wallpaper lost during fallback');
 };
 composerBox.removeAttribute('data-composer-surface-variant');
 await confirmRegion('composer');
 if(sunroom.state().composerStyled||sunroom.state().editorReady||document.querySelector('[data-sun-mini-girl]')||meter()||
    getComputedStyle(footerFill).backgroundColor!=='rgb(255, 255, 255)'||getComputedStyle(sidebar).backgroundImage==='none')
  throw Error('composer fallback crossed region boundary');
 reopen();
 if(panel.querySelector('#compat-status').hidden||notice())throw Error('compatibility status in settings');
 panel.querySelector('#cancel').click();
 sidebar.classList.remove('app-shell-left-panel');
 await confirmRegion('both');
 if(getComputedStyle(sidebar).backgroundImage!=='none'||sidebar.hasAttribute('data-sun-sidebar'))throw Error('sidebar kept theme');
 composerBox.dataset.composerSurfaceVariant='default';
 await confirmRegion('sidebar');
 if(!sunroom.state().composerStyled||!document.querySelector('[data-sun-mini-girl]')||meter())throw Error('composer failed to recover independently');
 sidebar.classList.add('app-shell-left-panel');await sleep(800);
 if(notice()||!sidebar.hasAttribute('data-sun-sidebar')||!meter())throw Error('sidebar did not recover');
 const duplicate=inputBox.cloneNode(false);
 inputBox.after(duplicate);await sleep(100);
 if(sunroom.state().composerStyled)throw Error('ambiguous editors styled');
 duplicate.remove();await sleep(900);
 if(notice()||!sunroom.state().editorReady)throw Error('transient layout change did not recover quietly');
 // Plain hiding and actual navigation must still retire inactive controls.
 for(const [name,value] of [['aria-hidden','true'],['inert',''],['hidden',''],['data-app-shell-active-page','false']]){
  shell.setAttribute(name,value);await sleep(35);
  if(sunroom.state().active||meter()||document.querySelector('[data-sun-decor]'))throw Error('inactive page styled '+name);
  shell.removeAttribute(name);
  document.dispatchEvent(new Event('visibilitychange'));await sleep(35);
  if(!sunroom.state().editorReady)throw Error('page recovery '+name);
 }
 sidebar.hidden=true;await sleep(2600);
 if(notice()||!port.view().visible)throw Error('collapsed sidebar interfered with active chat');
 sidebar.hidden=false;await sleep(800);
 // Reconciliation must work without faking visibility or window resize events.
 sunroom.fonts({miniDragonPosition:'left'},false,rev++,null);
 pane.style.width='400px';await sleep(180);
 if(Math.abs(miniLeft()-composerBox.getBoundingClientRect().left-3)>1)throw Error('stale pet after column resize');
 pane.style.removeProperty('width');
 sunroom.fonts({miniDragonPosition:'follow'},false,rev++,null);
 await sleep(180);
 pane.style.display='none';await sleep(180);
 if(sunroom.state().active||document.querySelector('[data-sun-mini-girl]'))throw Error('hidden pane still active');
 pane.style.removeProperty('display');await sleep(180);
 if(!sunroom.state().editorReady||!mini.isConnected)throw Error('style-only pane restore');
 sidebar.querySelector('[data-sun-fonts]').remove();await sleep(180);
 if(!sidebar.querySelector('[data-sun-fonts]'))throw Error('removed settings entry did not recover');
 const appearanceEntry=document.createElement('div');
 appearanceEntry.id='appearance-theme';appearanceEntry.textContent='Theme';pane.append(appearanceEntry);
 await sleep(180);
 if(sunroom.state().settingsSlot!=='appearance')throw Error('appearance entry not detected');
 const high=document.createElement('div'),hiddenSlot=document.createElement('div');
 high.dataset.settingsSearchEntry='appearance-mode';high.textContent='Mode';
 hiddenSlot.id='appearance-code-font';hiddenSlot.textContent='Code';hiddenSlot.hidden=true;
 pane.append(hiddenSlot,high);await sleep(180);
 if(!high.nextElementSibling?.hasAttribute('data-sun-fonts'))throw Error('appearance priority or visibility');
 high.remove();hiddenSlot.remove();appearanceEntry.remove();await sleep(180);
 if(!sidebar.querySelector('[data-sun-fonts]'))throw Error('appearance entry not released');
 const qsa=document.querySelectorAll;
 let scans=0;
 document.querySelectorAll=function(sel){
  if(sel==='[data-app-shell-active-page=true]')scans++;
  return qsa.call(this,sel);
 };
 const stream=document.createElement('span');reply.append(stream);await Promise.resolve();
 port.view();await Promise.resolve();
 scans=0;
 for(let i=0;i<8;i++)port.view();
 if(scans)throw Error('stable window polled the entire transcript');
 for(let i=0;i<100;i++){stream.textContent=String(i);await Promise.resolve()}
 if(scans!==0)throw Error('text-only updates rescanned all pages '+scans);
 for(let i=0;i<12;i++){
  stream.innerHTML='<div class="katex"><span aria-hidden="true">x</span></div><pre><code><span>abc</span></code></pre>'+
   '<figure><picture><img alt="" width="32" height="18"></picture><svg role="img"><rect width="8" height="8"></rect></svg></figure>';
  stream.querySelector('img').setAttribute('aria-hidden',String(i%2===0));
  await Promise.resolve();
 }
 const bar=stream.querySelector('rect');
 for(let i=0;i<120;i++){bar.style.opacity=String((i%5)/5);bar.classList.toggle('active')}
 await sleep(100);
 if(scans!==0)throw Error('rendered content rescanned all pages '+scans);
 // A nested ownership change still has to invalidate the current meter immediately.
 const conflict=document.createElement('div');
 conflict.innerHTML='<div data-response-update-thread="c" data-response-update-host="local" data-response-update-turn="c1">other</div>';
 stream.append(conflict);await Promise.resolve();
 if(!scans||meter())throw Error('missed nested thread conflict');
 conflict.remove();await Promise.resolve();
 if(!meter())throw Error('missed thread recovery');
 // Synchronous reads before the mutation callback must see the new turn.
 stream.append(conflict);
 if(port.view().context||meter())throw Error('same-task conflict used old candidates');
 conflict.remove();
 if(!port.view().context||!meter())throw Error('same-task recovery');
 document.querySelectorAll=qsa;stream.remove();
 // A tight, non-scrolling navigation footer must not lose its native action.
 const prevStyle=sidebar.style.cssText;
 const lead=document.createElement('div');
 lead.setAttribute('data-composer-leading-controls','');lead.style.cssText='width:80px;height:32px';
 composerBox.append(lead);
 const nav=document.createElement('div'),fixed=document.createElement('div'),sky=document.createElement('button');
 nav.setAttribute('data-sidebar-navigation-root','');
 nav.style.cssText='height:248px;display:flex;flex-direction:column;overflow:hidden;width:190px';
 fixed.style.cssText='flex:1 1 auto;min-height:172px';
 const bottom=document.createElement('div');
 bottom.style.cssText='overflow:hidden;min-height:0;flex:0 1 56px';
 sky.textContent='Skydive';sky.setAttribute('aria-label','Skydive');sky.style.cssText='display:block;height:44px';
 bottom.append(sky);nav.append(fixed,bottom);sidebar.prepend(nav);
 await sleep(800);
 const checkNative=()=>sky.getBoundingClientRect().bottom<=bottom.getBoundingClientRect().bottom+.5;
 if(!checkNative())throw Error('native Skydive button clipped by settings row');
 if(!lead.querySelector('[data-sun-fonts]'))throw Error('no compact entry for tight native navigation');
 await sleep(720);
 if(!checkNative()||!lead.querySelector('[data-sun-fonts]'))throw Error('unstable compact placement');
 nav.style.height='370px';await sleep(720);
 if(!checkNative()||!nav.querySelector('[data-sun-fonts]'))throw Error('roomy sidebar did not recover');
 nav.style.height='248px';lead.remove();await sleep(720);
 if(!checkNative()||nav.querySelector('[data-sun-fonts]'))throw Error('blocked native action without compact entry');
 nav.remove();sidebar.style.cssText=prevStyle;await sleep(720);
 if(!sidebar.querySelector('[data-sun-fonts]'))throw Error('settings did not return to sidebar');
 // Compact windows use a separate, opaque aside. The hover preview is
 // portaled under body, not a child of the selected navigation item.
 {
  const fly=document.createElement('aside'),pop=document.createElement('div');
  fly.dataset.appShellFloatingLeftPanel='';
  fly.className='fixed rounded-lg bg-surface';
  fly.style.cssText='position:fixed;inset:32px auto 0 0;width:260px;background-color:#f5f3ed';
  fly.innerHTML='<div id="app-shell-sidebar"><div data-sidebar-navigation-root style="height:450px">'+
   '<button data-sidebar-destination="chat" aria-current="page">chat</button></div></div>';
  pop.innerHTML='<div class="Popover-new text-sm break-words whitespace-normal text-default" aria-label="preview">'+
   '<div role="presentation"><div class="flex flex-col gap-2 text-start" id="test-hover">'+
   '<div class="w-75 max-w-full"><div class="w-full text-xs font-normal text-secondary">folder</div></div>'+
   '</div></div></div><div class="Tooltip-new" data-interactive="true"></div>'+
   '<div class="Popover-new" aria-label="unrelated"><div role="presentation">unrelated</div></div>';
  const [preview,tooltip,other]=pop.children;
  tooltip.innerHTML=preview.innerHTML;
  tooltip.querySelector('[id]').removeAttribute('id');
  for(const item of pop.children)item.style.backgroundColor='#f5f3ed';
  sidebar.hidden=true;document.body.append(fly,pop);
  const paint=el=>getComputedStyle(el).backgroundImage+'/'+getComputedStyle(el).backgroundColor;
  const original=paint(other);
  const root=fly.querySelector('[data-sidebar-navigation-root]');
  root.style.setProperty('background','transparent','important');
  let light;
  for(const scheme of ['light','dark']){
   document.documentElement.dataset.theme=scheme;await sleep(80);
   const surfaces=[fly,preview,tooltip].map(paint);
   if(surfaces.some(x=>x===original)||paint(other)!==original)throw Error('native floating shell or hover palette '+scheme+' '+surfaces);
   if(getComputedStyle(root).backgroundImage!=='none')throw Error('floating panel painted twice');
   if(light&&surfaces.some((x,i)=>x===light[i]))throw Error('floating theme did not change with mode');
   light=surfaces;
   if(!meter()||!sunroom.state().composerStyled||!fly.querySelector('[data-sun-fonts]'))throw Error('floating sidebar broke chat controls');
  }
  fly.remove();pop.remove();sidebar.hidden=false;
  document.documentElement.removeAttribute('data-theme');await sleep(90);
 }
 const frame=document.createElement('div');
 frame.dataset.appShellFrame='';
 frame.dataset.appShellApplicationMenuBar='true';
 frame.style.cssText='position:fixed;inset:36px 0 0';
 frame.innerHTML='<nav data-app-navigation-rail style="position:absolute;inset:8px auto 0 0;width:60px"></nav><div data-app-shell-workspace style="position:absolute;inset:0 0 0 60px"><div data-app-shell-surface-backing style="position:absolute;inset:0;background:#fff"></div></div>';
 const rail=frame.firstElementChild,workspace=frame.lastElementChild,backing=workspace.firstElementChild;
 const chat=document.querySelector('main');
 chat.style.cssText='position:absolute;inset:8px 0 0;width:auto;height:auto';
 const toolbar=document.createElement('header');
 toolbar.dataset.appShellMainTitlebar='';
 toolbar.style.cssText='position:absolute;inset:0 0 auto;height:40px';
 workspace.append(chat,toolbar);document.body.append(frame);
 document.dispatchEvent(new Event('visibilitychange'));
 const stage=backing.querySelector('[data-sun-decor]');
 const feather=getComputedStyle(stage,'::after');
 if(!feather.backgroundImage.includes('linear-gradient')||feather.pointerEvents!=='none')throw Error('wallpaper edge fade missing');
 if(getComputedStyle(workspace).backgroundColor==='rgba(0, 0, 0, 0)')throw Error('unpainted workspace corners');
 if(!stage||stage.getBoundingClientRect().top!==rail.getBoundingClientRect().top)throw Error('workspace top misaligned with rail');
 if(getComputedStyle(backing).backgroundColor!=='rgba(0, 0, 0, 0)'||getComputedStyle(backing,'::after').boxShadow!=='none')
  throw Error('workspace border or exposed backing');
 // A divider can expose the backing on either side of a rounded chat.
 // Compare the real computed paint rather than just the canvas dimensions.
 if(getComputedStyle(chat).position!=='absolute'||chat.hasAttribute('data-sun-pos'))
  throw Error('stale theme position shadows absolute chat');
 const initial=chat.style.cssText;
 workspace.style.backgroundColor='black';
 for(const scheme of ['light','dark']){
  document.documentElement.dataset.theme=scheme;
  for(const left of [13.5,115.75,0]){
   chat.style.left=left+'px';chat.style.right=left?'9.5px':'0';chat.style.bottom=left?'4px':'0';
   document.dispatchEvent(new Event('visibilitychange'));
   const pane=chat.getBoundingClientRect(),bg=stage.getBoundingClientRect();
   if(Math.abs(pane.left-bg.left)>1||Math.abs(pane.right-bg.right)>1||Math.abs(pane.bottom-bg.bottom)>1)
    throw Error('wallpaper detached during divider drag');
   const paint=getComputedStyle(backing);
   if(paint.backgroundImage==='none'&&paint.backgroundColor==='rgba(0, 0, 0, 0)')
    throw Error('exposed black gutter after dragging');
   if(paint.backgroundImage!==getComputedStyle(stage).backgroundImage)throw Error('mismatched gutter color');
  }
 }
 chat.style.cssText=initial;workspace.style.removeProperty('background-color');
 document.documentElement.removeAttribute('data-theme');document.dispatchEvent(new Event('visibilitychange'));
 const settings=document.createElement('div');
 settings.dataset.settingsPanel='';
 settings.style.cssText=chat.style.cssText+';background:white';
 settings.innerHTML='<div class="sticky bg-surface after:from-surface"><div role="group"><button aria-pressed="true">概览</button><button aria-pressed="false">分析</button></div></div><div class="rounded-2xl ring-border-subtle" style="background-color:var(--color-background-panel,white)"><progress value="79" max="100"></progress></div>';
 chat.replaceWith(settings);
 document.dispatchEvent(new Event('visibilitychange'));
 if(!stage.hasAttribute('data-sun-page-decor')||!settings.hasAttribute('data-sun-room')||sunroom.state().editorReady)
  throw Error('shell theme unavailable outside chat');
 const tabs=settings.firstElementChild,card=settings.lastElementChild,progress=card.firstElementChild;
 // Settings swaps the normal thread list for a different navigation tree.
 const settingsFly=document.createElement('aside');
 settingsFly.dataset.appShellFloatingLeftPanel='';
 settingsFly.className='fixed rounded-lg bg-surface';
 settingsFly.style.cssText='position:fixed;inset:32px auto 0 0;width:260px;background-color:#f5f3ed';
 settingsFly.innerHTML='<div id="app-shell-sidebar"><nav class="sidebar-navigation"><div>'+
  '<div data-sidebar-header-search><div class="rounded-full"><input type="search" id="settings-search"></div></div>'+
  '<div data-settings-nav-scroll-container><button data-list-navigation-item="true" aria-current="page">usage</button>'+
  '<button data-list-navigation-item="true">account</button></div></div></nav></div>';
 frame.append(settingsFly);
 const activeSettings=settingsFly.querySelector('[aria-current=page]');
 const settingsPaint=()=>[settingsFly,activeSettings].map(el=>getComputedStyle(el).backgroundImage);
 const lightSettings=settingsPaint();
 const searchBox=settingsFly.querySelector('#settings-search');
 const searchTint=()=>getComputedStyle(searchBox.parentElement).backgroundColor;
 const lightSearch=searchTint();
 if(lightSearch==='rgba(0, 0, 0, 0)')throw Error('missing settings search background');
 if(lightSettings.includes('none')||getComputedStyle(activeSettings.nextSibling).backgroundImage!=='none')
  throw Error('floating settings selection');
 const lightCard=getComputedStyle(card).backgroundColor;
 if(lightCard==='rgb(255, 255, 255)'||getComputedStyle(tabs).backgroundColor!==lightCard||
    getComputedStyle(tabs,'::after').backgroundImage!=='none'||progress.value!==79)
  throw Error('usage surfaces did not adopt the light palette');
 document.documentElement.setAttribute('data-theme','dark');
 document.dispatchEvent(new Event('visibilitychange'));
 if(getComputedStyle(card).backgroundColor===lightCard||!tabs.querySelector('button[aria-pressed=true]'))
  throw Error('usage surfaces did not adopt the dark palette');
 if(lightSearch===searchTint()||settingsPaint().some((paint,i)=>paint===lightSettings[i]))throw Error('dark settings navigation');
 settingsFly.remove();
 function checkSharedBackground(host){
  const surface=getComputedStyle(host);
  if(surface.backgroundImage!=='none'||surface.backgroundColor!=='rgba(0, 0, 0, 0)'||
     getComputedStyle(stage).backgroundImage==='none')throw Error('shared wallpaper hidden behind '+host.tagName);
 }
 checkSharedBackground(settings);
 if(!getComputedStyle(toolbar).backgroundImage.includes('linear-gradient'))throw Error('dark toolbar mist missing');
 const listing=document.createElement('main');
 listing.style.cssText=chat.style.cssText;
 listing.innerHTML='<div class="bg-surface overflow-y-auto" style="width:58%;height:100%;background:white"><article data-plugin-impression-id="sample" class="bg-surface" style="width:100%;height:100%;background:white">Plugin</article></div>';
 settings.replaceWith(listing);document.dispatchEvent(new Event('visibilitychange'));
 const column=listing.firstChild;
 checkSharedBackground(column);
 if(getComputedStyle(column.firstChild).backgroundColor!=='rgb(255, 255, 255)')throw Error('plugin card erased');
 listing.innerHTML='<div class="messaging-root messaging-embedded" style="height:100%;background:white"><div class="thread-pane" style="height:100%;background:white"><div class="composer-disclaimer" style="background:white">Dot</div><div data-composer-surface-variant style="background:white"><textarea></textarea></div><div role="dialog"><div class="thread-pane" style="background:white"></div></div></div></div>';
 document.dispatchEvent(new Event('visibilitychange'));
 const dot=listing.firstChild,dotPane=dot.firstChild;
 for(const node of [dot,dotPane,dotPane.firstChild])checkSharedBackground(node);
 if(sunroom.state().editorReady||port.view().chat||dot.querySelector('[data-sun-composer]')||
    dot.querySelector('[role=dialog] [data-sun-clear]'))throw Error('Dot gained project controls or lost a dialog');
 listing.replaceWith(chat);
 document.dispatchEvent(new Event('visibilitychange'));
 if(stage.hasAttribute('data-sun-page-decor')||!sunroom.state().editorReady)throw Error('chat theme did not resume');
 checkSharedBackground(chat);
 // The current shell paints its header fade in a sibling of the chat content.
 const shellFade=document.createElement('div'),otherPane=document.createElement('section');
 shellFade.setAttribute('aria-hidden','true');shellFade.dataset.appShellFade='';
 shellFade.style.backgroundImage='linear-gradient(to bottom, #171717, transparent)';
 const otherFade=shellFade.cloneNode();otherPane.append(otherFade);workspace.append(otherPane);
 chat.before(shellFade);
 if(getComputedStyle(shellFade).backgroundImage!=='none'||getComputedStyle(otherFade).backgroundImage==='none')
  throw Error('shell title fade not scoped to themed chat');
 const innerFade=shellFade.cloneNode();chat.insertBefore(innerFade,chat.querySelector('.thread-scroll-container'));
 if(getComputedStyle(innerFade).backgroundImage!=='none')throw Error('nested title fade covers chat');
 const draft=chat.querySelector('[contenteditable]'),composer=draft.closest('[data-sun-composer]');
 const idleShadow=getComputedStyle(composer).boxShadow;
 draft.focus();
 if(getComputedStyle(composer).boxShadow===idleShadow||getComputedStyle(composer).backgroundImage==='none')
  throw Error('dark composer surface or focus ring missing');
 if(getComputedStyle(footer,'::before').backgroundImage!=='none'||getComputedStyle(footer,'::after').backgroundColor!=='rgba(0, 0, 0, 0)')
  throw Error('dark footer covers shared wallpaper');
 document.documentElement.removeAttribute('data-theme');
 document.dispatchEvent(new Event('visibilitychange'));
 checkSharedBackground(chat);
 if(getComputedStyle(toolbar).backgroundImage!=='none')throw Error('dark mist leaked into light toolbar');
 // The new-chat scroller lives below the titlebar inside a split main surface.
 const mainSurface=document.createElement('main'),split=document.createElement('div');
 mainSurface.dataset.appShellMainSurface='default';
 mainSurface.style.cssText='position:absolute;inset:8px 0 0;width:auto;height:auto;isolation:isolate';
 split.dataset.appShellWorkspaceLayout='split';split.style.cssText='position:absolute;inset:46px 180px 0 0';
 chat.replaceWith(mainSurface);mainSurface.append(split);split.append(chat);
 chat.classList.add('[container-name:home-main-content]');chat.style.inset='0';
 for(const theme of ['dark','light']){
  document.documentElement.setAttribute('data-theme',theme);
  document.dispatchEvent(new Event('visibilitychange'));
  const canvas=stage.getBoundingClientRect(),pane=chat.getBoundingClientRect();
  if(stage.parentElement!==mainSurface||Math.abs(canvas.top-mainSurface.getBoundingClientRect().top)>1||
     Math.abs(canvas.right-pane.right)>1||pane.top-canvas.top<45)throw Error('new-chat header or split bounds');
  checkSharedBackground(chat);
 }
 // Simulate dragging the sidebar without resizing the desktop window.
 split.style.left='58%';
 document.dispatchEvent(new Event('visibilitychange'));
 const narrow=stage.getBoundingClientRect(),artwork=stage.querySelector('[data-sun-scenery]').getBoundingClientRect();
 if(narrow.width>420||artwork.bottom<narrow.bottom-.5||artwork.top>narrow.top+.5||
    Math.abs(narrow.left-chat.getBoundingClientRect().left)>1||
    Math.abs(artwork.width/artwork.height-1122/1402)>.001)throw Error('narrow home crop');
 split.style.left='0';
 // An ordinary split chat still owns its own background.
 chat.classList.remove('[container-name:home-main-content]');
 document.dispatchEvent(new Event('visibilitychange'));
 if(stage.parentElement!==chat||chat.hasAttribute('data-sun-wallpaper-path'))throw Error('split wallpaper leaked');
 sessionStorage.clear();sunroom.stop();
 await Promise.resolve();
 if(sheets.some(el=>el.isConnected))throw Error('styles reappeared after stop');
 document.head.append(nativeColors);
 if(sampleColor('--color-surface')!=='rgb(245, 243, 237)')throw Error('guest palette survived stop');
 nativeColors.remove();
 if(getComputedStyle(backing).backgroundColor!=='rgb(255, 255, 255)'||getComputedStyle(backing).backgroundImage!=='none')
  throw Error('native backing was not restored');
 if(getComputedStyle(shellFade).backgroundImage==='none'||getComputedStyle(innerFade).backgroundImage==='none')
  throw Error('native title fade was not restored');
 if(document.querySelector('[data-sun-decor],[data-sun-active],[data-sun-mini-girl],[data-sun-context],[data-sun-context-tip]'))throw Error('theme residue');
 if(getComputedStyle(footerFade).backgroundImage==='none'||getComputedStyle(footerFill).backgroundColor!=='rgb(255, 255, 255)')
  throw Error('native footer was not restored');
 if(getComputedStyle(footer,'::before').backgroundImage==='none'||getComputedStyle(footer,'::after').backgroundColor!=='rgb(255, 255, 255)')
  throw Error('anchored footer was not restored');
 if(document.querySelector('button[aria-label="发送"]').textContent!=='')throw Error('native control changed');
 result.textContent='passed';
})().catch(e=>{document.querySelector('#result').textContent=e.message});</script>'''
    page.write_text(fixture.replace('PAYLOAD',engine.payload(sample=True,private_output=True)), 'utf8')
    if not edge:
        print('PASS source, artwork handling and payload. Renderer skipped without --edge.')
        return
    for locale in ('en', 'zh', 'en-reduced', 'desktop', 'motion'):
        if locale=='motion':
            page.write_text(fixture.replace('PAYLOAD',animated), 'utf8')
        if locale=='desktop':
            page.write_text(fixture.replace('PAYLOAD',engine.payload(private_output=True)), 'utf8')
        output = subprocess.run([str(edge), '--headless=new', '--disable-gpu', '--no-first-run',
                                 *(['--force-prefers-reduced-motion'] if locale.endswith('reduced') else []),
                                 '--disable-background-networking', '--proxy-server=http://127.0.0.1:1',
                                 '--user-data-dir='+str(root/'edge'), '--timeout=48000', '--virtual-time-budget=45000',
                                 '--window-size=1270,820', '--dump-dom', page.as_uri()+'#'+locale], capture_output=True, timeout=55)
        if output.returncode != 0 or b'<output id="result">passed</output>' not in output.stdout:
            import re
            match = re.search(rb'<output id="result">([^<]{0,180})', output.stdout)
            raise RuntimeError(f'Isolated {locale} renderer failed: {output.returncode}, {match.group(1) if match else None}')
    print('PASS isolated Edge: idle and busy paint budgets, repeated edits and control remounts, incremental visualization tracking, retained cloud scrolling, activity resume, desktop recovery, streaming SVG/image updates, visualization and embed palettes, pet clearance, floating sidebars and hover previews, code surfaces, menu and settings palettes, stylesheet recovery, send transitions, rail and question clearance, project glyphs, meter fonts, desktop relay toggles, bilingual settings, context fields, Work whispers and vetoes, Dot, plugin cards, narrow home, resize gutters, Skydive footer clearance, five preview actions, reduced motion, menu and preview overlays, scoped native fallbacks and recovery.')


def main(edge):
    with tempfile.TemporaryDirectory(prefix='sunroom-offline-', ignore_cleanup_errors=True) as tmp:
        path = Path(tmp).resolve() / '全新环境 有空格'
        path.mkdir()
        manifest = json.loads((SOURCE / 'runtime.json').read_bytes())
        for name in manifest['files']:
            shutil.copyfile(SOURCE / name, path / name)
            if name.endswith('.py'):
                compile((path/name).read_text('utf-8-sig'), name, 'exec')
        rendering(path, edge)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--edge', type=Path)
    main(p.parse_args().edge)
