// LÓGICA DE LA PÁGINA. El contenido vive en plantas.js y los datos de contacto en config.js.
{
  const uno = (s) => document.querySelector(s), todos = (s) => [...document.querySelectorAll(s)];
  const entre = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // WhatsApp: todo enlace con data-mensaje se abre con ese texto ya escrito
  const whatsapp = (mensaje) => `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(mensaje)}`;
  todos("[data-mensaje]").forEach((a) => { a.href = whatsapp(a.dataset.mensaje); });

  // PORTADA. La planta que crece es una serie de fotos: según cuánto bajas, se dibuja una u otra.
  const TOTAL = 40, lienzo = uno(".portada canvas"), pincel = lienzo.getContext("2d");
  const fotos = [], ruta = (i) => `assets/crece/${String(i).padStart(2, "0")}.webp`;
  let dibujada = -1, intro = quieto ? 1 : 0;
  const dibujar = (i) => {
    // si la foto exacta aún no llega, usa la más cercana que sí esté
    for (let d = 0; d < TOTAL; d++) for (const j of [i - d, i + d]) if (fotos[j]?.lista) {
      if (j !== dibujada) { pincel.clearRect(0, 0, lienzo.width, lienzo.height); pincel.drawImage(fotos[j], 0, 0); dibujada = j; }
      return;
    }
  };
  const cargar = (i) => new Promise((listo) => {
    const f = fotos[i] = new Image();
    f.onload = () => { f.lista = true; pedir(); listo(); };
    f.onerror = listo;
    f.src = ruta(i);
  });

  // PLANTAS
  const luces = uno(".luces"), ficha = uno("dialog");
  uno("#cuartos").innerHTML = PLANTAS.map((p) => `
    <article class="cuarto ${p.oscuro ? "oscuro" : ""}">
      <picture><source media="(min-width: 760px) and (min-aspect-ratio: 1/1)" srcset="assets/img/${p.foto}-ancha.webp"><img src="assets/img/${p.foto}-alta.webp" alt="${p.alt}" loading="lazy"></picture>
      <h3>${p.titular.map((t) => `<span><b>${t}</b></span>`).join("")}</h3>
      <div><p>${p.frase}</p><button class="ver" type="button" data-id="${p.id}">Ver ficha</button></div>
    </article>`).join("");
  uno(".niveles").innerHTML = PLANTAS.map((p, i) => `<button type="button" data-paso="${i}">${p.luz}</button>`).join("");
  let paso = -1;
  const mostrarCuarto = (n) => {
    if (n === paso) return;
    paso = n;
    todos(".cuarto").forEach((c, i) => c.classList.toggle("activo", i === n));
    todos(".niveles button").forEach((b, i) => b.setAttribute("aria-pressed", i === n));
    uno(".niveles").style.setProperty("--paso", n);
    uno(".pregunta").classList.toggle("oscura", !!PLANTAS[n].oscuro);
  };
  uno(".niveles").addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    const recorrido = luces.offsetHeight - innerHeight;
    scrollTo({ top: luces.offsetTop + recorrido * (+b.dataset.paso + .5) / PLANTAS.length, behavior: quieto ? "auto" : "smooth" });
  });

  // FICHA. Cada planta tiene su enlace (por ejemplo #monstera), que se puede compartir.
  const abrirFicha = () => {
    const p = PLANTAS.find((x) => "#" + x.id === location.hash);
    if (!p) { if (ficha.open) ficha.close(); return; }
    const datos = { ...p.ficha, Precio: p.precio || "Consúltanos por WhatsApp" };
    uno("#contenido-ficha").innerHTML = `<h2 id="titulo-ficha">${p.nombre}</h2><p><em>${p.cientifico}</em></p>
      <dl>${Object.entries(datos).map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("")}</dl>
      <a class="boton" href="${whatsapp(`Hola, me interesa la ${p.nombre}. ¿La tienen disponible?`)}">Preguntar por esta planta</a>`;
    if (!ficha.open) ficha.showModal();
  };
  uno("#cuartos").addEventListener("click", (e) => { const b = e.target.closest(".ver"); if (b) { history.replaceState(null, "", "#" + b.dataset.id); abrirFicha(); } });
  addEventListener("hashchange", abrirFicha);
  ficha.addEventListener("click", (e) => { if (e.target === ficha || e.target.closest(".cerrar")) ficha.close(); });
  ficha.addEventListener("close", () => history.replaceState(null, "", location.pathname + location.search));

  // FRASE: cada palabra se pinta cuando le toca
  const frase = uno(".frase h2");
  frase.innerHTML = frase.textContent.trim().split(/\s+/).map((p) => `<i>${p}</i>`).join(" ");
  const palabras = todos(".frase i");

  // MOVIMIENTO: una sola función, que corre solo cuando la página se mueve
  const avance = (el) => { const r = el.getBoundingClientRect(), largo = r.height - innerHeight; return largo > 0 ? entre(-r.top / largo) : 1; };
  const portada = uno(".portada"), nosotros = uno(".nosotros"), cierre = uno(".hablamos"), silabas = todos(".portada h1 b");
  let pedido = false;
  const pedir = () => { if (!pedido) { pedido = true; requestAnimationFrame(mover); } };
  const mover = () => {
    pedido = false;
    const alto = innerHeight;
    uno(".flotante").classList.toggle("visible", portada.getBoundingClientRect().bottom < 80 && cierre.getBoundingClientRect().top > alto * .5);

    const crece = quieto ? 1 : entre(intro * .45 + avance(portada) * .75);
    if (portada.getBoundingClientRect().bottom > 0) {
      dibujar(Math.round(crece * (TOTAL - 1)));
      const cierra = (1 - crece) * (innerWidth > alto ? innerWidth * .115 : 0);
      silabas.forEach((s, i) => { s.style.transform = `translateX(${i % 2 ? -cierra : cierra}px)`; });
    }
    if (!quieto) {
      const f = frase.getBoundingClientRect(), leido = entre((alto * .85 - f.top) / (f.height + alto * .3));
      palabras.forEach((p, i) => p.style.setProperty("--o", entre((leido * (palabras.length + 2) - i) / 2, .16)));
      const n = avance(nosotros);
      nosotros.style.setProperty("--p", entre(n / .6)); nosotros.style.setProperty("--t", entre((n - .55) / .3));
      cierre.style.setProperty("--s", entre((alto - cierre.getBoundingClientRect().top) / alto));
    }
    const l = avance(luces) * PLANTAS.length, actual = Math.min(PLANTAS.length - 1, Math.floor(l));
    mostrarCuarto(actual); luces.style.setProperty("--zoom", quieto ? 1 : entre(l - actual));
  };
  addEventListener("scroll", pedir, { passive: true }); addEventListener("resize", pedir);

  // Primero las fotos del brote y de la entrada; el resto llega después, sin frenar la página
  (async () => {
    if (quieto) { await cargar(TOTAL - 1); return; }
    await cargar(0);
    const salto = innerWidth < 760 ? 2 : 1; // en celular basta la mitad de las fotos
    const primeras = [4, 8, 12, 16, 18], resto = [...Array(TOTAL).keys()].filter((i) => i && !primeras.includes(i) && (i % salto === 0 || i === TOTAL - 1));
    await Promise.all(primeras.map(cargar));
    const inicio = performance.now();
    (function entrada(t) { const x = entre((t - inicio) / 1800); intro = 1 - (1 - x) ** 3; mover(); if (x < 1) requestAnimationFrame(entrada); })(inicio);
    if (navigator.connection?.saveData) return cargar(TOTAL - 1);
    for (let i = 0; i < resto.length; i += 6) await Promise.all(resto.slice(i, i + 6).map(cargar));
  })();
  mover(); abrirFicha();
}
