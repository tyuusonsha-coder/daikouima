/* 代行なう / 代行NOW  BGM
   - 画面に最初に触れたときに流れ始める（ブラウザの決まりで、触れる前は流せない）
   - 小さな♪ボタンで止める／流す。止めた人には次から自動で流さない
   - 曲はオリジナル（bgm/yoru-no-nagi.mp3、自作のため著作権の心配なし）
   使い方: <script src="/bgm.js" data-bottom="calc(64px + env(safe-area-inset-bottom))" defer></script> */
(function () {
  if (window.__dnudBgm) return;
  window.__dnudBgm = true;

  var me = document.currentScript;
  var SRC = "/bgm/yoru-no-nagi.mp3";
  var LOOP = 96;            // 曲の長さ（秒）。継ぎ目なくループする
  var VOL = 0.22;           // 控えめな音量
  var KEY = "dnud-bgm-off"; // 止めた人の記録
  var bottom = (me && me.getAttribute("data-bottom")) || "calc(16px + env(safe-area-inset-bottom))";

  var off = false;
  try { off = localStorage.getItem(KEY) === "1"; } catch (e) {}

  var AC = window.AudioContext || window.webkitAudioContext;
  var ctx = null, gain = null, src = null, buf = null, loading = null;
  var el = null;            // Web Audio が使えないとき用
  var playing = false;

  /* ---------- ボタン ---------- */
  var css = document.createElement("style");
  css.textContent =
    ".bgm-btn{position:fixed;left:12px;z-index:9998;width:38px;height:38px;border-radius:50%;" +
    "display:flex;align-items:center;justify-content:center;padding:0;cursor:pointer;" +
    "background:rgba(14,22,34,.72);border:1px solid rgba(255,255,255,.16);color:#e9d8b0;" +
    "font:700 16px/1 -apple-system,BlinkMacSystemFont,sans-serif;backdrop-filter:blur(8px);" +
    "-webkit-backdrop-filter:blur(8px);box-shadow:0 4px 14px rgba(0,0,0,.35);opacity:.8;" +
    "-webkit-tap-highlight-color:transparent}" +
    ".bgm-btn:active{transform:scale(.94)}" +
    ".bgm-btn.off{color:#8a94a6}" +
    ".bgm-btn.off::after{content:'';position:absolute;width:22px;height:2px;background:#8a94a6;transform:rotate(-45deg);border-radius:1px}" +
    ".bgm-btn.on .bgm-n{animation:bgmpulse 2.8s ease-in-out infinite}" +
    "@keyframes bgmpulse{0%,100%{opacity:1}50%{opacity:.45}}";
  document.head.appendChild(css);

  var btn = document.createElement("button");
  btn.type = "button";
  btn.className = "bgm-btn off";
  btn.style.bottom = bottom;
  btn.innerHTML = '<span class="bgm-n" aria-hidden="true">♪</span>';
  function label() {
    btn.className = "bgm-btn " + (playing ? "on" : "off");
    btn.setAttribute("aria-label", playing ? "BGMを止める" : "BGMを流す");
    btn.title = playing ? "BGMを止める" : "BGMを流す";
  }
  label();

  /* ---------- 再生 ---------- */
  function unlockSession() {
    // iPhoneのマナーモードでも鳴らす（対応するSafariのみ）
    try { if (navigator.audioSession) navigator.audioSession.type = "playback"; } catch (e) {}
  }

  function load() {
    if (loading) return loading;
    loading = fetch(SRC).then(function (r) { return r.arrayBuffer(); }).then(function (ab) {
      return new Promise(function (ok, ng) { ctx.decodeAudioData(ab, ok, ng); });
    }).then(function (b) { buf = b; return b; });
    loading.catch(function () { loading = null; });
    return loading;
  }

  function startBuffer() {
    if (!playing || !buf || src) return;
    src = ctx.createBufferSource();
    src.buffer = buf;
    src.loop = true;
    // mp3の頭と終わりの無音を飛ばして、継ぎ目なくつなぐ
    var pad = buf.duration - LOOP;
    if (pad > 0.02) { src.loopStart = 0.02506; src.loopEnd = 0.02506 + LOOP; }
    else { src.loopStart = 0; src.loopEnd = Math.min(LOOP, buf.duration); }
    src.connect(gain);
    var now = ctx.currentTime;
    gain.gain.cancelScheduledValues(now);
    gain.gain.setValueAtTime(0, now);
    gain.gain.linearRampToValueAtTime(VOL, now + 3);   // ふわっと入る
    src.start(0, src.loopStart);
  }

  function play() {
    playing = true;
    label();
    unlockSession();
    if (AC) {
      if (!ctx) {
        ctx = new AC();
        gain = ctx.createGain();
        gain.gain.value = 0;
        gain.connect(ctx.destination);
      }
      if (ctx.state === "suspended") ctx.resume();
      if (buf) startBuffer();
      else load().then(startBuffer, function () { playing = false; label(); });
    } else {
      if (!el) { el = new Audio(SRC); el.loop = true; el.volume = VOL; }
      var p = el.play();
      if (p && p.catch) p.catch(function () { playing = false; label(); });
    }
  }

  function stop() {
    playing = false;
    label();
    if (ctx && src) {
      var s = src; src = null;
      var now = ctx.currentTime;
      gain.gain.cancelScheduledValues(now);
      gain.gain.setValueAtTime(gain.gain.value, now);
      gain.gain.linearRampToValueAtTime(0, now + 0.6);
      setTimeout(function () { try { s.stop(); } catch (e) {} }, 700);
    }
    if (el) el.pause();
  }

  btn.addEventListener("click", function (e) {
    e.stopPropagation();
    if (playing) {
      stop();
      off = true;
      try { localStorage.setItem(KEY, "1"); } catch (er) {}
    } else {
      off = false;
      try { localStorage.removeItem(KEY); } catch (er) {}
      play();
    }
  });

  /* ---------- 最初に触れたときに流す ---------- */
  // タップ・クリック・キー操作（地図をなぞるだけでは流れないブラウザもあるので、鳴るまで待ち続ける）
  var evs = ["pointerup", "touchend", "click", "keydown"];
  function done() { evs.forEach(function (n) { window.removeEventListener(n, first, true); }); }
  function first(e) {
    if (e && e.target && btn.contains(e.target)) return;   // ボタン自体はクリック側で処理
    if (off) { done(); return; }
    if (!playing) play();
    if (ctx) {
      var r = ctx.resume();
      if (r && r.then) r.then(function () { if (ctx.state === "running") done(); });
    } else if (el && !el.paused) done();
  }
  evs.forEach(function (n) { window.addEventListener(n, first, true); });

  /* ---------- 画面を離れたら休む ---------- */
  document.addEventListener("visibilitychange", function () {
    if (!ctx) { if (el && document.hidden) el.pause(); else if (el && playing) el.play().catch(function () {}); return; }
    if (document.hidden) ctx.suspend();
    else if (playing) ctx.resume();
  });

  function mount() { document.body.appendChild(btn); }
  if (document.body) mount(); else document.addEventListener("DOMContentLoaded", mount);
})();
