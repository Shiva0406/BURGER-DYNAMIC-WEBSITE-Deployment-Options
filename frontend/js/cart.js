const list=document.querySelector("#cart-list"),message=document.querySelector("#cart-message"),checkout=document.querySelector("#checkout");
function read(){try{return JSON.parse(localStorage.getItem("burgerCart")||"[]")}catch{return []}}
function save(c){localStorage.setItem("burgerCart",JSON.stringify(c))}
function render(){const c=read();list.innerHTML="";checkout.disabled=!c.length;if(!c.length){list.textContent="Your cart is empty.";return}
 c.forEach((x,i)=>{const row=document.createElement("div");row.className="order-card";const label=document.createElement("strong");label.textContent=x.name+" × "+x.quantity;const remove=document.createElement("button");remove.className="button small";remove.textContent="Remove";remove.onclick=()=>{const next=read();next.splice(i,1);save(next);render()};row.append(label,remove);list.append(row)})
}
checkout.onclick=async()=>{message.textContent="";try{const r=await fetch("/api/orders",{method:"POST",headers:{"Content-Type":"application/json"},credentials:"same-origin",body:JSON.stringify({items:read().map(x=>({menu_item_id:x.menu_item_id,quantity:x.quantity}))})});const d=await r.json();if(r.status===401){location.href="/login.html";return}if(!r.ok)throw Error(d.error||"Order failed");save([]);render();message.textContent="Order #"+d.order_id+" placed. Total ₹"+d.total.toFixed(2)}catch(e){message.textContent=e.message}};
render();
