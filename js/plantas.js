// CONTENIDO DE LAS PLANTAS. Para cambiar textos, precio o fotos se edita solo este archivo.
// "precio" vacío: la ficha dice que se consulta por WhatsApp.
// "foto": nombre de la imagen en assets/img, vertical y de proporción 4:5.
const PLANTAS = [
  {
    id: "lengua-de-suegra", nombre: "Lengua de suegra", cientifico: "Dracaena trifasciata",
    luz: "Poca", foto: "poca", alt: "Lengua de suegra en maceta crema, en un rincón con poca luz",
    frase: "Aguanta un rincón oscuro y perdona que te olvides de regarla.",
    ficha: { Luz: "Se adapta a poca luz", Riego: "Poco, con la tierra bien seca", Dificultad: "Fácil", "Segura para mascotas": "No, es tóxica si la muerden" }, precio: ""
  },
  {
    id: "calathea", nombre: "Calathea", cientifico: "Goeppertia orbifolia",
    luz: "Media", foto: "media", alt: "Calathea en maceta azul, con luz suave de ventana",
    frase: "Sus hojas se mueven con la luz del día. Pide atención y se nota.",
    ficha: { Luz: "Media, nunca sol directo", Riego: "Tierra siempre algo húmeda", Dificultad: "Exigente", "Segura para mascotas": "Sí, no es tóxica" }, precio: ""
  },
  {
    id: "monstera", nombre: "Monstera deliciosa", cientifico: "Monstera deliciosa",
    luz: "Mucha", foto: "mucha", alt: "Monstera deliciosa en maceta terracota, junto a la luz de una ventana",
    frase: "Hojas grandes y recortadas que llenan un rincón por sí solas.",
    ficha: { Luz: "Mucha, sin sol directo todo el día", Riego: "Cuando se seque la capa de arriba", Dificultad: "Fácil", "Segura para mascotas": "No, es tóxica si la muerden" }, precio: ""
  }
];
