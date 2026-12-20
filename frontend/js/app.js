const grid=document.querySelector("#menu-grid"),toast=document.querySelector("#toast");
document.querySelector("#year").textContent=new Date().getFullYear();
function cartRead(){try{return JSON.parse(localStorage.getItem("burgerCart")||"[]")}catch{return []}}
function cartSave(c){localStorage.setItem("burgerCart",JSON.stringify(c))}
function notify(s){toast.textContent=s;toast.classList.add("show");setTimeout(()=>toast.classList.remove("show"),2500)}
async function loadMenu(){
 try{
  const r=await fetch("/api/menu");if(!r.ok)throw Error("Menu request failed");const data=await r.json();grid.innerHTML="";
  data.items.forEach(item=>{
   const card=document.createElement("article");card.className="menu-card";
   const art=document.createElement("div");art.className="food";art.textContent=item.emoji;
   const title=document.createElement("h3");title.textContent=item.name;
   const desc=document.createElement("p");desc.textContent=item.description;
   const bottom=document.createElement("div");bottom.className="card-bottom";
   const price=document.createElement("span");price.className="price";price.textContent="₹"+item.price.toFixed(2);
   const btn=document.createElement("button");btn.className="button small";btn.textContent="Add to cart";
   btn.onclick=()=>{const c=cartRead(),found=c.find(x=>x.menu_item_id===item.id);if(found)found.quantity++;else c.push({menu_item_id:item.id,quantity:1,name:item.name});cartSave(c);notify(item.name+" added to cart")};
   bottom.append(price,btn);card.append(art,title,desc,bottom);grid.append(card);
  });
 }catch(e){grid.textContent="Menu is temporarily unavailable. Please refresh.";console.error(e)}
}
loadMenu();
