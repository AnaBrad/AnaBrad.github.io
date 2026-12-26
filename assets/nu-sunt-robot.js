// Bifa simplă „Nu sunt robot” din formularele „Vrei harta ta pe email?”. Fără imagini, fără servicii externe.
(function(){
  var box=document.getElementById("harta-email"); if(!box)return;
  var css=document.createElement("style");
  css.textContent=".nsr{clear:both;float:left;width:100%;box-sizing:border-box;margin:0 0 14px;text-align:left;font:400 14px/1.5 'Instrument Sans',system-ui,sans-serif;color:#564b52}"+
    ".nsr label{display:flex;align-items:center;gap:10px;min-height:44px;cursor:pointer}"+
    ".nsr input{width:18px;height:18px;margin:0;flex:none;accent-color:#7A4E63}"+
    ".nsr p{margin:2px 0 0;color:#9b2c2c;font:600 14px/1.4 'Instrument Sans',system-ui,sans-serif}";
  document.head.appendChild(css);
  function add(){
    var s=box.querySelector("form .ml-form-embedSubmit"); if(!s||box.querySelector(".nsr"))return;
    var d=document.createElement("div"); d.className="nsr";
    d.innerHTML='<label><input type="checkbox" id="nsrCheck" aria-describedby="nsrMsg"><span>Nu sunt robot</span></label><p id="nsrMsg" role="alert" hidden>Bifează „Nu sunt robot”, ca să-ți pot trimite harta.</p>';
    s.parentNode.insertBefore(d,s);
    d.querySelector("input").addEventListener("change",function(){if(this.checked)d.querySelector("p").hidden=true;});
  }
  function stop(e){
    var c=box.querySelector("#nsrCheck"); if(!c||c.checked)return;
    e.preventDefault();e.stopImmediatePropagation();box.querySelector("#nsrMsg").hidden=false;c.focus();
  }
  box.addEventListener("click",function(e){if(e.target.closest('button[type="submit"]'))stop(e);},true);
  box.addEventListener("submit",stop,true);
  new MutationObserver(add).observe(box,{childList:true,subtree:true}); add();
})();
