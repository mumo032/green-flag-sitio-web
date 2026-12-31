// CONTENIDO DEL CATÁLOGO. Para cambiar, agregar o quitar una planta se edita solo este archivo.
// "precio" vacío: la ficha dice que se consulta por WhatsApp.
// "foto": hoy es una ilustración provisoria; se reemplaza por la foto real.
const PLANTAS = [
  {
    id: "monstera", nombre: "Monstera deliciosa", cientifico: "Monstera deliciosa",
    foto: "assets/plantas/monstera.svg", fondo: "var(--arcilla)",
    dificultad: "Fácil", frase: "Hojas grandes y recortadas que llenan un rincón por sí solas.",
    luz: "Mucha, sin sol directo", riego: "Cuando se seque la capa de arriba", mascotas: "No, es tóxica si la muerden",
    precio: "", nivel: "mucha", porque: "Con harta claridad saca hojas más grandes y más recortadas. Déjala cerca de la ventana, sin sol directo."
  },
  {
    id: "lengua-de-suegra", nombre: "Lengua de suegra", cientifico: "Dracaena trifasciata",
    foto: "assets/plantas/lengua-de-suegra.svg", fondo: "var(--niebla)",
    dificultad: "Fácil", frase: "Aguanta poca luz y pocos riegos. Ideal si es tu primera planta.",
    luz: "Se adapta a poca luz", riego: "Poco, con la tierra bien seca", mascotas: "No, es tóxica si la muerden",
    precio: "", nivel: "poca", porque: "Aguanta un rincón con poca luz y perdona que te olvides de regarla."
  },
  {
    id: "calathea", nombre: "Calathea", cientifico: "Goeppertia",
    foto: "assets/plantas/calathea.svg", fondo: "var(--arena-sombra)",
    dificultad: "Exigente", frase: "Hojas con dibujo que se mueven con la luz del día. Pide atención.",
    luz: "Media, nunca sol directo", riego: "Tierra siempre algo húmeda", mascotas: "Sí, no es tóxica",
    precio: "", nivel: "media", porque: "La luz suave mantiene vivo el dibujo de sus hojas. Pide más atención que las otras dos."
  }
];
