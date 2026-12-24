{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const tg = n => n.toLocaleString("ru-RU").replace(/\s/g, "\u00a0") + "\u00a0₸";
const wa = t => `https://wa.me/${CLINIC.whatsapp}?text=${encodeURIComponent(t)}`, tel = "tel:" + CLINIC.phone.replace(/[^+\d]/g, "");
const svc = id => SERVICES.find(s => s.id === id);
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const here = document.body.dataset.page, HI = "Здравствуйте! Хочу записаться на приём.";
document.title = document.title.replace("Клиника", CLINIC.name);
const waI = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.800" stroke-linejoin="round" aria-hidden="true"><path d="M3.500 20.500l1.300-4.300A8.600 8.600 0 1 1 8 19.300z"/><path d="M9 8.500c-.3 3.200 3 6.600 6.300 6.500l.9-1.700-2-1.200-1 .9c-1-.4-1.900-1.300-2.300-2.300l.9-1-1.100-2z" fill="currentColor" stroke="none"/></svg>`;
const btn = (t, text = "Записаться на приём", c = "") => `<a class="btn ${c}" href="${esc(wa(t))}" target="_blank" rel="noopener">${waI}${text}</a>`;
const pic = (n, alt = "") => `<img src="img/${n}.webp" alt="${alt}" loading="lazy">`;

/* шапка и подвал */
const NAV = [["services", "Услуги"], ["implant", "Имплантация"], ["doctors", "Врачи"], ["prices", "Цены"], ["contacts", "Контакты"]];
const mark = `<svg viewBox="0 0 56 64" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#7cc0f2"/><stop offset="1" stop-color="#1d4fae"/></linearGradient></defs><path d="M26 10C18 0 2 4 2 22c0 12 5 16 7 26 1 8 3 13 7 13 6 0 4-20 10-22z" fill="url(#lg)"/><path d="M30 10C38 0 54 4 54 22c0 12-5 16-7 26-1 8-3 13-7 13-6 0-4-20-10-22z" fill="url(#lg)" opacity=".72"/></svg>`;
const hd = $("header");
hd.innerHTML = `<a class="logo" href="index.html">${mark}${esc(CLINIC.name)}</a><nav id="nav" aria-label="Разделы">${NAV.map(([p, t]) => `<a href="${p}.html"${p === here ? ' aria-current="page"' : ""}>${t}</a>`).join("")}</nav>${btn(HI, "Записаться")}<button class="burger" aria-label="Меню" aria-expanded="false" aria-controls="nav"><svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 8h16M4 16h16"/></svg></button>`;
$(".burger").onclick = e => { const on = $("nav").classList.toggle("on"); e.currentTarget.setAttribute("aria-expanded", on); hd.classList.toggle("on", on || scrollY > 30); };
$("footer").innerHTML = `<h2 class="rv">Запись на приём</h2><a class="num rv" href="${tel}">${esc(CLINIC.phone)}</a><div class="addr"><div>${CLINIC.branches.map(b => `<p>${esc(b.address)}</p>`).join("")}<a class="link" href="contacts.html">Как добраться</a></div><div><p class="muted">Часы приёма</p><p>Пн–Сб, ${CLINIC.open}:00–${CLINIC.close}:00</p></div>${btn(HI)}</div><div class="legal"><span>${esc(CLINIC.name)}, ${esc(CLINIC.city)}</span><span>Имеются противопоказания. Необходима консультация специалиста.</span>${CLINIC.demo ? "<span>Демонстрационный макет: клиника, врачи, адреса и цены вымышлены.</span>" : ""}</div>`;
document.body.insertAdjacentHTML("beforeend", `<div class="dock"><a class="btn lt" href="${tel}">Позвонить</a>${btn(HI, "WhatsApp")}</div>`);

/* содержимое */
$$("[data-wa]").forEach(e => e.outerHTML = btn(e.dataset.wa, e.textContent, e.className));
$$("[data-name]").forEach(e => e.textContent = CLINIC.name);
const put = (id, f) => { const e = $("#" + id); if (e) e.innerHTML = f(); return e; };
const g = $(".ghost"), fit = () => { if (!g) return; g.style.fontSize = "100px"; g.style.fontSize = Math.min(innerWidth * .3, 100 * innerWidth * .94 / g.offsetWidth) + "px"; };
fit(); addEventListener("resize", fit); document.fonts && document.fonts.ready.then(fit);
put("facts", () => FACTS.map(f => `<div><b>${f[0]}</b><span class="muted">${f[1]}</span></div>`).join(""));
put("docs", () => DOCTORS.map(d => `<a href="doctors.html"><img src="${d.photo}" alt="" loading="lazy"><span><b>${d.name}</b>${d.role}</span></a>`).join(""));
put("items", () => SERVICES.map(s => `<article class="item" id="${s.id}"><div class="im">${pic(s.art)}</div><div><h2>${s.name}</h2><p class="lead">${s.text}</p><table>${s.prices.map(p => `<tr><td>${p[0]}</td><td>${tg(p[1])}</td></tr>`).join("")}</table><p class="note">Принимает ${s.doctor}</p><div class="row">${btn(`Здравствуйте! Хочу записаться: ${s.name.toLowerCase()}.`, "Записаться")}${s.id === "implant" ? '<a class="link" href="implant.html">Как это проходит</a>' : ""}</div></div></article>`).join(""));
put("doclist", () => DOCTORS.map(d => `<article class="item"><div class="im p"><img src="${d.photo}" alt=""></div><div><h2>${d.name}</h2><p class="lead">${d.role}. ${d.text}</p><dl><div><dt>Стаж</dt><dd>${d.years} лет</dd></div><div><dt>Приём</dt><dd>${d.days}</dd></div><div><dt>Филиал</dt><dd>${d.where}</dd></div></dl><div class="row">${btn(`Здравствуйте! Хочу записаться к врачу: ${d.name}.`, "Записаться к врачу")}</div></div></article>`).join(""));
put("br", () => CLINIC.branches.map(b => `<article><p class="muted">${esc(b.title)}</p><address>${esc(b.address)}</address><p>${esc(b.note)}</p><div class="row"><a class="link" href="${esc(b.map)}" target="_blank" rel="noopener">Открыть в 2ГИС</a></div></article>`).join(""));
put("sumlines", () => svc("implant").prices.map(p => `<li><span>${p[0]}</span><b>${tg(p[1])}</b></li>`).join(""));
put("sumtotal", () => tg(svc("implant").prices.reduce((a, p) => a + p[1], 0)));

/* карточки услуг: раскрываются по наведению или с клавиатуры */
const ac = put("acc", () => SERVICES.map(s => `<a href="${s.id === "implant" ? "implant.html" : "services.html#" + s.id}"><span class="im">${pic(s.art)}</span><b>${s.name}</b><div class="tx"><p>${s.main[0]}</p><strong>${s.main[1]}</strong><p class="ds">${s.text}</p><em>Подробнее<span>↗</span></em></div></a>`).join(""));
if (ac) { const it = $$("a", ac), on = x => it.forEach(a => a.classList.toggle("on", a === x)); it.forEach(a => { a.onpointerenter = a.onfocus = () => on(a); a.onblur = () => on(null); a.onpointermove = e => { const r = a.getBoundingClientRect(); a.style.setProperty("--mx", (e.clientX - r.x) + "px"); a.style.setProperty("--my", (e.clientY - r.y) + "px"); }; }); ac.onpointerleave = () => on(null); }

/* веер: карточки раскладываются из-под центральной */
const fan = put("fan", () => TECH.map(t => `<article class="${["t-micro", "t-ultra"].includes(t.img) ? "full" : ""}" style="background:${t.bg}"><div class="cap">${t.name}<s aria-hidden="true">↗</s></div>${pic(t.img)}</article>`).join(""));
if (fan) {
  const c = $$("article", fan), n = c.length; let k = 0, spread = still ? 1 : 0;
  const lay = () => { c.forEach((e, i) => { let d = ((i - k) % n + n) % n; if (d > n / 2) d -= n; const far = Math.abs(d) > 2; e.style.transform = `rotate(${d * 23 * spread}deg) scale(${spread ? 1 : .8})`; e.style.transitionDelay = spread ? Math.abs(d) * 45 + "ms" : "0ms"; e.style.zIndex = 9 - Math.abs(d); e.style.opacity = far || !spread ? 0 : 1; e.classList.toggle("on", !d); }); $("#fantext").textContent = TECH[k].text; };
  const go = d => { k = (k + d + n) % n; lay(); }; $("#fp").onclick = () => go(-1); $("#fn").onclick = () => go(1);
  let x0 = null, moved = false; fan.onpointerdown = e => { x0 = e.clientX; moved = false; };
  addEventListener("pointerup", e => { if (x0 === null) return; const d = e.clientX - x0; x0 = null; if (Math.abs(d) > 40) { moved = true; go(d < 0 ? 1 : -1); } });
  fan.ondragstart = () => false; c.forEach((e, i) => e.onclick = () => { if (!moved) { k = i; lay(); } }); lay();
  const fo = new IntersectionObserver(([e]) => { if (e.isIntersecting) { spread = 1; lay(); fo.disconnect(); } }, { threshold: .25 }); fo.observe(fan);
}
const q = $("#qa");
if (q) { let i = 0; const set = d => { i = (i + d + FAQ.length) % FAQ.length; $("h3", q).textContent = FAQ[i][0]; $("p", q).textContent = FAQ[i][1]; }; $("#qp").onclick = () => set(-1); $("#qn").onclick = () => set(1); set(0); }

/* калькулятор цен */
const pl = put("pricelist", () => SERVICES.map(s => `<section><h2>${s.name}</h2>${s.prices.map((p, i) => `<label><input type="checkbox" id="${s.id}-${i}" data-n="${esc(p[0])}" data-p="${p[1]}"><span>${p[0]}</span><b>${tg(p[1])}</b></label>`).join("")}</section>`).join("") + '<p id="none" hidden>Ничего не нашли. Напишите нам, и мы подскажем цену.</p>');
if (pl) {
  const upd = () => { const on = $$("input:checked", pl), names = on.map(x => x.dataset.n).join(", "), sum = tg(on.reduce((a, x) => a + +x.dataset.p, 0));
    $("#total").textContent = sum; $("#cartnote").textContent = names || "Отметьте услуги в списке, и мы посчитаем сумму.";
    $("#cartbtn").innerHTML = btn(names ? `Здравствуйте! Интересуют услуги: ${names}. На сайте вышло ${sum}. Можно записаться?` : "Здравствуйте! Подскажите, пожалуйста, цену.", names ? "Отправить в WhatsApp" : "Спросить о цене", "lt"); };
  pl.onchange = upd; upd();
  $("#find").oninput = e => { const f = e.target.value.trim().toLowerCase(); let any = false;
    $$("section", pl).forEach(s => { const head = $("h2", s).textContent.toLowerCase().includes(f); let n = 0; $$("label", s).forEach(l => { const ok = head || l.textContent.toLowerCase().includes(f); l.style.display = ok ? "" : "none"; n += ok; }); s.hidden = !n; any = any || n > 0; }); $("#none").hidden = any; };
}

/* заголовки: каждая строка проявляется шторкой из размытия */
const split = el => { const walk = n => [...n.childNodes].forEach(c => { if (c.nodeType === 3) { const f = document.createDocumentFragment(); c.textContent.split(/(\s+)/).forEach(w => { if (!w.trim()) f.append(w); else { const x = document.createElement("span"); x.className = "wd"; x.textContent = w; f.append(x); } }); c.replaceWith(f); } else if (c.nodeType === 1 && !c.classList.contains("wd")) walk(c); }); walk(el); el.classList.add("ln");
  let top = null, line = -1, k = 0; $$(".wd", el).forEach(w => { if (top === null || Math.abs(w.offsetTop - top) > 8) { top = w.offsetTop; line++; k = 0; } w.style.setProperty("--d", line * 130 + k++ * 45 + "ms"); }); };
$$("h1.rv, h2.rv, .side p.rv").forEach(split);
[["#acc", "a"], ["#docs", "a"], ["#br", "article"], [".steps", "li"], ["#facts", "div"], ["#sumlines", "li"]].forEach(([p, c]) => { const r = $(p); if (r) $$(c, r).filter(e => e.parentNode === r).forEach((e, i) => { e.classList.add("st"); e.style.setProperty("--d", i * 95 + "ms"); }); });
$$("#items .im, #doclist .im").forEach(e => e.classList.add("zoom")); $$(".row, .arr, #items h2, #doclist h2, #items .lead, #doclist .lead, .sum .lead").forEach(e => e.classList.add("st"));
$$("#facts .st").forEach((e, i) => e.style.setProperty("--d", i * 90 + "ms"));

/* цифры отсчитываются */
const count = (e, wait = 0) => { const end = e.textContent, n = +end.replace(/\D/g, ""), t0 = performance.now() + wait; if (!n || still) return;
  const put = v => e.textContent = end.includes("₸") ? tg(v) : end.replace(/\d+/, v), pw = n > 30 ? 3.2 : 1.6; put(0); e.classList.add("grow"); e.style.setProperty("--w", wait + "ms");
  const f = t => { const p = Math.max(0, Math.min(1, (t - t0) / 1000)); if (p < 1) { put(Math.round(n * (1 - (1 - p) ** pw))); requestAnimationFrame(f); } else e.textContent = end; }; requestAnimationFrame(f); };
const show = e => { e.classList.add("in"); if (e.matches("#facts .st")) count($("b", e), 90 * $$("#facts .st").indexOf(e)); if (e.id === "sumtotal") count(e); if (e.matches("dd")) count(e); };
const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { show(e.target); io.unobserve(e.target); } }), { rootMargin: "0px 0px -7% 0px" });
$$(".rv, .st, #sumtotal, #doclist dl div:first-child dd").forEach(e => { if (!e.closest(".hero")) io.observe(e); });
const first = $$(".hero .rv, .hero .st, .page .rv, .page .st"); const enter = () => { document.body.classList.add("go"); first.forEach(show); };
const root = document.documentElement, intro = root.classList.contains("load"); if (!intro) setTimeout(enter, 80);

/* зуб: отрендеренные ракурсы, соседние плавно перетекают друг в друга */
const cv = $("#t3"), hero = $(".hero"), z = $$(".zoom");
if (cv) {
  const S = matchMedia("(max-width:820px)").matches ? T3.phone : T3.desk, G = S.parts, N = S.n, x = cv.getContext("2d"), th = $(".tooth"), im = {};
  const PAD = .22, cl = v => Math.max(0, Math.min(1, v)), ease = p => 1 - (1 - p) ** 4, back = p => { const q = p - 1; return 1 + 2.1 * q ** 3 + 1.1 * q * q; };
  let W = 0, H = 0, d = 1, tx = 0, ty = 0, over = 0, drag = 0, t0 = 0, last = 0, id = 0, vis = true, ready = false, landed = false;
  /* пружина без перелёта: одинаково плавная на экранах 60 и 144 Гц */
  const spring = (v, w) => ({ v, s: 0, to(g, dt) { const e = Math.exp(-w * dt), c = this.v - g, k = (this.s + w * c) * dt; this.v = g + (c + k) * e; this.s = (this.s - w * k) * e; return this.v; } });
  const rx = spring(-.9, 7), mxs = spring(0, 8), mys = spring(0, 8), gp = spring(1, 4.6), an = spring(0, 4), hv = spring(0, 3);
  const size = () => { const w = th.clientWidth, h = th.clientHeight, r = Math.min(2, devicePixelRatio || 1); if (w === W && h === H && r === d) return; W = w; H = h; d = r; cv.width = Math.round(W * (1 + PAD * 2) * d); cv.height = Math.round(H * (1 + PAD * 2) * d); };
  const paint = now => {
    const dt = Math.min(.05, Math.max(.001, (now - last) / 1000)); last = now;
    const t = still ? 9 : (now - t0) / 1000 + (landed ? 9 : 0), amp = landed ? cl((t - 9) / 1.2) : 1, sc = cl(scrollY / (innerHeight * .8)), sway = still ? 0 : Math.sin(now / 2400) * (.42 - .32 * hv.to(over, dt));
    const r = rx.to(Math.max(-1, Math.min(1, tx * .85 + drag + sway - sc * .7)), dt), mx = mxs.to(tx, dt), my = mys.to(ty, dt);
    const gap = still ? .35 : gp.to(t < .95 ? 1 : .34 - .34 * cl(sc * 1.6), dt), a = still ? 5.5 : an.to((t > .75 ? 5.5 : 0) + tx * 2.5, dt);
    const f = cl((r + 1) / 2) * (N - 1), k0 = Math.min(N - 2, Math.floor(f)), mix = f - k0, s = (.8 + .2 * ease(cl(t / 1.5))) * d;
    x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, cv.width, cv.height);
    ["root", "mid", "crown"].forEach((n, i) => {
      const g = G[n], p = cl((t - .12 * (2 - i)) / .7), dir = i - 1; if (!p) return;
      const y = -dir * gap * .115 * H + (still ? 0 : Math.sin(now / 1500 + i * 1.7) * H * .004 * amp) + my * (4 - dir * 5) - dir * (1 - back(p)) * H * .1;
      const q = (a + (still ? 0 : Math.sin(now / 2100 + i) * .5 * amp) - dir * mx * 1.4) * Math.PI / 180, c = Math.cos(q) * s, e = Math.sin(q) * s, ox = -W / 2 - dir * mx * 7, oy = -H / 2 + y + g.top * H;
      x.setTransform(c, e, -e, c, cv.width / 2, cv.height / 2);
      const put = (k, al) => { x.globalAlpha = al; x.drawImage(im[n], k % S.cols * g.w, (k / S.cols | 0) * g.h, g.w, g.h, ox, oy, W, g.part * H); };
      put(k0, ease(p)); if (mix > .01) put(k0 + 1, ease(p) * mix);
    });
    if (landed ? t > 9.9 : t > 1.5) th.classList.add("pins");
  };
  const loop = now => { id = 0; paint(now); if (vis && !still) id = requestAnimationFrame(loop); };
  /* каждый лист распаковывается один раз и вне основного потока; кадры берём прямо из него */
  const got = {}, need = {};
  const load = async (name, key) => {
    const url = `img/${name}.webp`;
    try {
      const r = await fetch(url); if (!r.ok) throw 0; need[key] = +r.headers.get("content-length") || 0; got[key] = 0;
      const rd = r.body.getReader(), buf = []; for (let c; !(c = await rd.read()).done;) { buf.push(c.value); got[key] += c.value.length; }
      return await createImageBitmap(new Blob(buf, { type: "image/webp" }));
    } catch { const i = new Image(); i.src = url; await i.decode(); return i; }
  };
  const begin = () => { size(); t0 = last = performance.now(); if (!id) id = requestAnimationFrame(loop); new ResizeObserver(() => { size(); paint(performance.now()); }).observe(th); };
  const names = Object.keys(G), sheets = () => Promise.all(names.map(n => load(`hero-${n}${S.suf}`, n).then(b => { im[n] = b; }))).then(() => { ready = true; });

  if (!intro) sheets().then(begin, () => {});
  else {
    /* загрузка: зуб крутится и опускается вместе с процентами, шторы разъезжаются, зуб встаёт на место и раскрывается */
    const ld = $(".ld"), sc = $("canvas", ld), num = $("b", ld), y = sc.getContext("2d"), hold = e => e.preventDefault();
    const keys = e => { if ([" ", "PageDown", "PageUp", "End", "Home", "ArrowDown", "ArrowUp"].includes(e.key)) e.preventDefault(); };
    history.scrollRestoration = "manual"; scrollTo(0, 0);
    addEventListener("wheel", hold, { passive: false }); addEventListener("touchmove", hold, { passive: false }); addEventListener("keydown", keys);
    let spin = null, ang = 0, shown = 0, prev = 0, p0 = 0, go = 0, a0 = 0, y0 = 0, D = 0, warm = false, opened = false, fin = false;
    const V = 230, FLY = 1400, MIN = 1400, MAX = 10000, start = performance.now();
    const cell = { w: 0, h: 0 }, fitS = () => { const w = th.clientWidth * SPIN.kw, h = th.clientHeight * SPIN.kh, r = Math.min(2, devicePixelRatio || 1); if (w === cell.w && h === cell.h) return; cell.w = w; cell.h = h; sc.style.width = w + "px"; sc.style.height = h + "px"; sc.width = Math.round(w * r); sc.height = Math.round(h * r); };
    const draw = deg => { const f = ((deg / 360 * SPIN.n) % SPIN.n + SPIN.n) % SPIN.n, k = Math.floor(f), m = f - k, put = (i, al) => { y.globalAlpha = al; y.drawImage(spin, i % SPIN.cols * SPIN.w, (i / SPIN.cols | 0) * SPIN.h, SPIN.w, SPIN.h, 0, 0, sc.width, sc.height); };
      y.clearRect(0, 0, sc.width, sc.height); put(k, 1); if (m > .02) put((k + 1) % SPIN.n, m); };
    const done = () => { if (fin) return; fin = true; for (const [n, f] of [["wheel", hold], ["touchmove", hold], ["keydown", keys]]) removeEventListener(n, f); history.scrollRestoration = "auto";
      if (ready && spin) { landed = true; rx.v = 0; gp.v = 0; an.v = 0; begin(); paint(performance.now()); sc.remove(); } else { sc.classList.add("off"); if (ready) begin(); else all.then(begin, () => {}); }
      setTimeout(() => { ld.remove(); root.classList.remove("load"); }, 700); };
    const tick = now => {
      const dt = Math.min(50, now - (prev || now)); prev = now; fitS();
      const sum = o => names.reduce((a, n) => a + (o[n] || 0), 0), real = ready ? 1 : names.every(n => need[n]) ? .97 * sum(got) / sum(need) : 0;
      const late = now - start > MAX, goal = late ? 1 : Math.min(real, (now - start) / MIN); shown = Math.min(1, shown + Math.min(Math.max(0, goal - shown), dt / 700)); if (goal === 1 && shown > .995) shown = 1;
      num.textContent = Math.round(shown * 100);
      if (ready && !warm) { warm = true; size(); landed = true; t0 = last = now; paint(now); landed = false; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, cv.width, cv.height); }
      const b = th.getBoundingClientRect(), ey = b.top + b.height / 2, ex = b.left + b.width / 2, small = Math.min(.46, innerHeight * .34 / cell.h);
      p0 += (shown - p0) * (1 - Math.exp(-dt / 160)); const yy = innerHeight * (.2 + .26 * p0);
      if (!go && shown === 1 && p0 > .9) { go = now; a0 = ang; y0 = yy; D = Math.ceil((ang + 330) / 360) * 360 - ang; }
      let px = innerWidth, sy = yy, k = small; px = document.documentElement.clientWidth / 2;
      if (!go) ang += V * dt / 1000;
      else { const p = Math.min(1, (now - go) / FLY), e = p < .5 ? 4 * p ** 3 : 1 - (2 - 2 * p) ** 3 / 2, vt = V * FLY / 1000; ang = a0 + vt * (p - 2 * p * p + p ** 3) + D * (3 * p * p - 2 * p ** 3); sy = y0 + (ey - y0) * e; px += (ex - px) * e; k = small + (1 - small) * e;
        if (p > .26 && !opened) { opened = true; ld.classList.add("open"); setTimeout(enter, 380); }
        if (p === 1) { if (spin) draw(0); sc.style.transform = `translate(${ex - cell.w / 2}px,${ey - cell.h / 2}px)`; return done(); } }
      if (spin) draw(ang); sc.style.transform = `translate(${px - cell.w / 2}px,${sy - cell.h / 2}px) scale(${k})`;
      requestAnimationFrame(tick); };
    const all = load("spin", "spin").then(b => { spin = b; sc.classList.add("on"); }).catch(() => {}).then(sheets); all.catch(() => {});
    requestAnimationFrame(tick);
  }
  new IntersectionObserver(([e]) => { vis = e.isIntersecting; if (vis && ready && !id) { last = performance.now(); id = requestAnimationFrame(loop); } }).observe(hero);
  hero.addEventListener("pointermove", e => { if (e.pointerType !== "mouse") return; over = 1; tx = e.clientX / innerWidth * 2 - 1; ty = e.clientY / innerHeight * 2 - 1; }, { passive: true });
  hero.addEventListener("pointerleave", () => { tx = ty = over = 0; });
  /* на телефоне зуб крутится пальцем */
  let fx = null, d0 = 0; th.addEventListener("pointerdown", e => { if (e.pointerType !== "mouse") { fx = e.clientX; d0 = drag; } });
  addEventListener("pointermove", e => { if (fx !== null) drag = Math.max(-1, Math.min(1, d0 + (e.clientX - fx) / 130)); }, { passive: true });
  for (const n of ["pointerup", "pointercancel"]) addEventListener(n, () => { if (fx !== null) { fx = null; drag *= .4; } });
}

/* прокрутка: шапка прячется вниз и возвращается вверх, картинки раскрываются, название плывёт */
let ly = scrollY, raf = 0, vh = innerHeight; const flo = g ? $$(".hero h1, .hero .sub, .hero .side") : [], zi = z.map(e => ({ e, i: $("img", e), top: 0, h: 0, p: -1 }));
const onS = () => { raf = 0; const y = scrollY, m = $("nav").classList.contains("on"); hd.classList.toggle("on", m || y > (hero ? vh * .8 : 30)); hd.classList.toggle("up", !m && y > 160 && y > ly); ly = y; if (still) return;
  if (g && y < vh) { g.style.translate = `0 ${y * .28}px`; flo.forEach((e, i) => e.style.translate = `0 ${y * (.1 + i * .04)}px`); }
  zi.forEach(o => { const p = Math.max(0, Math.min(1, (y + vh - o.top) / (vh * .75))); if (p === o.p) return; o.p = p; const q = 1 - (1 - p) ** 2; o.e.style.scale = .72 + .28 * q; o.e.style.opacity = Math.min(1, .15 + q * 1.3); if (o.i) o.i.style.scale = 1.16 - .16 * q; }); };
/* места картинок запоминаем заранее и обновляем, только если страница изменила высоту */
const spots = () => { vh = innerHeight; zi.forEach(o => { let t = 0; for (let e = o.e; e; e = e.offsetParent) t += e.offsetTop; o.top = t; o.p = -1; }); onS(); };
new ResizeObserver(spots).observe(document.body);
addEventListener("scroll", () => { if (!raf) raf = requestAnimationFrame(onS); }, { passive: true }); addEventListener("resize", spots); spots();

/* кнопки слегка тянутся к курсору */
if (!still && matchMedia("(hover:hover)").matches) $$(".btn, .rnd").forEach(b => { b.onpointermove = e => { const q = b.getBoundingClientRect(); b.style.translate = `${(e.clientX - q.x - q.width / 2) * .16}px ${(e.clientY - q.y - q.height / 2) * .28}px`; }; b.onpointerleave = () => b.style.translate = ""; });
const id = location.hash.slice(1); if (id && document.getElementById(id)) document.getElementById(id).scrollIntoView();
}
