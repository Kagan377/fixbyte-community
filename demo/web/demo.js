"use strict";
const $ = id => document.getElementById(id);
let records = [];
const el = (tag, text, cls) => {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
};
async function api(path, payload) {
  const options = {credentials:"same-origin"};
  if (payload !== undefined) {
    options.method="POST";
    options.headers={"Content-Type":"application/json","X-FixByte-Demo":"1"};
    options.body=JSON.stringify(payload);
  }
  const res=await fetch(path,options);
  const data=await res.json();
  if (!res.ok) {const err=new Error(typeof data.detail==="string"?data.detail:"İşlem tamamlanamadı.");err.status=res.status;throw err;}
  return data;
}
function say(text){$("message").textContent=text;}
function money(n){return new Intl.NumberFormat("tr-TR",{style:"currency",currency:"TRY",maximumFractionDigits:0}).format(n);}
function bar(n){const p=el("progress",undefined,"progress");p.max=100;p.value=n;p.setAttribute("aria-label","Servis ilerlemesi");return p;}
function render(data){
  records=data.orders;
  $("welcome").hidden=true;$("panel").hidden=false;
  const stats=$("stats");stats.replaceChildren();
  for(const [name,count] of [["Toplam",records.length],["Aktif",records.filter(o=>o.status_group==="active").length],["Bekleyen",records.filter(o=>o.status_group==="waiting").length],["Teslime hazır",records.filter(o=>o.status_group==="ready").length],["Teslim edildi",records.filter(o=>o.status_group==="done").length]]){
    const cell=el("div",undefined,"stat");cell.append(el("strong",String(count)),el("span",name,"muted"));stats.append(cell);
  }
  showOrders();
}
function showOrders(){
  const host=$("orders");host.replaceChildren();
  const selected=$("filter").value;
  for (const order of records.filter(o=>!selected||o.status_group===selected)){
    const card=el("article",undefined,"order"),body=el("div"),side=el("div");
    body.append(el("div",order.id+" · "+order.customer,"muted small"),el("h3",order.device),el("p",order.issue,"muted"),el("span",order.status_label,"tag"));
    if(order.progress!==null)body.append(bar(order.progress));
    const actions=el("div",undefined,"actions");
    if(order.transitions.length){
      const select=el("select",undefined,"status");
      select.setAttribute("aria-label","Yeni servis durumu");
      const placeholder=el("option","Durumu değiştir");placeholder.value="";select.append(placeholder);
      for(const s of order.transitions){const option=el("option",s);option.value=s;select.append(option);}
      const update=el("button","Güncelle");
      update.onclick=async()=>{
        if(!select.value)return;
        update.disabled=true;say("Kaydediliyor…");
        try{render(await api("/api/demo/orders/"+encodeURIComponent(order.id)+"/status",{status:select.value,version:order.status_version}));say("Servis durumu güncellendi.");}
        catch(e){say(e.message);update.disabled=false;}
      };
      actions.append(select,update);
    }
    const track=el("a","Müşteri takibi ↗");track.href="/takip/"+encodeURIComponent(order.code);track.target="_blank";track.rel="noopener noreferrer";actions.append(track);
    const qr=el("button","QR kodu");qr.onclick=()=>{const existing=body.querySelector("img.qr");if(existing){existing.remove();return;}const image=el("img",undefined,"qr");image.alt="Örnek müşteri takip QR kodu";image.src="/api/demo/track/"+encodeURIComponent(order.code)+"/qr";body.append(image);};actions.append(qr);
    body.append(actions);side.append(el("strong",money(order.price)),el("p","Örnek tutar","muted small"));card.append(body,side);host.append(card);
  }
  if(!host.childElementCount)host.append(el("p","Bu grupta kayıt yok.","muted"));
}
async function track(){
  $("welcome").hidden=true;$("tracking").hidden=false;
  const code=location.pathname.split("/").pop();
  try{
    const d=await api("/api/demo/track/"+encodeURIComponent(code));
    const card=el("article",undefined,"trackbox");
    card.append(el("div",d.id,"muted"),el("h1",d.device),el("p",d.status_label,"tag"));
    if(d.progress!==null)card.append(bar(d.progress),el("p",d.progress+"%","muted"));
    const print=el("button","Takip özetini yazdır / PDF");print.onclick=()=>window.print();
    card.append(el("p","Bu kayıt yalnızca örnek demo verisidir.","muted small"),print);$("track-card").replaceChildren(card);
  }catch(e){$("track-card").replaceChildren(el("p",e.message));}
}
$("filter").onchange=showOrders;
$("start").onclick=async()=>{
  $("start").disabled=true;say("Demo hazırlanıyor…");
  try{render(await api("/api/demo/start",{}));say("");}catch(e){say(e.message);$("start").disabled=false;}
};
if(location.pathname.startsWith("/takip/"))track();
else api("/api/demo").then(render).catch(e=>{if(e.status!==401)say(e.message);});
