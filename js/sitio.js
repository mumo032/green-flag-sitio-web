// LÓGICA DE LA PÁGINA. El contenido vive en plantas.js y los datos de contacto en config.js.
{
  const uno = (s) => document.querySelector(s);

  // WhatsApp: todo enlace con data-mensaje se abre con ese texto ya escrito
  const whatsapp = (mensaje) => `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(mensaje)}`;
  document.querySelectorAll("[data-mensaje]").forEach((a) => { a.href = whatsapp(a.dataset.mensaje); });

  // PLANTAS: una tarjeta por cada planta de plantas.js
  uno("#lista").innerHTML = PLANTAS.map((p) => `
    <li><a class="planta" href="#${p.id}">
      <span><img src="assets/img/${p.foto}.webp" width="740" height="925" alt="${p.alt}" loading="lazy"></span>
      <small>${p.luz} luz</small><h3>${p.nombre}</h3><p>${p.frase}</p><u>Ver ficha</u>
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
