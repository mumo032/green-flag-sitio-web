// LÓGICA DE LA PÁGINA. El contenido vive en plantas.js y los datos de contacto en config.js.
{
  const uno = (s) => document.querySelector(s);
  const whatsapp = (mensaje) => `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(mensaje)}`;

  // 1. Todo enlace con data-mensaje abre WhatsApp con ese texto ya escrito
  document.querySelectorAll("[data-mensaje]").forEach((a) => { a.href = whatsapp(a.dataset.mensaje); });

  // 2. Catálogo
  uno("#lista").innerHTML = PLANTAS.map((p) => `
    <li><a class="tarjeta" href="#${p.id}">
      <span class="foto" style="--fondo:${p.fondo}"><img src="${p.foto}" alt="${p.nombre} en maceta" loading="lazy"></span>
      <small>${p.dificultad}</small><strong>${p.nombre}</strong><span>${p.frase}</span><br><u>Ver ficha</u>
    </a></li>`).join("");

  // 3. Ficha: cada planta tiene su propio enlace (por ejemplo #monstera), que se puede compartir
  const ficha = uno("dialog");
  const mostrarFicha = () => {
    const p = PLANTAS.find((x) => "#" + x.id === location.hash);
    if (!p) { if (ficha.open) ficha.close(); return; }
    const datos = { Luz: p.luz, Riego: p.riego, Dificultad: p.dificultad, "Segura para mascotas": p.mascotas, Precio: p.precio || "Consúltanos por WhatsApp" };
    uno("#contenido-ficha").innerHTML = `
      <h2 id="titulo-ficha">${p.nombre}</h2><p><i>${p.cientifico}</i></p>
      <dl>${Object.entries(datos).map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("")}</dl>
      <a class="boton" href="${whatsapp(`Hola, me interesa la ${p.nombre}. ¿La tienen disponible?`)}">Preguntar por esta planta</a>`;
    uno("#foto-ficha").style.setProperty("--fondo", p.fondo);
    uno("#foto-ficha").innerHTML = `<img src="${p.foto}" alt="">`;
    if (!ficha.open) ficha.showModal();
    ficha.scrollTop = 0;
  };
  addEventListener("hashchange", mostrarFicha);
  ficha.addEventListener("close", () => {
    if (PLANTAS.some((x) => "#" + x.id === location.hash)) history.replaceState(null, "", location.pathname + location.search);
  });
  ficha.addEventListener("click", (e) => { if (e.target === ficha || e.target.closest(".cerrar")) ficha.close(); });

  // 4. Selector de luz
  uno(".pieza").insertAdjacentHTML("beforeend", PLANTAS.map((p) => `<img data-nivel="${p.nivel}" src="${p.foto}" alt="">`).join(""));
  const elegirLuz = (nivel) => {
    const p = PLANTAS.find((x) => x.nivel === nivel);
    uno(".luz").dataset.nivel = nivel;
    document.querySelectorAll(".pieza img").forEach((i) => i.classList.toggle("activa", i.dataset.nivel === nivel));
    uno(".respuesta").innerHTML = `<h3>${p.nombre}</h3><p>${p.porque}</p>`;
    uno("#boton-luz").href = whatsapp(`Hola, tengo ${nivel} luz en mi casa y me recomendaron la ${p.nombre}. ¿Me ayudan a elegir?`);
  };
  uno(".niveles").addEventListener("change", (e) => elegirLuz(e.target.value));
  elegirLuz(uno(".niveles input:checked").value);

  mostrarFicha();
}
