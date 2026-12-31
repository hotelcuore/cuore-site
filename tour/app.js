/* ネイチャーツアー：お客様のページ */
const API='https://script.google.com/macros/s/AKfycbwz3zODv3FcqVAra2q_S6iQ4Ir5jnic_yaBFWvsb8lKN3SA9_qhVfETwNZW4iojfBVi2w/exec',WD='日月火水木金土';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
/* 日付は "2027-01-14" の文字で扱い、いつも日本時間で計算する */
const jst=()=>new Date(Date.now()+9*3600e3);
const today=()=>jst().toISOString().slice(0,10);
const add=(d,n)=>new Date(Date.parse(d+'T00:00Z')+n*864e5).toISOString().slice(0,10);
const diff=(a,b)=>Math.round((Date.parse(b)-Date.parse(a))/864e5);
const wd=d=>new Date(d+'T00:00Z').getUTCDay();
const jd=d=>d?`${+d.slice(5,7)}月${+d.slice(8)}日（${WD[wd(d)]}）`:'';
const isDate=d=>/^\d{4}-\d\d-\d\d$/.test(d||'')&&!isNaN(Date.parse(d));
/* 予約のしくみを呼ぶ。お客様の情報はここには置かない */
const call=(fn,...args)=>window.TOUR_CALL?window.TOUR_CALL(fn,args):fetch(API,{method:'POST',body:JSON.stringify({fn,args})}).then(r=>r.json()).then(d=>{if(!d.ok)throw new Error(d.error||'error');return d.result});
const S={ready:false,fail:false,days:{},lastDay:'',price:null};
const lastDay=()=>S.lastDay||today();
const winter=d=>!!S.price&&d>=S.price.winterStart&&d<=S.price.winterEnd;
const untilText=()=>{const l=lastDay();return l>today()?`お申し込みは、${+l.slice(0,4)}年${jd(l)}の参加分まで受け付けています。その先の予定は、決まりしだいお知らせします。`:`現在、ご予約の受付を停止しています。受付を始めるときは、このページでお知らせします。`};
const mark=d=>{const x=S.days[d];return x?{m:x.m,why:x.why}:{m:'x',why:d<=today()?'closed':'after'}},rem=d=>S.days[d]?.left||{g:0,p:0,d:0,s:0};
const SYM={o:'○',t:'△',x:'×'},WHY={holiday:'土日祝は、お休みです。',full:'この日は満員です。',off:'この日はお休みです。',closed:'この日の受付は終わりました。',get after(){return untilText()}};
const yen=n=>Number(n).toLocaleString('ja-JP');
/* 近くの空いている日 */
function near(d,n=3,skip){const r=[];for(let i=1;i<50&&r.length<n;i++)for(const x of[add(d,i),add(d,-i)])if(r.length<n&&x!==skip&&mark(x).m!=='x')r.push(x);return r.sort()}
/* 定員をどれだけ超えるか */
function over(b){const r=rem(b.date),p=b.adults+b.kids,x=[p>r.p&&`${p-r.p}名オーバー`,b.dogs>r.d&&`ワンちゃん${b.dogs-r.d}頭オーバー`,b.kids&&mark(b.date).m==='t'&&'ほかの組と日にちが重なる'].filter(Boolean);return{any:x.length>0,text:x.join('、')}}

let tt;function toast(t){const e=$('#toast');e.textContent=t;try{e.hidePopover()}catch{}try{e.showPopover()}catch{}clearTimeout(tt);tt=setTimeout(()=>{try{e.hidePopover()}catch{}},5200)}

/* お客様のページ：カレンダーと申込フォーム */
/* カレンダー（お客様用と管理用で同じ形を使う） */
let cm='',cd='';
const mAdd=(m,n)=>{const d=new Date(Date.UTC(+m.slice(0,4),+m.slice(5,7)-1+n,1));return d.toISOString().slice(0,7)};
function monthHtml(m,sel,cell,min,max,id){const f=m+'-01',pad=wd(f),n=new Date(Date.UTC(+m.slice(0,4),+m.slice(5,7),0)).getUTCDate();let h='<i></i>'.repeat(pad);
  for(let k=1;k<=n;k++){const d=m+'-'+String(k).padStart(2,'0'),c=cell(d);h+=`<button data-d="${d}" class="${c.k}" aria-pressed="${d===sel}" aria-label="${jd(d)} ${c.l}">${k}<b>${c.s}</b>${c.x||''}</button>`}
  return`<div class="ch"><button data-mv="-1" aria-label="前の月" ${m<=min?'disabled':''}>←</button><h3 id="${id}">${+m.slice(0,4)}年${+m.slice(5,7)}月</h3><button data-mv="1" aria-label="次の月" ${m>=max?'disabled':''}>→</button></div><div class="grid" role="group" aria-labelledby="${id}">${[...WD].map(w=>`<span>${w}</span>`).join('')}${h}</div>`}
function drawCal(){if(!cm)cm=today().slice(0,7);const el=$('#cal'),foc=document.activeElement?.closest?.('#cal')&&(document.activeElement.dataset.d||document.activeElement.dataset.mv);
  el.innerHTML=S.fail?'<p class="nt">空き状況を読み込めませんでした。<button id="again" style="text-decoration:underline;font-weight:700;min-height:44px">もう一度読み込む</button><br>続くときは、<a href="https://lin.ee/pwn1j9kv">公式LINE</a>かお電話（0241-32-3536）でお申し込みください。</p>':S.ready?monthHtml(cm,cd,d=>{const k=mark(d);return{k:k.m+(d<=today()?' past':''),s:d<=today()?'':SYM[k.m],l:{o:'空きあり',t:'残りわずか',x:'受付なし'}[k.m]}},today().slice(0,7),lastDay().slice(0,7),'cmt'):'<p class="nt q">空き状況を読み込んでいます…</p>';
  $('#until-t').textContent=S.ready?untilText():'';
  if(foc)$(`[data-d="${foc}"],[data-mv="${foc}"]`,el)?.focus();drawPan()}
const dayBtns=ds=>`<div class="near">${ds.map(d=>`<button data-go="${d}">${jd(d)} ${SYM[mark(d).m]}</button>`).join('')}</div>`;
function drawPan(){const p=$('#pan');if(!S.ready){p.innerHTML='';p.hidden=true;return}p.hidden=false;
  if(lastDay()<=today()){p.innerHTML='<h3>予約は、現在停止中です</h3><p>受付を始めるときは、このページでお知らせします。ツアーのご質問は、公式LINEでお受けしています。</p>';return}
  if(!cd){p.innerHTML='<p class="sm">○か△の日を押すと、あと何組・何名・ワンちゃん何頭まで入れるかが出ます。</p>';return}
  const k=mark(cd),r=rem(cd);
  if(k.m==='x'){const n=near(cd);p.innerHTML=`<h3>${jd(cd)}</h3><p>${WHY[k.why]}</p>${n.length?`<p class="sm" style="margin-top:14px">近くの空いている日</p>${dayBtns(n)}`:''}`;return}
  p.innerHTML=`<h3>${jd(cd)}<small>あと、これだけ入れます</small></h3><div class="rem"><div>組<b>${r.g}<small>組</small></b></div><div>人数<b>${r.p}<small>名</small></b></div><div>ワンちゃん<b>${r.d}<small>頭</small></b></div></div><button class="btn" id="apply">この日で申し込む</button><p class="sm">人数やワンちゃんの数がこれより多い場合も、ご相談として送れます。</p>`}
$('#cal').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.id==='again')return load();if(b.dataset.mv){cm=mAdd(cm,+b.dataset.mv);drawCal()}else if(b.dataset.d){cd=b.dataset.d;drawCal()}};
$('#pan').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.go){cd=b.dataset.go;cm=cd.slice(0,7);drawCal()}else if(b.id==='apply')openForm(cd)};

/* 申込フォーム */
const blank=()=>({step:1,want:'',in:'',out:'',date:'',date2:'',adults:'',kids:0,dogs:'',breeds:[],dnames:[],bite:'',walkDog:'',okDog:false,name:'',email:'',walk:'',shoes:'',note:'',read:false,agree:false});
let F=blank(),done=null,rules=null,busy=false;
const WALK={A:'普段から登山や山歩きをしている',B:'散歩やアウトドアをときどき楽しむ',C:'外を長く歩くことはあまりない'},WDOG={A:'山道や長い散歩に慣れている',B:'毎日の散歩で30分〜1時間ほど歩く',C:'散歩は短め。あまり歩かない'};
const people=()=>(+F.adults||0)+(+F.kids||0);
const dates=()=>{if(!isDate(F.in)||!isDate(F.out))return[];const n=diff(F.in,F.out);if(n<1||n>14)return[];return Array.from({length:n},(_,i)=>add(F.in,i+1))};
const steps=()=>+F.dogs>0?[1,2,3,4]:[1,3,4],SN={1:'日にちと人数',2:'ワンちゃん',3:'お客様',4:'確認'};
const cons=()=>{if(!F.date||!F.adults||F.dogs==='')return{any:false,text:''};const o=over({adults:+F.adults,kids:+F.kids,dogs:+F.dogs,date:F.date});if(+F.dogs>=4&&!o.any){o.any=true;o.text='ワンちゃんが4頭以上'}return o};
const opt=(vs,v,ph)=>(ph?`<option value="">${ph}</option>`:'')+vs.map(o=>{const[a,b]=Array.isArray(o)?o:[o,o];return`<option value="${a}" ${String(v)===String(a)?'selected':''}>${b}</option>`}).join('');
const req='<em>必須</em>',any='<em class="a">ある方だけ</em>',er=k=>`<p class="er" id="e-${k}"></p>`;
const radios=(n,m,v)=>`<div class="pick">${Object.entries(m).map(([k,t])=>`<label><input type="radio" name="${n}" id="${n}-${k}" value="${k}" ${v===k?'checked':''}><span><b>${k}</b>　${t}</span></label>`).join('')}</div>`;
function openForm(d){done=null;if(d){F.want=d;if(dates().includes(d)&&mark(d).m!=='x')F.date=d}F.step=1;const g=$('#dlg');if(!g.open)g.showModal();drawForm()}
function dateBlock(){const ds=dates();let h='';
  if(!ds.length)return`<p class="nt q" style="margin:0">${F.want?`カレンダーで選んだ日は<b>${jd(F.want)}</b>です。`:''}ご宿泊日を入れると、参加できる日が出ます。${F.want?`この日に参加するには、前の日（${jd(add(F.want,-1))}）のご宿泊が必要です。`:''}</p>`;
  const ok=ds.filter(d=>mark(d).m!=='x');
  h=`<fieldset class="f" id="f-date"><legend>参加したい日${req}</legend>${F.want&&!ds.includes(F.want)?`<p class="nt" style="margin-bottom:10px">カレンダーで選んだ${jd(F.want)}は、このご宿泊日では参加できません。下から選び直すか、ご宿泊日をご確認ください。</p>`:''}<div class="pick">${ds.map(d=>{const k=mark(d),r=rem(d);return`<label><input type="radio" name="date" id="date-${d}" value="${d}" ${k.m==='x'?'disabled':''} ${F.date===d?'checked':''}><span>${jd(d)}　${k.m==='x'?WHY[k.why]:`${SYM[k.m]} あと${r.g}組・${r.p}名・ワンちゃん${r.d}頭`}</span></label>`}).join('')}</div>${ok.length?'':`<p class="nt" style="margin-top:10px">このご宿泊中に参加できる日がありません。カレンダーで、ほかの日をご確認ください。</p>`}${er('date')}</fieldset>`;
  if(ds.length>1&&ok.length>1)h+=`<div class="f"><label for="date2">第2希望の日${any}</label><select id="date2">${opt(ok.filter(d=>d!==F.date).map(d=>[d,jd(d)]),F.date2,'なし')}</select></div>`;
  return h}
/* スノーシューが宿の数より多いか（数はお客様に見せない） */
const shOver=()=>winter(F.date)&&+F.shoes>rem(F.date).s;
const shNote=()=>shOver()?'<p class="nt" style="margin-top:10px">ご希望の数を、ご用意できない場合があります。その場合は、足りない分をお持ちいただくようお願いしています。担当からご連絡します。</p>':'';
/* 料金のめやす。決まった金額は、確定のメールでお知らせする */
const est=()=>{const p=S.price;if(!p||!F.date||!F.adults)return null;if(+F.kids)return 'ご相談';const w=winter(F.date),u=w?p.winter:p.green,n=+F.adults;return yen(u*n)+'円（税込）'};
const solo=()=>{const p=S.price;return p&&+F.adults===1&&!+F.kids?`ほかの組がなく、お一人だけでの開催になる場合は、${yen((winter(F.date)?p.winter:p.green)+p.soloExtra)}円です。<br>`:''};
function noteBlock(){const c=cons();let h='';if(+F.kids>0)h+='<p class="nt q">小学生のお子さまがいる場合は、貸切でのご案内になります。料金は、ご相談のうえお知らせします。</p>';
  if(c.any)h+=`<p class="nt">ご希望の内容は、残りの枠や決まりの数を超えています（${c.text}）。ご案内できる場合もありますので、このまま「ご相談」としてお送りください。担当が確認して、お返事します。</p>`;return h}
const n0=(a,b,u)=>Array.from({length:b-a+1},(_,i)=>[a+i,a+i+u]);
const V={
1:()=>`<p class="nt q">小学校入学前のお子さまは、ご参加いただけません。</p><div class="f"><div class="r2"><div id="f-in"><label for="in" style="font-weight:700">チェックイン${req}</label><input type="date" id="in" value="${esc(F.in)}" min="${add(today(),-14)}" max="${lastDay()}"></div><div id="f-out"><label for="out" style="font-weight:700">チェックアウト${req}</label><input type="date" id="out" value="${esc(F.out)}" min="${isDate(F.in)?add(F.in,1):today()}"></div></div>${er('stay')}</div><div id="dates">${dateBlock()}</div>
<fieldset class="f" style="margin-top:22px"><legend>参加する人数とワンちゃん${req}</legend><div class="r3"><div id="f-adults"><label for="adults">大人</label><select id="adults">${opt(n0(1,8,'名'),F.adults,'選ぶ')}</select></div><div><label for="kids">小学生</label><select id="kids">${opt(n0(0,4,'名'),F.kids)}</select></div><div id="f-dogs"><label for="dogs">ワンちゃん</label><select id="dogs">${opt([[0,'連れていない'],...n0(1,8,'頭')],F.dogs,'選ぶ')}</select></div></div><p class="sm" style="margin-top:6px">中学生以上の方は、大人として数えます。</p>${er('num')}</fieldset><div id="notes">${noteBlock()}</div>`,
2:()=>`${Array.from({length:+F.dogs},(_,i)=>`<div class="f" id="f-dname${i}"><label for="dname${i}">${+F.dogs>1?i+1+'頭目の':''}ワンちゃんのお名前${req}</label><input id="dname${i}" value="${esc(F.dnames[i])}" placeholder="例：モカ" maxlength="30" autocomplete="off">${er('dname'+i)}</div><div class="f" id="f-breed${i}"><label for="breed${i}">${+F.dogs>1?i+1+'頭目の':''}犬種${req}</label><input id="breed${i}" value="${esc(F.breeds[i])}" placeholder="例：トイプードル" maxlength="40">${er('breed'+i)}</div>`).join('')}
<fieldset class="f" id="f-bite"><legend>人やワンちゃんに、かみついたことがありますか？${req}</legend><div class="pick"><label><input type="radio" name="bite" id="bite-0" value="ない" ${F.bite==='ない'?'checked':''}><span>ない</span></label><label><input type="radio" name="bite" id="bite-1" value="ある" ${F.bite==='ある'?'checked':''}><span>ある（担当から確認のご連絡をします）</span></label></div>${er('bite')}</fieldset>
<fieldset class="f" id="f-walkDog"><legend>ワンちゃんの普段の歩き方${req}</legend><p class="sm" style="margin-bottom:8px">2頭以上の場合は、いちばん歩くのが苦手な子に合わせてお選びください。</p>${radios('walkDog',WDOG,F.walkDog)}${er('walkDog')}</fieldset>
<div class="f" id="f-okDog"><b>参加の条件</b><ul class="in" style="margin:6px 0 10px"><li>ほかのワンちゃんと仲良く歩ける</li><li>呼び戻しができて、無駄吠えをしない</li><li>狂犬病と混合ワクチンの接種が済んでいる</li><li>ヒート（発情）中でない</li><li>ツアー中は、常にリードをつける</li></ul><div class="pick"><label><input type="checkbox" id="okDog" ${F.okDog?'checked':''}><span>すべて確認しました</span></label></div>${er('okDog')}</div>`,
3:()=>`<div class="f" id="f-name"><label for="name">代表の方のお名前${req}</label><input id="name" value="${esc(F.name)}" autocomplete="name" maxlength="60">${er('name')}</div><div class="f" id="f-email"><label for="email">メールアドレス${req}</label><input id="email" type="email" inputmode="email" value="${esc(F.email)}" autocomplete="email" maxlength="120" placeholder="例：hanako@example.com">${er('email')}</div>
<fieldset class="f" id="f-walk"><legend>みなさんの普段の歩き方${req}</legend><p class="sm" style="margin-bottom:8px">代表の方か、グループでいちばん近いものをお選びください。</p>${radios('walk',WALK,F.walk)}${er('walk')}</fieldset>
${winter(F.date)?`<div class="f" id="f-shoes"><label for="shoes">スノーシューの貸し出し${req}</label><select id="shoes">${opt([[0,'いらない（持っていく）'],...n0(1,people(),'足')],F.shoes,'必要な数を選ぶ')}</select><p class="sm" style="margin-top:6px">料金に含まれます。数に限りがあるため、足りない場合は、お持ちいただくようお願いすることがあります。</p><div id="shn">${shNote()}</div>${er('shoes')}</div>`:''}
<div class="f"><label for="note">気になること<em class="a">書きたい方だけ</em></label><textarea id="note" maxlength="600" placeholder="例：膝が心配、ほかのワンちゃんが少し苦手">${esc(F.note)}</textarea></div>`,
4:()=>`${noteBlock()}${sumHtml()}<div class="f"><b>キャンセル料</b><table class="fee" style="margin-top:8px"><tbody><tr><th scope="row">前日18時まで</th><td>無料</td></tr><tr><th scope="row">前日18時〜当日朝8時</th><td>料金の50%</td></tr><tr><th scope="row">当日朝8時以降、ご連絡なし</th><td>料金の100%</td></tr></tbody></table><p class="sm" style="margin-top:6px">出発前の体調不良（人・ワンちゃん）は、当日でも無料です。ツアーが始まったあとは、体調不良でも全額をいただきます。</p></div>
<div class="f" id="f-agree"><b>参加利用規約</b><p class="sm" style="margin:2px 0 8px">最後まで読むと、下のチェックが押せます。</p><div class="rule" id="rule" tabindex="0" role="region" aria-label="参加利用規約">${rules?rules.map(([t,x])=>t==='h'||t==='t'?`<h4>${esc(x)}</h4>`:t==='p'?`<p>${esc(x)}</p>`:`<ul><li>${esc(x)}</li></ul>`).join(''):'<p>読み込んでいます…</p>'}</div><div class="pick" style="margin-top:10px"><label><input type="checkbox" id="agree" ${F.read?'':'disabled'} ${F.agree?'checked':''}><span>参加利用規約を読み、内容に同意します。ワンちゃんが起こした事故は、飼い主の責任となることを理解しています。</span></label></div>${er('agree')}</div><p class="sm">お名前とメールアドレスは、ご予約の連絡、ツアーの安全管理、保険の手続きのために使います（<a href="/privacy/" target="_blank" rel="noopener">プライバシーポリシー</a>）。</p><input id="website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;min-height:0"><p class="er" id="e-send" role="alert"></p>`};
function sumHtml(){const r=(k,v)=>`<div><dt>${k}</dt><dd>${esc(v)}</dd></div>`,h=(t,s)=>`<h3>${t}<button data-st="${s}">直す</button></h3>`;
  return`<div class="sum">${h('日にちと人数',1)}<dl style="margin:0">${r('ご宿泊',`${jd(F.in)}〜${jd(F.out)}`)}${r('参加したい日',jd(F.date))}${F.date2?r('第2希望',jd(F.date2)):''}${r('人数',`大人${F.adults}名${+F.kids?`・小学生${F.kids}名`:''}`)}${r('ワンちゃん',+F.dogs?F.dogs+'頭':'連れていない')}</dl></div>${est()?`<p class="nt q"><b>料金　${est()}</b><br>${solo()}ご宿泊代と一緒にお支払いください。確定のメールで、あらためてお知らせします。</p>`:''}${+F.dogs?`<div class="sum">${h('ワンちゃん',2)}<dl style="margin:0">${r('お名前と犬種',F.breeds.slice(0,+F.dogs).map((x,i)=>`${F.dnames[i]||''}（${x}）`).join('、'))}${r('かみついた経験',F.bite)}${r('歩き方',`${F.walkDog} ${WDOG[F.walkDog]}`)}</dl></div>`:''}<div class="sum">${h('お客様',3)}<dl style="margin:0">${r('お名前',F.name)}${r('メール',F.email)}${r('歩き方',`${F.walk} ${WALK[F.walk]}`)}${winter(F.date)?r('スノーシュー',+F.shoes?F.shoes+'足':'いらない'):''}${F.note?r('気になること',F.note):''}</dl></div>`}
function drawForm(keep){const b=$('#body'),f=$('#foot'),y=b.scrollTop;
  if(done){$('#dt').textContent=done.consult?'ご相談を受け付けました':'お申し込みを受け付けました';b.innerHTML=`<p style="font:500 22px/1.6 var(--min);margin-bottom:12px">ありがとうございます。まだ予約は決まっていません。</p><p>担当が内容を確認して、メールでお返事します。受付のメールが届かない場合は、迷惑メールのフォルダをご確認ください。ご質問は、公式LINEで受け付けています。</p><dl class="sum" style="margin-top:20px"><div><dt>受付番号</dt><dd>${esc(done.no)}</dd></div><div><dt>参加したい日</dt><dd>${jd(done.date)}</dd></div></dl>`;f.innerHTML='<button class="btn" data-x>閉じる</button>';b.scrollTop=0;return}
  const ss=steps();if(!ss.includes(F.step))F.step=ss[0];const i=ss.indexOf(F.step),c=cons();$('#dt').textContent=c.any?'ツアーのご相談':'ツアーのお申し込み';
  b.innerHTML=`<ol class="st">${ss.map((s,k)=>`<li class="${k===i?'on':k<i?'dn':''}" ${k===i?'aria-current="step"':''}>${SN[s]}</li>`).join('')}</ol>`+V[F.step]();
  f.innerHTML=(i?'<button class="btn l" data-back>戻る</button>':'')+(F.step===4?`<button class="btn" data-send ${busy?'disabled':''}>${c.any?'この内容で相談する':'この内容で申し込む'}</button>`:'<button class="btn" data-next>次へ</button>');
  if(F.step===4)ruleWatch();b.scrollTop=keep?y:0}
function ruleWatch(){const r=$('#rule');const go=()=>{r.onscroll=()=>{if(!F.read&&r.scrollTop+r.clientHeight>=r.scrollHeight-12){F.read=true;$('#agree').disabled=false}}};
  if(rules)go();else fetch('rules.json').then(x=>{if(!x.ok)throw 0;return x.json()}).then(j=>{rules=j;if(F.step===4&&$('#dlg').open&&!done)drawForm(true)}).catch(()=>{r.innerHTML='<p>規約を読み込めませんでした。通信を確かめて、もう一度開いてください。</p>'})}
/* 入力を受け取る */
$('#body').addEventListener('input',e=>{const t=e.target,k=t.name||t.id;if(!k)return;
  if(k.startsWith('breed'))F.breeds[+k.slice(5)]=t.value;else if(k.startsWith('dname'))F.dnames[+k.slice(5)]=t.value;else if(t.type==='checkbox')F[k]=t.checked;else if(k in F)F[k]=t.value;
  t.closest('.bad')?.classList.remove('bad');const x=t.closest('.f')?.querySelector('.er');if(x)x.textContent='';
  if(k==='shoes')$('#shn').innerHTML=shNote();
  if(F.step===1){if(k==='in'||k==='out'){if(k==='in'&&isDate(F.in)){$('#out').min=add(F.in,1);if(isDate(F.out)&&F.out<=F.in){F.out='';$('#out').value=''}}
      const ds=dates().filter(d=>mark(d).m!=='x');if(!ds.includes(F.date))F.date=ds.includes(F.want)?F.want:ds.length===1?ds[0]:'';if(!ds.includes(F.date2)||F.date2===F.date)F.date2='';$('#e-stay').textContent=isDate(F.in)&&isDate(F.out)&&diff(F.in,F.out)>14?'14泊までのご宿泊で入力してください。':'';$('#dates').innerHTML=dateBlock()}
    if(k==='date'){if(F.date2===F.date)F.date2='';const y=$('#body').scrollTop;$('#dates').innerHTML=dateBlock();$('#date-'+F.date)?.focus({preventScroll:true});$('#body').scrollTop=y}
    if(k==='adults'||k==='kids'){if(+F.shoes>people())F.shoes='';$('#e-num').textContent=''}if(k==='dogs')$('#e-num').textContent='';$('#notes').innerHTML=noteBlock();$('#dt').textContent=cons().any?'ツアーのご相談':'ツアーのお申し込み'}});
function check(s){const E=[];const bad=(id,m,k=id)=>E.push([id,m,k]);
  if(s===1){if(!isDate(F.in))bad('in','チェックインの日を入れてください。','stay');else if(!isDate(F.out))bad('out','チェックアウトの日を入れてください。','stay');else if(diff(F.in,F.out)<1)bad('out','チェックアウトは、チェックインより後の日にしてください。','stay');else if(diff(F.in,F.out)>14)bad('out','14泊までのご宿泊で入力してください。','stay');else if(!F.date||!dates().includes(F.date)||mark(F.date).m==='x')bad('date','参加したい日を選んでください。');
    if(!F.adults)bad('adults','大人の人数を選んでください。','num');else if(people()>9)bad('adults','10名以上は、公式LINEかお電話でご相談ください。','num');else if(F.dogs==='')bad('dogs','ワンちゃんの頭数を選んでください。','num')}
  if(s===2){for(let i=0;i<+F.dogs;i++){if(!(F.dnames[i]||'').trim())bad('dname'+i,'ワンちゃんのお名前を入れてください。');if(!(F.breeds[i]||'').trim())bad('breed'+i,'犬種を入れてください。')}if(!F.bite)bad('bite','どちらかを選んでください。');if(!F.walkDog)bad('walkDog','近いものを選んでください。');if(!F.okDog)bad('okDog','条件をご確認のうえ、チェックを入れてください。')}
  if(s===3){if(!F.name.trim())bad('name','お名前を入れてください。');if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(F.email.trim()))bad('email','メールアドレスをご確認ください。');if(!F.walk)bad('walk','近いものを選んでください。');if(winter(F.date)&&F.shoes==='')bad('shoes','必要な数を選んでください。')}
  if(s===4&&!F.agree)bad('agree',F.read?'同意のチェックを入れてください。':'規約を最後まで読んで、チェックを入れてください。');return E}
function show(E){$$('.er',$('#body')).forEach(x=>x.textContent='');$$('.bad',$('#body')).forEach(x=>x.classList.remove('bad'));E.forEach(([id,m,k])=>{const x=$('#e-'+k);if(x)x.textContent=m;$('#f-'+id)?.classList.add('bad')});
  const b=$('#f-'+E[0][0]);if(b){b.scrollIntoView({block:'center'});$('input:not(:disabled),select',b)?.focus({preventScroll:true})}}
async function send(){for(const s of steps()){const E=check(s);if(E.length){F.step=s;drawForm();show(E);if(s===1)toast('空き状況が変わりました。日にちをご確認ください。');return}}
  if(busy)return;busy=true;const sb=$('#foot [data-send]'),es=$('#e-send');if(sb){sb.disabled=true;sb.textContent='送っています…'}if(es)es.textContent='';const n=+F.dogs,j=a=>a.slice(0,n).map(x=>x.trim()).join('、');
  try{const r=await call('createTourRequest',{website:$('#website')?.value||'',agree:F.agree,name:F.name.trim(),email:F.email.trim(),checkin:F.in,checkout:F.out,date:F.date,date2:F.date2||'',adults:+F.adults,kids:+F.kids,dogs:n,dogNames:j(F.dnames),breeds:j(F.breeds),bite:n?F.bite:'',walk:F.walk,walkDog:n?F.walkDog:'',shoes:winter(F.date)?+F.shoes:0,note:F.note.trim()});
    done={no:r.no,consult:r.consult,date:F.date};F=blank();busy=false;drawForm();load()}
  catch(x){busy=false;const m=String(x?.message||'').replace(/^.*?Error:\s*/,'');drawForm(true);const e=$('#e-send');if(e){e.textContent=/[ぁ-ん]/.test(m)?m:'送れませんでした。通信を確かめて、もう一度お試しください。続くときは、公式LINEかお電話でご連絡ください。';e.scrollIntoView({block:'center'})}if(/受け付けていません/.test(m))load()}}
$('#foot').onclick=e=>{const b=e.target.closest('button');if(!b)return;const ss=steps(),i=ss.indexOf(F.step);
  if('x'in b.dataset)$('#dlg').close();else if('back'in b.dataset){F.step=ss[i-1];drawForm()}else if('next'in b.dataset){const E=check(F.step);if(E.length)return show(E);F.step=steps()[i+1];drawForm()}else if('send'in b.dataset){const E=check(4);if(E.length)return show(E);send()}};
$('#body').addEventListener('click',e=>{const b=e.target.closest('[data-st]');if(b){F.step=+b.dataset.st;drawForm()}});
$('#dx').onclick=()=>$('#dlg').close();$('#dlg').addEventListener('close',()=>{if(done){done=null}});
/* このページだけの動き：メニュー、重ねて開く画面、見本の空き状況 */
const hd=$('#hd'),mb=$('#mb'),mn=$('#mn'),sub=$('#sub'),sb=$('#sb');
const onTop=()=>hd.classList.toggle('on',scrollY>60);addEventListener('scroll',onTop,{passive:true});onTop();
const menu=o=>{mn.hidden=!o;mb.setAttribute('aria-expanded',o);mb.textContent=o?'閉じる':'メニュー'};
mb.onclick=()=>menu(mn.hidden);mn.onclick=e=>{if(e.target.closest('a'))menu(false)};
document.addEventListener('click',e=>{if(!mn.hidden&&!e.target.closest('#mn,#mb'))menu(false)});
addEventListener('keydown',e=>{if(e.key==='Escape'&&!mn.hidden){menu(false);mb.focus()}});
/* 服装の見本と規約は、押したときだけ読み込む */
const SUB={fuku:['冬の服装の見本','fuku.html'],kiyaku:['参加利用規約','rules.json']},got={};
const ruleHtml=j=>'<div class="rl">'+j.map(([t,x])=>t==='h'||t==='t'?`<h4>${esc(x)}</h4>`:t==='p'?`<p>${esc(x)}</p>`:`<ul><li>${esc(x)}</li></ul>`).join('')+'</div>';
let now='';
async function openSub(k){now=k;const[t,u]=SUB[k];$('#st').textContent=t;sb.innerHTML=got[k]||'<p>読み込んでいます…</p>';if(!sub.open)sub.showModal();sb.scrollTop=0;if(got[k])return;
  try{const r=await fetch(u);if(!r.ok)throw 0;got[k]=k==='kiyaku'?ruleHtml(rules=await r.json()):await r.text();if(now===k)sb.innerHTML=got[k]}
  catch{if(now===k){sb.innerHTML='<p>読み込めませんでした。通信を確かめて、もう一度お試しください。</p><button class="btn l" style="margin-top:14px">もう一度読み込む</button>';$('.btn',sb).onclick=()=>openSub(k)}}}
document.addEventListener('click',e=>{const b=e.target.closest('[data-open]');if(b)return openSub(b.dataset.open);if(e.target.closest('a[href="#kiyaku"]')){e.preventDefault();openSub('kiyaku')}});
$('#sx').onclick=()=>sub.close();sub.addEventListener('click',e=>{if(e.target===sub)sub.close()});
/* 「予約する」を押したら、カレンダーへ */
$$('a[href="#yoyaku"]').forEach(a=>a.addEventListener('click',()=>menu(false)));
/* 管理画面で直した写真と文章 */
function photos(ps){for(const[k,p]of Object.entries(ps||{})){const e=$(`[data-ph="${CSS.escape(k)}"]`);if(!e)continue;const i=$('img',e),was=i.getAttribute('src');
  if(p.id){i.onerror=()=>{i.onerror=null;i.src=was};i.src=window.DEMO_IMG?.(p.id)||`https://drive.google.com/thumbnail?id=${encodeURIComponent(p.id)}&sz=w${k==='hero'?1700:1200}`}
  if(p.a)i.alt=p.a;if(k==='hero'&&p.y!=null)i.style.objectPosition=`${p.x}% ${p.y}%`;const li=e.closest('.exp li');if(li){if(p.h)$('h3',li).textContent=p.h;if(p.t!=null)$('p',li).textContent=p.t}}}
async function load(){S.fail=false;S.ready=false;drawCal();try{const r=await call('getTourPublic');Object.assign(S,{days:r.days,lastDay:r.lastDay,price:r.price,ready:true});const p=r.price;for(const[k,v]of Object.entries({winter:p.winter,winter1:p.winter+p.soloExtra,green:p.green,green1:p.green+p.soloExtra}))$$(`[data-y="${k}"]`).forEach(e=>e.textContent=yen(v));photos(r.photos);
    const n=m=>Object.keys(r.days).filter(d=>d.startsWith(m)&&r.days[d].m!=='x').length;if(!cd&&n(cm)<4&&mAdd(cm,1)<=lastDay().slice(0,7))cm=mAdd(cm,1)}catch(e){console.warn('tour',e);S.fail=true}
  drawCal();if($('#dlg').open&&!done&&F.step===1&&$('#dates'))$('#dates').innerHTML=dateBlock()}
cm=today().slice(0,7);load();
const hash=()=>{const k=location.hash.slice(1);if(SUB[k])openSub(k)};hash();addEventListener('hashchange',hash);
