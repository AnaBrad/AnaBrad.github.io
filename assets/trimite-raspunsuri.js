/* Trimite răspunsurile — butonul comun pentru exercițiile pentru adolescenți.
   Textul nu trece prin niciun server: pe telefon se deschide meniul de trimitere
   (WhatsApp, Classroom, email), altfel textul se copiază. */
(function () {
  function toast(msg) {
    let t = document.getElementById('tr-toast');
    if (!t) {
      t = document.createElement('div'); t.id = 'tr-toast';
      t.setAttribute('role', 'status');
      t.style.cssText = 'position:fixed;left:50%;bottom:24px;transform:translateX(-50%);max-width:86vw;background:#2E2A28;color:#fff;padding:12px 18px;border-radius:14px;font:500 15px/1.4 "Instrument Sans",system-ui,sans-serif;z-index:9999;box-shadow:0 8px 24px rgba(0,0,0,.2);opacity:0;transition:opacity .2s;text-align:center';
      document.body.appendChild(t);
    }
    t.textContent = msg; t.style.opacity = '1';
    clearTimeout(t._h); t._h = setTimeout(() => { t.style.opacity = '0'; }, 3600);
  }
  function textFromNode(node) {
    const c = node.cloneNode(true);
    c.querySelectorAll('svg,canvas,script,style,button,.pdf-hide,[aria-hidden="true"]').forEach(e => e.remove());
    c.querySelectorAll('input,textarea,select').forEach(e => {
      const v = (e.value || '').trim(); const s = document.createElement('div'); s.textContent = v; e.replaceWith(s);
    });
    const box = document.createElement('div');
    box.style.cssText = 'position:fixed;left:-10000px;top:0;width:700px;white-space:normal';
    box.appendChild(c); document.body.appendChild(box);
    const txt = box.innerText; box.remove();
    return txt.split('\n').map(l => l.replace(/\s+$/, '')).filter(l => !/^\s*©/.test(l)).join('\n').replace(/\n{3,}/g, '\n\n').trim();
  }
  async function copy(text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (e) {
      const ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(ta); ta.select();
      let ok = false; try { ok = document.execCommand('copy'); } catch (e2) {} ta.remove(); return ok;
    }
  }
  async function send(opts) {
    let text = '';
    try { text = (opts.getText() || '').trim(); } catch (e) { text = ''; }
    if (!text || (opts.minLength && text.length < opts.minLength)) { toast(opts.emptyMsg || 'Completează exercițiul înainte să trimiți răspunsurile.'); return; }
    text = (opts.title ? opts.title + '\n\n' : '') + text + '\n\n—\nExercițiu: ' + location.host + location.pathname;
    if (navigator.share) {
      try { await navigator.share({ title: opts.title || document.title, text }); if (opts.onDone) opts.onDone(); return; }
      catch (e) { if (e && e.name === 'AbortError') return; }
    }
    if (await copy(text)) { toast('Am copiat răspunsurile. Le poți lipi în Classroom, pe WhatsApp sau într-un email.'); if (opts.onDone) opts.onDone(); }
    else toast('Nu am putut copia automat. Selectează textul și copiază-l manual.');
  }
  window.TrimiteRaspunsuri = { send, textFromNode, toast };
})();
