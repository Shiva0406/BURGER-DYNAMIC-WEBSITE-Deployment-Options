const login=document.querySelector("#login-form"),register=document.querySelector("#register-form"),message=document.querySelector("#message");
async function send(form,path){
 message.textContent="";const body=Object.fromEntries(new FormData(form).entries());
 try{const r=await fetch("/api/"+path,{method:"POST",headers:{"Content-Type":"application/json"},credentials:"same-origin",body:JSON.stringify(body)});const data=await r.json();if(!r.ok)throw Error(data.error||"Request failed");location.href="/"}
 catch(e){message.textContent=e.message}
}
login?.addEventListener("submit",e=>{e.preventDefault();send(login,"login")});
register?.addEventListener("submit",e=>{e.preventDefault();send(register,"register")});
