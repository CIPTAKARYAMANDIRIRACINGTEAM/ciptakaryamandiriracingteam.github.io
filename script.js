"use strict";
const products=[{"id":"power-x","name":"POWER X","price":750000,"num":"01"},{"id":"smart-x","name":"SMART X","price":null,"num":"02"},{"id":"wire-x","name":"WIRE X","price":350000,"num":"03"},{"id":"coil-x","name":"COIL X / COIL WIRE X","price":50000,"num":"04"}];
const byId=new Map(products.map(p=>[p.id,p]));
const numberFormat=new Intl.NumberFormat("id-ID");
const price=n=>"Rp"+numberFormat.format(n);
const wa="https://wa.me/6281374347075";
const key="ckmrt-cart-v1";
const sanitize=raw=>Object.fromEntries(Object.entries(raw&&typeof raw==="object"&&!Array.isArray(raw)?raw:{}).filter(([id,n])=>byId.has(id)&&Number.isInteger(n)&&n>=1&&n<=99));
let cart={};
try{cart=sanitize(JSON.parse(localStorage.getItem(key)||"{}"));}catch{}
const count=()=>Object.values(cart).reduce((sum,n)=>sum+n,0);
const save=()=>{try{localStorage.setItem(key,JSON.stringify(cart));}catch{}};
const updateCount=()=>document.querySelectorAll("[data-cart-count]").forEach(el=>{el.hidden=!count();el.textContent=count()?"("+count()+")":"";});
const cartUi=document.querySelector("[data-cart-ui]");
const cartBox=document.querySelector("[data-cart]");
const total=document.querySelector("[data-total]");
const checkout=document.querySelector("[data-checkout]");
const clear=document.querySelector("[data-clear]");
const feedback=document.querySelector("[data-feedback]");
const node=(tag,text,cls)=>{const el=document.createElement(tag);if(text)el.textContent=text;if(cls)el.className=cls;return el;};
function render(){
 updateCount();
 if(!cartUi)return;
 cartBox.replaceChildren();
 if(!count())cartBox.append(node("p","Keranjang kosong. Tambahkan produk dari katalog."));
 for(const [id,qty] of Object.entries(cart)){
  const product=byId.get(id), row=node("div","","cart-row");
  row.append(node("strong",product.name));
  const input=node("input");input.type="number";input.min="1";input.max="99";input.step="1";input.value=qty;input.setAttribute("aria-label","Jumlah "+product.name);
  input.addEventListener("change",()=>{const n=Number(input.value);if(Number.isInteger(n)&&n>=1&&n<=99){cart[id]=n;save();render();const next=Array.from(cartBox.querySelectorAll("input")).find(el=>el.getAttribute("aria-label")==="Jumlah "+product.name);if(next)next.focus();}else{input.value=cart[id];}});row.append(input);
  const remove=node("button","Hapus","cart-remove");remove.type="button";remove.setAttribute("aria-label","Hapus "+product.name);remove.addEventListener("click",()=>{delete cart[id];save();render();if(clear&&!clear.disabled)clear.focus();else checkout.closest("form").querySelector("input").focus();});row.append(remove);cartBox.append(row);
 }
 const known=Object.entries(cart).reduce((sum,[id,n])=>sum+(byId.get(id).price||0)*n,0);
 const unknown=Object.keys(cart).some(id=>byId.get(id).price===null);
 total.textContent=count()?(known?"Subtotal referensi mulai "+price(known)+(unknown?" + produk by request":""):"Harga berdasarkan konfirmasi")+". Belum termasuk biaya lain.":"";
 checkout.disabled=!count();clear.disabled=!count();
}
document.querySelectorAll("[data-year]").forEach(el=>el.textContent=new Date().getFullYear());
document.querySelectorAll("[data-add]").forEach(btn=>{btn.hidden=false;btn.addEventListener("click",()=>{const id=btn.dataset.add;if(!byId.has(id))return;const old=cart[id]||0;cart[id]=Math.min(99,old+1);save();render();if(feedback)feedback.textContent=old===99?"Maksimum 99 unit per produk.":byId.get(id).name+" ditambahkan ke keranjang.";});});
if(cartUi){cartUi.hidden=false;clear.addEventListener("click",()=>{cart={};save();render();document.querySelector("[data-add]")?.focus();});document.querySelector("[data-order]").addEventListener("submit",event=>{event.preventDefault();if(!count()||!event.currentTarget.reportValidity())return;const d=new FormData(event.currentTarget);const rows=Object.entries(cart).map(([id,n])=>"- "+byId.get(id).name+" x "+n);const message=["Halo CKMRT, saya ingin mengajukan pesanan:","Nama: "+d.get("customer"),"Motor: "+d.get("motor"),...rows,"Catatan: "+(d.get("note")||"-"),"Mohon konfirmasi stok, kompatibilitas, harga akhir dan pengiriman."].join("\n");window.location.assign(wa+"?text="+encodeURIComponent(message));});}
const search=document.querySelector("[data-search]");
if(search){search.hidden=false;const input=search.querySelector("input"),items=[...document.querySelectorAll("[data-products] .card")];const filter=()=>{const q=input.value.trim().toLocaleLowerCase("id");let n=0;for(const item of items){item.hidden=!item.textContent.toLocaleLowerCase("id").includes(q);if(!item.hidden)n++;}search.querySelector("[data-count]").textContent=n+" produk ditemukan.";};input.addEventListener("input",filter);filter();}
const contact=document.querySelector("[data-contact]");
if(contact){contact.hidden=false;contact.addEventListener("submit",event=>{event.preventDefault();if(!contact.reportValidity())return;const d=new FormData(contact);const message=["Halo CKMRT,","Nama: "+d.get("nama"),"Keperluan: "+d.get("topik"),"Pesan: "+d.get("pesan")].join("\n");window.location.assign(wa+"?text="+encodeURIComponent(message));});}
window.addEventListener("storage",event=>{if(event.key!==key&&event.key!==null)return;try{cart=sanitize(JSON.parse(event.newValue||"{}"));}catch{cart={};}render();});
render();
