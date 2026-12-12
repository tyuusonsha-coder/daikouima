/* 依頼（orders）を、暗証番号・業者ログインを確かめる関数を通して読み書きするための共通部品。
   依頼の表は外から直接読めないようにしてあり、業者・中さんの画面はここを通して使う。
   暗証番号はこの端末にだけ覚えておき、違っていればもう一度たずねる。 */
(function(){
  var RPC = "https://kjfmcpwstubgezebmstt.supabase.co/rest/v1/rpc/";
  var SK = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImtqZm1jcHdzdHViZ2V6ZWJtc3R0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3Nzg1ODU3MTksImV4cCI6MjA5NDE2MTcxOX0.GF5QPVI4AUCfIqdmApplwOAEDBoESZTfadi-hbOb7Gs";
  var HH = {"apikey":SK, "Authorization":"Bearer "+SK, "Content-Type":"application/json"};
  function get(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
  function put(k,v){ try{ localStorage.setItem(k,v); }catch(e){} }
  function del(k){ try{ localStorage.removeItem(k); }catch(e){} }

  async function rpc(name, args){
    var r = await fetch(RPC + name, {method:"POST", headers:HH, body:JSON.stringify(args || {})});
    var t = await r.text(), d = null;
    try { d = t ? JSON.parse(t) : null; } catch(e) {}
    if (!r.ok){
      var m = (d && (d.message || d.hint)) || ("HTTP " + r.status);
      var err = new Error(m); err.badKey = (m.indexOf("暗証番号が違います") >= 0);
      throw err;
    }
    return d;
  }

  var mem = {}, pending = {};
  function ask(slot, label, check){
    if (mem[slot]) return Promise.resolve(mem[slot]);
    if (pending[slot]) return pending[slot];
    pending[slot] = (async function(){
      var k = get("ordkey_" + slot), first = true;
      while (true){
        if (!k){
          k = prompt((first ? "" : "暗証番号が違います。\n") + label);
          if (k === null){ pending[slot] = null; return null; }
          k = k.trim(); first = false;
          if (!k) continue;
        }
        var ok = false;
        try { ok = await check(k); } catch(e) { pending[slot] = null; throw e; }
        if (ok){ mem[slot] = k; put("ordkey_" + slot, k); pending[slot] = null; return k; }
        del("ordkey_" + slot); k = null; first = false;
      }
    })();
    return pending[slot];
  }

  window.OrdKey = {
    rpc: rpc,
    company: function(cid){
      return ask("c_" + cid, "依頼を見るための暗証番号を入れてください",
        function(k){ return rpc("check_company_key", {p_company:cid, p_key:k}); });
    },
    admin: function(){
      return ask("admin", "暗証番号を入れてください",
        function(k){ return rpc("check_admin_key", {p_key:k}); });
    },
    forget: function(slotOrCid){
      var s = (slotOrCid === "admin") ? "admin" : ("c_" + slotOrCid);
      delete mem[s]; del("ordkey_" + s);
    },
    /* 今のログイン（業者の登録電話番号など）をそのまま使う。端末には新しく保存しない */
    use: function(cid, cred){ if (cred) mem["c_" + cid] = cred; }
  };
})();
