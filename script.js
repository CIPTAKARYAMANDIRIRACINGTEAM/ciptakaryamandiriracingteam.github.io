"use strict";
const byId=new Map(products.map(p=>[p.id,p]));
const numberFormat=new Intl.NumberFormat("id-ID");
const price=n=>"Rp"+numberFormat.format(n);
const wa="https://wa.me/6281374347075";
const key="ckmrt-cart-v1";
const sanitize=raw=>Object.fromEntries(Object.entries(raw&&typeof raw==="object"&&!Array.isArray(raw)?raw:{}).filter(([id,n])=>byId.has(id)&&Number.isInteger(n)&&n>=1&&n<=99));
let cart={};
try{cart=sanitize(JSON.parse(localStorage.getItem(key)||"{}"));}catch{}
const count=()=>Object.values(cart).reduce((sum,n)=>sum+n,0);
const save=()=>{try{localStorage.setItem(key,JSON.stringify(cart));}catch{let warning=document.querySelector(".storage-warning");if(!warning){warning=document.createElement("p");warning.className="storage-warning";warning.setAttribute("role","status");warning.textContent="Penyimpanan keranjang tidak tersedia. Selesaikan pesanan pada halaman ini.";document.querySelector("main")?.prepend(warning);}}};
const updateCount=()=>document.querySelectorAll("[data-cart-count]").forEach(el=>{el.hidden=!count();el.textContent=count()?"("+count()+")":"";pulse(el,"motion-count");});
const cartUi=document.querySelector("[data-cart-ui]");
const cartBox=document.querySelector("[data-cart]");
const total=document.querySelector("[data-total]");
const checkout=document.querySelector("[data-checkout]");
const clear=document.querySelector("[data-clear]");
const feedback=document.querySelector("[data-feedback]");
const node=(tag,text,cls)=>{const el=document.createElement(tag);if(text)el.textContent=text;if(cls)el.className=cls;return el;};
function summarize(){
 updateCount();
 if(typeof syncQuickCart==="function")syncQuickCart();
 if(!cartUi)return;
 const known=Object.entries(cart).reduce((sum,[id,n])=>sum+(byId.get(id).price||0)*n,0);
 const unknown=Object.keys(cart).some(id=>byId.get(id).price===null);
 total.textContent=count()?(known?"Subtotal referensi mulai "+price(known)+(unknown?" + produk by request":""):"Harga berdasarkan konfirmasi")+". Belum termasuk biaya lain.":"";
 checkout.disabled=!count();clear.disabled=!count();pulse(total,"motion-total");
}
function render(){
 if(cartUi){
  cartBox.replaceChildren();
  if(!count())cartBox.append(node("p","Keranjang kosong. Tambahkan produk dari katalog."));
  for(const [id,qty] of Object.entries(cart)){
   const product=byId.get(id), row=node("div","","cart-row");
   const info=node("div");info.append(node("strong",product.name),node("p",product.price===null?"Harga by request":price(product.price)+" / unit","small"));row.append(info);
   const input=node("input");input.type="number";input.min="1";input.max="99";input.step="1";input.value=qty;input.setAttribute("aria-label","Jumlah "+product.name);
   input.addEventListener("change",()=>{const n=input.valueAsNumber;if(Number.isInteger(n)&&n>=1&&n<=99){cart[id]=n;save();summarize();}else{input.value=cart[id];if(feedback)feedback.textContent="Jumlah harus berupa bilangan bulat 1–99."; }});row.append(input);
   const remove=node("button","Hapus","cart-remove");remove.type="button";remove.setAttribute("aria-label","Hapus "+product.name);remove.addEventListener("click",()=>{delete cart[id];save();render();if(!clear.disabled)clear.focus();else [...document.querySelectorAll("[data-add]")].find(el=>!el.closest("[hidden]"))?.focus();});row.append(remove);cartBox.append(row);
  }
 }
 summarize();
}
function validText(form){
 let ok=true;
 for(const input of form.querySelectorAll("input[required],textarea[required]")){
  input.setCustomValidity(input.value.trim()?"":"Isian tidak boleh kosong.");
  if(!input.validity.valid)ok=false;
 }
 if(!ok)form.reportValidity();
 return ok;
}
function prepareForm(form){
 for(const input of form.querySelectorAll("input,textarea"))input.addEventListener("input",()=>input.setCustomValidity(""));
 form.addEventListener("submit",event=>event.preventDefault());
}
const dataText=(data,key)=>String(data.get(key)||"").trim();
document.querySelectorAll("[data-year]").forEach(el=>el.textContent=new Date().getFullYear());
document.querySelectorAll("[data-add]").forEach(btn=>{btn.hidden=false;btn.addEventListener("click",()=>{const id=btn.dataset.add;if(!byId.has(id))return;const old=cart[id]||0;cart[id]=Math.min(99,old+1);save();render();pulse(btn,"motion-add");flyToCart(btn);const message=old===99?"Maksimum 99 unit per produk.":byId.get(id).name+" ditambahkan ke keranjang.";if(feedback)feedback.textContent=message;const item=btn.closest(".card")?.querySelector(".item-feedback");if(item)item.textContent=message;});});
if(cartUi){
 cartUi.hidden=false;
 clear.addEventListener("click",()=>{if(!window.confirm("Kosongkan semua produk di keranjang?"))return;cart={};save();render();if(feedback)feedback.textContent="Keranjang dikosongkan.";[...document.querySelectorAll("[data-add]")].find(el=>!el.closest("[hidden]"))?.focus();});
 const order=document.querySelector("[data-order]");prepareForm(order);
 order.addEventListener("submit",event=>{if(!count()||!validText(order)||!order.reportValidity())return;const d=new FormData(order);const rows=Object.entries(cart).map(([id,n])=>"- "+byId.get(id).name+" x "+n);const message=["Halo CKMRT, saya ingin mengajukan pesanan:","Nama: "+dataText(d,"customer"),"Motor: "+dataText(d,"motor"),...rows,"Catatan: "+(dataText(d,"note")||"-"),"Mohon konfirmasi stok, kompatibilitas, harga akhir dan pengiriman."].join("\n");window.location.assign(wa+"?text="+encodeURIComponent(message));});
}
const search=document.querySelector("[data-search]");
if(search){search.hidden=false;const input=search.querySelector("input"),items=[...document.querySelectorAll("[data-products] .card")];const filter=()=>{const q=input.value.trim().toLocaleLowerCase("id");let n=0;for(const item of items){const name=byId.get(item.id)?.name||"";item.hidden=!name.toLocaleLowerCase("id").includes(q);if(!item.hidden){n++;pulse(item,"motion-filter");}}search.querySelector("[data-count]").textContent=n+" produk ditemukan.";const empty=document.querySelector("[data-filter-empty]");if(empty)empty.hidden=n!==0;};input.addEventListener("input",filter);filter();}
const contact=document.querySelector("[data-contact]");
if(contact){contact.hidden=false;prepareForm(contact);contact.addEventListener("submit",event=>{if(!validText(contact)||!contact.reportValidity())return;const d=new FormData(contact);const message=["Halo CKMRT,","Nama: "+dataText(d,"nama"),"Keperluan: "+dataText(d,"topik"),"Pesan: "+dataText(d,"pesan")].join("\n");window.location.assign(wa+"?text="+encodeURIComponent(message));});}
window.addEventListener("storage",event=>{if(event.key!==key&&event.key!==null)return;try{cart=sanitize(JSON.parse(event.newValue||"{}"));}catch{cart={};}render();});
render();

/* Progressive motion: content stays visible if JavaScript or observers are unavailable. */
const motion=window.matchMedia("(prefers-reduced-motion: reduce)");
if("IntersectionObserver" in window&&!motion.matches){
 const observer=new IntersectionObserver(entries=>{for(const entry of entries){if(entry.isIntersecting){entry.target.classList.add("motion-in");observer.unobserve(entry.target);}}},{threshold:.12});
 document.querySelectorAll(".sectionhead,.card,.support-inner,.split>.panel,.split>div:first-child,.race-tile,.panel,.media-card,.partner,.foot,.rider-number,.race-stat").forEach(el=>observer.observe(el));
}
const progress=document.querySelector(".scroll-progress");
if(progress){let pending=false;const update=()=>{const root=document.documentElement;const max=root.scrollHeight-innerHeight;const value=max>0?Math.max(0,Math.min(1,scrollY/max)):0;progress.style.transform="scaleX("+value+")";pending=false;};const queue=()=>{if(!pending){pending=true;requestAnimationFrame(update);}};addEventListener("scroll",queue,{passive:true});addEventListener("resize",queue,{passive:true});update();}

/* Motion and responsive UI; base content remains accessible without JS. */
function pulse(el,cls){if(!el||document.documentElement.classList.contains("motion-user-paused")||matchMedia("(prefers-reduced-motion: reduce)").matches)return;el.classList.remove(cls);void el.offsetWidth;el.classList.add(cls);}
const menu=document.querySelector("[data-menu]"),nav=document.querySelector("#site-nav"),mobile=matchMedia("(max-width:900px)");
if(menu&&nav){
 const header=menu.closest(".header"),glyph=menu.querySelector("span");
 header?.classList.add("nav-ready");
 const opened=()=>menu.getAttribute("aria-expanded")==="true";
 const close=()=>{menu.setAttribute("aria-expanded","false");menu.setAttribute("aria-label","Buka menu");if(glyph)glyph.textContent="☰";nav.classList.remove("menu-open");nav.hidden=mobile.matches;};
 const sync=()=>{menu.hidden=!mobile.matches;close();};
 menu.addEventListener("click",()=>{if(opened()){close();return;}nav.hidden=false;nav.classList.add("menu-open");menu.setAttribute("aria-expanded","true");menu.setAttribute("aria-label","Tutup menu");if(glyph)glyph.textContent="×";});
 document.addEventListener("keydown",e=>{if(e.key==="Escape"&&opened()){close();menu.focus();}});
 document.addEventListener("pointerdown",e=>{if(opened()&&!nav.contains(e.target)&&!menu.contains(e.target))close();});
 nav.addEventListener("click",e=>{if(opened()&&e.target.closest("a"))close();});
 nav.addEventListener("focusout",e=>{if(opened()&&e.relatedTarget&&!nav.contains(e.relatedTarget)&&!menu.contains(e.relatedTarget))close();});
 mobile.addEventListener("change",sync);sync();
}
function syncQuickCart(){const dlg=document.querySelector("#quick-cart");if(!dlg||!dlg.open)return;const items=dlg.querySelector("[data-quick-items]");items.replaceChildren();if(!count())items.append(node("p","Keranjang kosong."));for(const [id,n] of Object.entries(cart)){const row=node("div","","cart-row");const product=byId.get(id),info=node("div");info.append(node("strong",product.name),node("p",product.price===null?"Harga by request":price(product.price)+" / unit","small"));row.append(info);const qty=node("input");qty.type="number";qty.min="1";qty.max="99";qty.value=n;qty.setAttribute("aria-label","Jumlah cepat "+byId.get(id).name);qty.addEventListener("change",()=>{const next=qty.valueAsNumber;if(Number.isInteger(next)&&next>=1&&next<=99){cart[id]=next;save();render();dlg.querySelector("[aria-label='"+qty.getAttribute("aria-label")+"']")?.focus();}else{qty.value=cart[id];let msg=dlg.querySelector(".cart-notice");if(!msg){msg=node("p","","cart-notice");msg.setAttribute("role","status");dlg.querySelector("[data-quick-items]").append(msg);}msg.textContent="Jumlah harus bilangan bulat 1–99.";}});const remove=node("button","Hapus","cart-remove");remove.type="button";remove.setAttribute("aria-label","Hapus cepat "+byId.get(id).name);remove.addEventListener("click",()=>{delete cart[id];save();render();dlg.querySelector("[data-close-cart]")?.focus();});row.append(qty,remove);items.append(row);}const known=Object.entries(cart).reduce((sum,[id,n])=>sum+(byId.get(id).price||0)*n,0),unknown=Object.keys(cart).some(id=>byId.get(id).price===null);const nextOrder=dlg.querySelector("[data-go-order]");if(nextOrder){nextOrder.setAttribute("aria-disabled",String(!count()));nextOrder.tabIndex=count()?0:-1;}dlg.querySelector("[data-quick-total]").textContent=count()?(known?"Subtotal referensi "+price(known)+(unknown?" + by request":""):"Harga berdasarkan konfirmasi"):"";}
const quick=document.querySelector("#quick-cart"),openCart=document.querySelector("[data-open-cart]");if(quick&&typeof quick.showModal==="function"){const show=()=>{if(!quick.open)quick.showModal();syncQuickCart();};if(openCart){openCart.hidden=false;openCart.addEventListener("click",show);}document.querySelector("[data-header-cart]")?.addEventListener("click",e=>{if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();show();});quick.querySelector("[data-close-cart]").addEventListener("click",()=>quick.close());quick.querySelector("[data-go-order]").addEventListener("click",e=>{if(!count()){e.preventDefault();return;}quick.close();});}
const light=document.querySelector("#lightbox"),preview=document.querySelector("[data-lightbox]");
const mediaEntries=[{src:"/assets/ckmrt-logo-transparent.png",title:"Logo asli CKMRT"}];let mediaIndex=0;
function openMedia(index){if(!light||typeof light.showModal!=="function")return;mediaIndex=(index+mediaEntries.length)%mediaEntries.length;const item=mediaEntries[mediaIndex],img=light.querySelector("img");img.src=item.src;img.alt=item.title;for(const el of light.querySelectorAll("[data-prev-media],[data-next-media]"))el.hidden=mediaEntries.length<2;if(!light.open)light.showModal();}
if(light&&preview&&typeof light.showModal==="function"){preview.addEventListener("click",event=>{if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;event.preventDefault();openMedia(0);});light.querySelector("[data-close-lightbox]").addEventListener("click",()=>light.close());light.querySelector("[data-prev-media]")?.addEventListener("click",()=>openMedia(mediaIndex-1));light.querySelector("[data-next-media]")?.addEventListener("click",()=>openMedia(mediaIndex+1));light.addEventListener("keydown",event=>{if(event.key==="ArrowLeft"||event.key==="ArrowRight"){event.preventDefault();openMedia(mediaIndex+(event.key==="ArrowLeft"?-1:1));}});}
if(feedback)new MutationObserver(()=>pulse(feedback,"motion-feedback")).observe(feedback,{childList:true,characterData:true,subtree:true});
document.addEventListener("visibilitychange",()=>document.documentElement.classList.toggle("motion-paused",document.hidden));
/* Data-driven racing and media views; actual entries supplied by CKMRT. */
const feeds=[...document.querySelectorAll("[data-feed]")];
const assetPath=(value,extensions)=>typeof value==="string"&&/^\/assets\/[a-zA-Z0-9_./-]+$/.test(value)&&!value.includes("..")&&extensions.test(value)?value:null;
const isoDate=value=>typeof value==="string"&&/^\d{4}-\d{2}-\d{2}(?:T.*)?$/.test(value)&&Number.isFinite(Date.parse(value));
const dateLabel=value=>new Intl.DateTimeFormat("id-ID",{dateStyle:"long",timeZone:"Asia/Jakarta"}).format(new Date(value));
function raceMeta(card,item,field,label){if(typeof item[field]==="string"&&item[field].trim())card.append(node("p",label+": "+item[field],"small"));}
function renderFeed(host,rows){
 const kind=host.dataset.feed;if(!Array.isArray(rows)||!rows.length)return;
 const sorted=rows.filter(item=>item&&typeof item.title==="string"&&item.title.trim());
 if(kind==="events")sorted.sort((a,b)=>(Date.parse(a.date)||Infinity)-(Date.parse(b.date)||Infinity));else if(kind==="results")sorted.sort((a,b)=>(Date.parse(b.date)||0)-(Date.parse(a.date)||0));
 const cards=[];
 for(const item of sorted){
  const card=node("article","","panel");card.append(node("h2",item.title));
  if(typeof item.description==="string")card.append(node("p",item.description));
  const image=assetPath(item.image,/\.(?:jpe?g|png|webp|avif|gif)$/i),video=assetPath(item.video,/\.(?:mp4|webm)$/i);
  if(image){const img=node("img");img.src=image;img.alt=item.title;img.loading="lazy";if(kind==="media"&&light&&typeof light.showModal==="function"){const index=mediaEntries.length;mediaEntries.push({src:image,title:item.title});const button=node("button","","media-preview");button.type="button";button.setAttribute("aria-label","Perbesar "+item.title);button.append(img);button.addEventListener("click",()=>openMedia(index));card.prepend(button);}else card.prepend(img);}
  if(video&&kind==="media"){const player=node("video");player.src=video;player.controls=true;player.preload="metadata";player.setAttribute("aria-label",item.title);card.append(player);}
  if(typeof item.number==="string")card.append(node("p",item.number,"rider-number motion-in"));
  if(typeof item.result==="string")card.append(node("p",item.result,"race-stat motion-in"));
  for(const [field,label] of [["role","Peran"],["bike","Motor"],["class","Kelas"],["season","Musim"],["location","Lokasi"]])raceMeta(card,item,field,label);
  if(isoDate(item.date)){const date=node("time",dateLabel(item.date));date.dateTime=item.date;card.append(date);if(kind==="events"){const end=Date.parse(item.date);if(end>Date.now()){const timer=node("p","","countdown");let interval;const tick=()=>{const left=Math.max(0,end-Date.now());timer.textContent=left?Math.floor(left/86400000)+" hari "+Math.floor(left%86400000/3600000)+" jam "+Math.floor(left%3600000/60000)+" menit":"Agenda dimulai";pulse(timer,"motion-tick");if(!left&&interval)clearInterval(interval);};tick();interval=setInterval(tick,60000);card.append(timer);}}}
  card.classList.add("motion-in");cards.push({card,item});
 }
 if(!cards.length)return;
 const grid=node("div","",kind==="media"?"media-grid":"feed-grid");grid.append(...cards.map(x=>x.card));host.replaceChildren(grid);
 if(kind==="results"){const controls=node("div","","result-filters");for(const [field,label] of [["season","Musim"],["class","Kelas"]]){const values=[...new Set(cards.map(x=>x.item[field]).filter(v=>typeof v==="string"&&v))].sort();if(!values.length)continue;const select=node("select");select.setAttribute("aria-label",label);select.dataset.field=field;const all=node("option","Semua "+label.toLowerCase());all.value="";select.append(all);for(const value of values){const option=node("option",value);option.value=value;select.append(option);}controls.append(select);}if(controls.children.length){const filter=()=>{for(const {card,item} of cards)card.hidden=[...controls.querySelectorAll("select")].some(s=>s.value&&item[s.dataset.field]!==s.value);};controls.addEventListener("change",filter);host.prepend(controls);}}
}
if(feeds.length){const controller=new AbortController();const timeout=setTimeout(()=>controller.abort(),10000);fetch("/data/team.json",{signal:controller.signal}).then(r=>{if(!r.ok)throw Error("data");return r.json();}).then(data=>{if(!data||typeof data!=="object"||Array.isArray(data)||feeds.some(host=>!Array.isArray(data[host.dataset.feed])))throw Error("schema");for(const host of feeds)renderFeed(host,data[host.dataset.feed]);}).catch(()=>{for(const host of feeds){const status=node("p","Data terkini tidak dapat dimuat. Coba muat ulang halaman.","small");status.setAttribute("role","status");host.append(status);}}).finally(()=>clearTimeout(timeout));}

/* Accessible motion toggle, persisted across pages; suspend continuous art offscreen. */
const motionControl=node("button","Jeda animasi","motion-control");motionControl.type="button";motionControl.setAttribute("aria-pressed","false");let paused=false;try{paused=localStorage.getItem("ckmrt-motion")==="paused";}catch{}const applyMotion=()=>{document.documentElement.classList.toggle("motion-user-paused",paused);motionControl.setAttribute("aria-pressed",String(paused));motionControl.setAttribute("aria-label",paused?"Aktifkan animasi":"Jeda animasi");motionControl.title=paused?"Aktifkan animasi":"Jeda animasi";motionControl.textContent=paused?"Aktifkan animasi":"Jeda animasi";};motionControl.addEventListener("click",()=>{paused=!paused;try{localStorage.setItem("ckmrt-motion",paused?"paused":"active");}catch{}applyMotion();});const placeMotionControl=()=>{const target=mobile.matches?nav:document.querySelector(".header-tools");target?.append(motionControl);};placeMotionControl();mobile.addEventListener("change",placeMotionControl);applyMotion();const art=document.querySelector(".hero-art");if(art&&"IntersectionObserver"in window){new IntersectionObserver(([entry])=>art.classList.toggle("motion-offscreen",!entry.isIntersecting)).observe(art);}
/* Product detail add-to-cart uses the same persisted cart and displays truthful feedback. */
const currentDetail=document.querySelector("[data-detail-add]");if(currentDetail){currentDetail.hidden=false;currentDetail.addEventListener("click",()=>{const id=currentDetail.dataset.detailAdd;if(!byId.has(id))return;const old=cart[id]||0;cart[id]=Math.min(99,old+1);save();render();pulse(currentDetail,"detail-cart-pulse");flyToCart(currentDetail);const out=document.querySelector("[data-detail-feedback]");if(out)out.textContent=old===99?"Maksimum 99 unit per produk.":byId.get(id).name+" ditambahkan ke keranjang.";});}

/* Add decorative layers without affecting layout, hit targets or accessibility. */
const fxGroups=[
 [".hero-art","hero",["red","cyan","track","radar","lamp","dots","pit","frame"]],
 [".intro","intro",["red","grid","lamp"]],
 [".race-tile","tile",["red","frame","cyan"]],
 [".product-visual","product",["lamp","cyan","dots"]],
 [".support,.partner-showcase","support",["red","lamp"]],
 ["footer","footer",["cyan"]]
];
const fxObserver="IntersectionObserver"in window?new IntersectionObserver(entries=>{for(const e of entries)e.target.classList.toggle("fx-visible",e.isIntersecting);},{threshold:0}):null;
for(const [selector,kind,parts] of fxGroups){document.querySelectorAll(selector).forEach((host,i)=>{host.classList.add("fx-host");const layer=node("span","","fx-layer fx-"+kind);layer.setAttribute("aria-hidden","true");for(const part of parts){const el=node("i","","fx-"+part);el.style.animationDelay=-(i%4)*.7+"s";layer.append(el);}host.prepend(layer);if(fxObserver)fxObserver.observe(layer);else layer.classList.add("fx-visible");});}
if("IntersectionObserver"in window){const revealFx=new IntersectionObserver(entries=>{for(const e of entries){if(e.isIntersecting){e.target.classList.add("fx-enter");revealFx.unobserve(e.target);}}},{threshold:.15});for(const [selector,cls,delay] of [["main .section > h2,main .section > .sectionhead h2","fx-heading",0],["main .section > .eyebrow,main .section > .sectionhead .eyebrow","fx-label",30],["main .section > p:not(.eyebrow)","fx-copy",70],["main .section > .actions","fx-action",100]])document.querySelectorAll(selector).forEach(el=>{el.classList.add(cls);el.style.setProperty("--fx-delay",delay+"ms");revealFx.observe(el);});}

/* Slogan marquee: local pause and offscreen suspension. */
const racingTicker=document.querySelector(".racing-marquee"),tickerToggle=document.querySelector("[data-ticker-toggle]");
if(racingTicker&&tickerToggle){tickerToggle.hidden=false;tickerToggle.addEventListener("click",()=>{const stop=racingTicker.classList.toggle("ticker-paused");tickerToggle.setAttribute("aria-pressed",String(stop));tickerToggle.setAttribute("aria-label",stop?"Lanjutkan teks berjalan":"Jeda teks berjalan");tickerToggle.firstElementChild.textContent=stop?"▶":"Ⅱ";});if("IntersectionObserver"in window)new IntersectionObserver(([entry])=>racingTicker.classList.toggle("ticker-offscreen",!entry.isIntersecting)).observe(racingTicker);}

/* Verified workshop destination and public news archive. */
const workshopUrl="https://ghs41.github.io/";
const mainNav=document.querySelector("#site-nav");if(mainNav&&!mainNav.querySelector(".workshop-nav")){const a=node("a","Bengkel GHS41 ↗","workshop-nav");a.href=workshopUrl;mainNav.append(a);}
const newsControls=document.querySelector("[data-news-controls]"),newsList=document.querySelector("[data-news-list]");
if(newsControls&&newsList){const query=newsControls.querySelector("#news-query"),category=newsControls.querySelector("#news-category");const filterNews=()=>{const q=query.value.trim().toLocaleLowerCase("id"),cat=category.value;let n=0;for(const item of newsList.querySelectorAll("[data-news-card]")){item.hidden=!(item.textContent.toLocaleLowerCase("id").includes(q)&&(!cat||item.dataset.category===cat));if(!item.hidden)n++;}newsControls.querySelector("[data-news-count]").textContent=n+" berita ditemukan.";document.querySelector("[data-news-empty]").hidden=n!==0;};newsControls.hidden=false;query.addEventListener("input",filterNews);category.addEventListener("change",filterNews);filterNews();if(location.hash){try{const id=decodeURIComponent(location.hash.slice(1));document.getElementById(id)?.scrollIntoView();}catch{}}}

/* Keep the floating scroll control off the hero on small screens. */
const backTop=document.querySelector(".back-top");if(backTop){const syncTop=()=>{backTop.hidden=scrollY<Math.max(650,innerHeight);};addEventListener("scroll",syncTop,{passive:true});addEventListener("resize",syncTop,{passive:true});syncTop();}

/* Cart travel feedback and subtle pointer parallax. Keep interaction optional. */
function flyToCart(source){if(!source||matchMedia("(prefers-reduced-motion: reduce)").matches||document.documentElement.classList.contains("motion-user-paused"))return;const target=document.querySelector("[data-header-cart]");if(!target)return;const a=source.getBoundingClientRect(),b=target.getBoundingClientRect();const el=node("span","+1","cart-flight");el.setAttribute("aria-hidden","true");for(const [k,v] of [["from-x",a.x+a.width/2-17],["from-y",a.y+a.height/2-17],["to-x",b.x+b.width/2-17],["to-y",b.y+b.height/2-17]])el.style.setProperty("--"+k,v+"px");document.body.append(el);el.addEventListener("animationend",()=>el.remove(),{once:true});setTimeout(()=>el.remove(),700);}
if(!motion.matches&&!document.documentElement.classList.contains("motion-user-paused"))document.querySelector("main")?.classList.add("route-enter");
if(art&&matchMedia("(pointer:fine)").matches){let pending=false,x=0,y=0;const reset=()=>{art.style.removeProperty("--parallax-x");art.style.removeProperty("--parallax-y");};art.addEventListener("pointermove",event=>{if(motion.matches||document.documentElement.classList.contains("motion-user-paused")){reset();return;}const r=art.getBoundingClientRect();x=((event.clientX-r.left)/r.width-.5)*12;y=((event.clientY-r.top)/r.height-.5)*8;if(!pending){pending=true;requestAnimationFrame(()=>{art.style.setProperty("--parallax-x",x+"px");art.style.setProperty("--parallax-y",y+"px");pending=false;});}});art.addEventListener("pointerleave",reset);}




/* Racing news: stable snapshot, validated records and explicit source health. */
(()=>{const root=document.querySelector("[data-racing-feed]");if(!root)return;
 const by=s=>root.querySelector(s),grid=by("[data-race-grid]"),status=by("[data-race-status]"),q=by("[data-race-query]"),cat=by("[data-race-category]"),more=by("[data-race-more]");
 const home=root.dataset.racingFeed==="home";let items=[],limit=home?3:18,stamp=0,loaded=false;
 const categories=new Set(["Drag Bike","Road Race","MotoGP","WorldSBK","Asia Road Racing","Motocross","Enduro & Rally","Balap lainnya"]);
 const fmt=s=>s&&Number.isFinite(Date.parse(s))?new Intl.DateTimeFormat("id-ID",{dateStyle:"medium",timeStyle:"short",timeZone:"Asia/Jakarta"}).format(new Date(s)):"";
 const norm=s=>s.normalize("NFKC").toLocaleLowerCase("id").replace(/[^\p{L}\p{N}]+/gu,"");
 const safe=a=>{try{const u=new URL(a.url);return a&&typeof a.title==="string"&&a.title.trim()&&typeof a.source==="string"&&a.source.trim()&&categories.has(a.category)&&["published","indexed"].includes(a.date_kind)&&u.protocol==="https:"&&!u.username&&!u.password&&Number.isFinite(Date.parse(a.date))&&Date.parse(a.date)<=Date.now()+600000&&Date.parse(a.date)>=Date.now()-21*86400000}catch{return false}};
 if(cat){const requested=new URLSearchParams(location.search).get("kategori");if(categories.has(requested))cat.value=requested;}
 function render(){const term=(q?.value||"").toLocaleLowerCase("id").trim(),category=cat?.value||"";const filtered=items.filter(a=>(!category||a.category===category)&&(!term||[a.title,a.source,a.category].join(" ").toLocaleLowerCase("id").includes(term)));const focused=grid.contains(document.activeElement)?document.activeElement.closest("a")?.href:null;const fragment=document.createDocumentFragment();
 for(const a of filtered.slice(0,limit)){const article=document.createElement("article");article.className="race-feed-card";const label=document.createElement("p");label.className="eyebrow";label.textContent=a.category;const h=document.createElement("h3"),link=document.createElement("a");link.href=a.url;link.target="_blank";link.rel="noopener noreferrer";link.textContent=a.title+" ↗";h.append(link);const info=document.createElement("p");info.className="small";info.append(document.createTextNode(a.source+" · "));const time=document.createElement("time");time.dateTime=a.date;time.textContent=fmt(a.date)+" WIB"+(a.date_kind==="indexed"?" (terindeks)":"");info.append(time);article.append(label,h,info);fragment.append(article)}
 grid.replaceChildren(fragment);if(focused){const replacement=[...grid.querySelectorAll("a")].find(link=>link.href===focused);if(replacement)replacement.focus({preventScroll:true});else(q||cat||root.querySelector("a"))?.focus({preventScroll:true});}if(more)more.hidden=filtered.length<=limit;by("[data-race-empty]").hidden=filtered.length!==0;}
 function accept(data){const t=Date.parse(data?.updated_at);if(!Number.isFinite(t)||t<=stamp||t>Date.now()+600000||!Array.isArray(data.items))return false;const titles=new Set(),urls=new Set();const clean=data.items.filter(safe).sort((a,b)=>Date.parse(b.date)-Date.parse(a.date)).filter(a=>{const k=norm(a.title);if(!k||titles.has(k)||urls.has(a.url))return false;titles.add(k);urls.add(a.url);return true;});if(!clean.length)return false;stamp=t;items=clean;loaded=true;const stale=Date.now()-stamp>7200000,partial=Array.isArray(data.source_errors)&&data.source_errors.length;status.textContent=(stale?"Arsip sementara · ":"Diperbarui ")+fmt(data.updated_at)+" WIB · "+items.length+" berita"+(partial?" · Sebagian sumber tidak tersedia":"")+" · Judul dan tautan media sumber.";render();return true;}
 async function read(url){const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),7000);try{const r=await fetch(url,{cache:"no-cache",signal:controller.signal});if(r.ok)accept(await r.json())}catch{}finally{clearTimeout(timer)}}
 q?.addEventListener("input",()=>{limit=18;render()});cat?.addEventListener("change",()=>{limit=18;render()});more?.addEventListener("click",()=>{limit+=18;render()});
 (async()=>{await Promise.all([read("/data/racing-news.json"),read("https://raw.githubusercontent.com/CIPTAKARYAMANDIRIRACINGTEAM/ciptakaryamandiriracingteam.github.io/main/data/racing-news.json")]);if(!loaded){status.textContent="Feed tidak tersedia sementara. Buka halaman berita atau pencarian media.";render()}})();
})();
