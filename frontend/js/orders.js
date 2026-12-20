async function load(){
 const target=document.querySelector("#orders-list");
 try{const r=await fetch("/api/orders",{credentials:"same-origin"});if(r.status===401){location.href="/login.html";return}const d=await r.json();if(!r.ok)throw Error(d.error||"Could not load orders");if(!d.orders.length){target.textContent="No orders yet. Head home and choose a burger!";return}
 target.innerHTML="";d.orders.forEach(o=>{const card=document.createElement("article");card.className="order-card";const h=document.createElement("h3");h.textContent="Order #"+o.id;const p=document.createElement("p");p.textContent="Total ₹"+o.total.toFixed(2)+" · "+o.status;card.append(h,p);target.append(card)})
 }catch(e){target.textContent=e.message}
}
load();
