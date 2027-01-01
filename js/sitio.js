// LÓGICA DE LA PÁGINA. El contenido vive en plantas.js y los datos de contacto en config.js.
{
  const uno = (s) => document.querySelector(s);

  // WhatsApp: todo enlace con data-mensaje se abre con ese texto ya escrito
  const whatsapp = (mensaje) => `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(mensaje)}`;
  document.querySelectorAll("[data-mensaje]").forEach((a) => { a.href = whatsapp(a.dataset.mensaje); });

  // MUEVE EL SOL: arrastrar mezcla las tres fotos; al soltar, el sol se acomoda en la hora más cercana
  const sol = uno(".sol"), hora = uno("#hora"), quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const conHora = PLANTAS.filter((p) => p.hora !== undefined), momentos = ["noche", "tarde", "dia"];
  uno("#pieza").innerHTML = conHora.map((p) => `<img src="assets/img/${p.foto}.webp" width="840" height="1050" alt="${p.alt}" loading="lazy">`).join("");
  const capas = [...document.querySelectorAll("#pieza img")];
  let actual = -1, viaje = 0, tocado = false;
  const poner = (v) => {
    hora.value = v; sol.style.setProperty("--l", v);
    capas.forEach((c, i) => { if (i) c.style.opacity = Math.min(1, Math.max(0, (v - (i * 50 - 37)) / 24)); });
    const n = Math.round(v / 50);
    if (n === actual) return;
    actual = n;
    const p = conHora[n];
    sol.dataset.momento = momentos[n];
    hora.setAttribute("aria-valuetext", `${p.luz} luz: ${p.nombre}`);
    capas.forEach((c, i) => c.setAttribute("aria-hidden", i !== n));
    uno("#sirve").innerHTML = `<div><strong>${p.luz} luz</strong><h3>${p.nombre}</h3><p>${p.frase}</p><a href="#${p.id}">Ver ficha</a></div>`;
  };
  const viajar = (fin, ms = 350) => {
    cancelAnimationFrame(viaje);
    if (quieto) return poner(fin);
    const ini = +hora.value, t0 = performance.now();
    const paso = (t) => { const x = Math.min(1, Math.max(0, (t - t0) / ms)); poner(ini + (fin - ini) * (1 - (1 - x) ** 3)); if (x < 1) viaje = requestAnimationFrame(paso); };
    viaje = requestAnimationFrame(paso);
  };
  hora.step = "any";
  for (const tipo of ["pointerdown", "keydown"]) sol.addEventListener(tipo, () => { tocado = true; cancelAnimationFrame(viaje); }, true);
  hora.addEventListener("input", () => { cancelAnimationFrame(viaje); poner(+hora.value); });
  hora.addEventListener("change", () => viajar(Math.round(hora.value / 50) * 50));
  hora.addEventListener("keydown", (e) => {
    const d = { ArrowRight: 50, ArrowUp: 50, ArrowLeft: -50, ArrowDown: -50 }[e.key];
    if (d) { e.preventDefault(); viajar(Math.min(100, Math.max(0, actual * 50 + d))); }
  });
  uno(".horas").addEventListener("click", (e) => { if (e.target.dataset.a) viajar(+e.target.dataset.a, 600); });
  poner(0);
  // La primera vez que aparece, el sol viaja solo hasta la hora real de quien mira: así se entiende que se mueve
  const h = new Date().getHours(), ahora = h >= 7 && h < 17 ? 100 : h >= 17 && h < 21 ? 50 : 0;
  const vigia = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) return;
    vigia.disconnect();
    if (tocado) return;
    if (ahora) viajar(ahora, 1400); else if (!quieto) { viajar(28, 600); setTimeout(() => { if (!tocado) viajar(0, 600); }, 700); }
  }, { threshold: .6 });
  vigia.observe(uno(".cielo"));

  // PLANTAS: una fila por cada planta de plantas.js
  uno("#lista").innerHTML = PLANTAS.map((p) => `
    <li><a class="planta" href="#${p.id}">
      <img src="assets/img/${p.foto}.webp" width="840" height="1050" alt="" loading="lazy">
      <span><small>${p.luz} luz</small><h3>${p.nombre}</h3><u>Ver ficha</u></span>
    </a></li>`).join("");

  // FICHA: cada planta tiene su enlace (por ejemplo #monstera), que se puede compartir
  const ficha = uno("dialog");
  const abrirFicha = () => {
    const p = PLANTAS.find((x) => "#" + x.id === location.hash);
    if (!p) { if (ficha.open) ficha.close(); return; }
    const datos = { ...p.ficha, Precio: p.precio || "Consúltanos por WhatsApp" };
    uno("#contenido-ficha").innerHTML = `<h2 id="titulo-ficha">${p.nombre}</h2><p><em>${p.cientifico}</em></p>
      <dl>${Object.entries(datos).map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("")}</dl>
      <a class="boton" href="${whatsapp(`Hola, me interesa la ${p.nombre}. ¿La tienen disponible?`)}">Preguntar por esta planta</a>`;
    if (!ficha.open) ficha.showModal();
  };
  addEventListener("hashchange", abrirFicha);
  ficha.addEventListener("click", (e) => { if (e.target === ficha || e.target.closest(".cerrar")) ficha.close(); });
  ficha.addEventListener("close", () => history.replaceState(null, "", location.pathname + location.search));
  abrirFicha();
}
