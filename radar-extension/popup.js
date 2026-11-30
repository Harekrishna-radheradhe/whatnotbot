const out=document.getElementById('results');
function line(s){const p=document.createElement('p');p.textContent=s;out.append(p);}
function link(url,title){const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=title;out.append(a);}
function inspect(){
 const visible=e=>e.getClientRects().length>0 && getComputedStyle(e).visibility==='visible';
 const pattern=/\bgiveaway\s+with\s+([\d,]+)\s+entr(?:y|ies)\b/i;
 const candidates=[...document.querySelectorAll('button,[role="button"],span,p,div')].filter(e=>visible(e)&&e.children.length<=3);
 let count=null;
 for(const e of candidates){const t=(e.innerText||'').trim();if(t.length>100)continue;const m=t.match(pattern);if(m){const n=Number(m[1].replace(/,/g,''));if(Number.isSafeInteger(n)&&n>=0){count=n;break;}}}
 const links=new Map();
 for(const a of document.querySelectorAll('a[href]')){
 if(!visible(a))continue;
 const u=new URL(a.href,location.href);
 if(u.origin!==location.origin||!/^\/live\/[^/]+/.test(u.pathname))continue;
 const text=(a.innerText||a.getAttribute('aria-label')||'').trim().replace(/\s+/g,' ').slice(0,160);
 const key=u.origin+u.pathname;
 if(!links.has(key)||text.length>links.get(key).title.length)links.set(key,{url:key,title:text||'Livestream',hint:/\bgiveaways?\b|\bgivvy\b|\bgivvys\b/i.test(text)});
 }
 const body=document.body.innerText||'';
 const heading=body.match(/\bUpcoming Giveaways\s*\(\s*(\d+)\s*\)/i);
 const upcoming=[];
 if(heading){
 const section=body.slice(heading.index+heading[0].length,heading.index+heading[0].length+2500);
 const lines=section.split(/\n/).map(s=>s.trim()).filter(Boolean);
 for(let i=1;i<lines.length&&upcoming.length<Number(heading[1]);i++){
 if(/^(?:chat|watching|products\s*\(|sold|auction)$/i.test(lines[i]))break;
 if(/^Qty\.?\s*:?\s*\d+$/i.test(lines[i])&&!/^Qty/i.test(lines[i-1]))upcoming.push(lines[i-1]);
 }
 }
 return {upcomingCount:heading?Number(heading[1]):null,upcoming,count,links:[...links.values()].sort((a,b)=>Number(b.hint)-Number(a.hint)).slice(0,80),url:location.href};
}
document.getElementById('scan').onclick=async()=>{
 out.replaceChildren();
 try{
 const [tab]=await chrome.tabs.query({active:true,currentWindow:true});
 const u=new URL(tab.url);
 if(u.protocol!=='https:'||!['www.whatnot.com','whatnot.com'].includes(u.hostname)){line('Open a Whatnot page first.');return;}
 const [{result:r}]=await chrome.scripting.executeScript({target:{tabId:tab.id},func:inspect});
 if(r.count!==null){line('Visible giveaway entries: '+r.count);line(r.count>0?'Estimated chance with one winner and unchanged eligible count: '+(100/r.count).toFixed(3)+'%':'Odds unknown');line('Prize and eligibility not verified. Expand the giveaway card manually.');link(r.url,'Open observed stream');}
 else line('No matching visible giveaway counter found. This does not prove there is no giveaway.');
 if(r.upcomingCount!==null){line('Upcoming giveaways: '+r.upcomingCount+' (not active entries)');for(const title of r.upcoming)line('• '+title);if(r.upcoming.length<r.upcomingCount)line('Some prize names were not readable.');}
 if(r.links.length){line('Visible stream links: '+r.links.length+' (title hints are not confirmed giveaways).');for(const item of r.links)link(item.url,(item.hint?'Giveaway hint: ':'')+item.title);}
 }catch(e){line('Inspection failed: '+e.message);}
};