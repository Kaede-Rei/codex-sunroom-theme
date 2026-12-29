(function createContextMeter(onPlacement){
 'use strict';
 const slot=document.createElement('div'),chip=document.createElement('span'),tip=document.createElement('div');
 slot.dataset.sunContext='';
 chip.tabIndex=0;chip.setAttribute('role','img');slot.append(chip);
 tip.dataset.sunContextTip='';tip.setAttribute('role','tooltip');
 const groups={};
 for(const key of ['input','output','cache','rate','window','left']){
  const group=document.createElement('span'),label=document.createElement('span'),count=document.createElement('b');
  group.dataset.stat=key;group.append(label,count);chip.append(group);
  groups[key]={group,label,count};
 }
 const ring=document.createElement('i');
 ring.setAttribute('aria-hidden','true');groups.window.group.prepend(ring);
 const number=new Intl.NumberFormat('en-US');
 function short(n){
  if(n==null)return '—';
  for(const [scale,unit] of [[1e9,'B'],[1e6,'M'],[1e3,'k']]){
   if(n>=scale)return +(n/scale).toFixed(n>=scale*100?0:2)+unit;
  }
  return String(n);
 }
 let fields=[],mode='off',language='',box=null,editor=null,epoch=null,value,frame=0;
 const t=(zh,en)=>language==='en'?en:zh;
 function hide(){tip.remove()}
 function show(){
  if(!chip.isConnected)return;
  if(!tip.isConnected)document.body.append(tip);
  const r=chip.getBoundingClientRect(),w=tip.offsetWidth,h=tip.offsetHeight;
  const x=Math.max(6,Math.min(innerWidth-w-6,r.left+(r.width-w)/2));
  const above=r.top-h-7;
  tip.style.left=Math.round(x)+'px';
  tip.style.top=Math.round(above>=4?above:Math.min(innerHeight-h-4,r.bottom+6))+'px';
 }
 chip.onmouseenter=chip.onfocus=show;
 chip.onmouseleave=()=>{if(!chip.matches(':focus'))hide()};
 chip.onblur=hide;
 chip.onkeydown=e=>{if(e.key==='Escape'){hide();e.stopPropagation()}};
 function put(key,name,text){
  const {group,label,count}=groups[key];
  group.hidden=text===null;
  label.textContent=name;count.textContent=text??'';
 }
 function render(){
  const [used,total,input,output,cached,rate]=Array.isArray(value)?value:[null,null];
  const stats=Array.isArray(value)&&value.length===6;
  const ratio=total?used/total*100:0;
  const title=t('上下文窗口','Context window');
  const details=[];
  const hits=input>0&&cached!=null?+(100*cached/input).toFixed(1)+'%':'—';
  const speed=rate!=null?'≈'+rate+' t/s':'—';
  const windowOn=fields.includes('window');
  const metric=(key,name,text)=>put(key,name,stats&&fields.includes(key)?text:null);
  metric('input',t('输入','In'),short(input));
  metric('output',t('输出','Out'),short(output));
  metric('cache',t('缓存命中','Cache'),hits);
  metric('rate',t('速率','Rate'),speed);
  slot.toggleAttribute('data-near-limit',windowOn&&ratio>=90);
  slot.toggleAttribute('data-unmeasured',!total);
  slot.toggleAttribute('data-stats',stats);
  slot.toggleAttribute('data-detailed',mode==='detailed');
  ring.hidden=!windowOn;
  ring.style.setProperty('--sun-used',windowOn?ratio+'%':'0%');
  let status;
  if(!windowOn&&Array.isArray(value)){
   status=stats?null:t('暂无统计','No totals');
   if(status)details.push(status);
  }else if(total){
   const pct=Math.round(ratio)+'%';
   status=pct;
   details.push(title+' · '+pct,t('已用 ','Used ')+number.format(used)+' / '+number.format(total)+' tokens',
    t('剩余 ','Remaining ')+number.format(total-used)+' tokens');
  }else if(used!==null){
   status=t('上限未知','Limit unknown');
   details.push(title,t('最近记录 ','Last count ')+number.format(used),t('Codex 未提供窗口上限','No window limit reported'));
  }else if(value==='unavailable'){
   status=t('暂无记录','No data');
   details.push(title,t('暂时读不到本地记录，稍后自动重试','Local data unavailable. Will retry automatically.'));
  }else{
   status=t('待更新','Pending');
   details.push(title,t('正在等待 Codex 报告本轮用量','Waiting for Codex to report usage.'));
  }
  put('window',windowOn?t('上下文','Context'):'',status);
  put('left','',windowOn&&total&&mode==='detailed'?t('剩余 '+short(total-used),short(total-used)+' left'):null);
  if(stats&&fields.some(k=>k!=='window')){
   const amount=n=>n==null?'—':number.format(n);
   const totals=[];
   if(fields.includes('input'))totals.push(t('输入 ','Input ')+amount(input));
   if(fields.includes('output'))totals.push(t('输出 ','Output ')+amount(output));
   if(totals.length||fields.includes('cache'))details.push(t('本会话累计','Thread totals'));
   if(totals.length)details.push(totals.join('  ·  '));
   if(fields.includes('cache'))details.push(t('缓存读取 ','Cached input ')+amount(cached)+'  ·  '+hits);
   if(fields.includes('rate'))details.push(t('区间平均输出 ','Interval output ')+speed,
    t('按两次用量记录的时间差估算，含工具等待','Estimate between usage reports, including tool waits.'));
  }
  chip.setAttribute('aria-label',details.join(', '));tip.textContent=details.join('\n');
  queue();
  if(tip.isConnected)show();
 }
 // The pill has its own row below the native editor. Hide lower-priority
 // details before they can displace the attachment or send controls.
 function layout(){
  frame=0;
  if(!box?.isConnected||!editor?.isConnected||!slot.isConnected)return;
  const available=slot.clientWidth-2;
  // Reconsider collapsed fields on each resize, independent of user choices.
  slot.removeAttribute('data-short');
  let visible=0;
  for(const {group,count} of Object.values(groups)){
   group.hidden=!count.textContent;
   if(!group.hidden)visible++;
  }
  for(const key of ['left','rate','cache','labels','output','input']){
   if(chip.scrollWidth<=available)break;
   if(key==='labels'){slot.setAttribute('data-short','');continue}
   if(visible>1&&!groups[key].group.hidden){groups[key].group.hidden=true;visible--}
  }
  if(tip.isConnected)show();
 }
 function queue(){if(box&&!frame)frame=requestAnimationFrame(layout)}
 const sizes=new ResizeObserver(queue);
 function clear(){
  sizes.disconnect();cancelAnimationFrame(frame);frame=0;
  box=editor=epoch=null;value=undefined;
  hide();
  if(slot.parentNode){slot.remove();onPlacement?.()}
 }
 function configure(next,lang,selected){
  if(mode===next&&language===lang&&fields===selected)return;
  fields=selected;mode=next;language=lang;slot.lang=tip.lang=lang;
  if(mode==='off')clear();
  else if(box){render();queue()}
 }
 function track(owner,input,id){
  if(!owner||mode==='off'){
   if(box)clear();
   return false;
  }
  if(box!==owner||editor!==input||slot.parentNode!==box){
   clear();box=owner;editor=input;
   for(const copy of box.querySelectorAll(':scope > [data-sun-context]'))copy.remove();
   box.append(slot);onPlacement?.();
   // The slot follows the full composer width. Rewrapping the draft
   // changes the editor height but does not change the space for fields.
   sizes.observe(slot);sizes.observe(chip);
  }
  if(epoch!==id){epoch=id;value=undefined;render()}
  return true;
 }
 const count=n=>Number.isSafeInteger(n)&&n>=0;
 function receive(id,usage){
  if(!box||epoch!==id)return false;
  if(usage!==null&&usage!=='unavailable'){
   if(!Array.isArray(usage)||![2,6].includes(usage.length)||!count(usage[0])||
     usage[1]!==null&&(!count(usage[1])||usage[1]===0||usage[0]>usage[1]))return false;
   if(usage.length===6&&(!usage.slice(2,5).every(n=>n===null||count(n))||
     usage[4]!==null&&(usage[2]===null||usage[4]>usage[2])||
     usage[5]!==null&&(!Number.isFinite(usage[5])||usage[5]<0)))return false;
  }
  value=usage;render();return true;
 }
 return {configure,track,receive,queue,clear,pending:()=>value===undefined};
})
