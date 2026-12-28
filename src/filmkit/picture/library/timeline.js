/* The film's timeline as staging hands it to the page: its edition's data and its picture words. */

export const film = window.FILM;
export const word = (id) => {
  if (!film.picture)
    throw new Error(`The ${film.edition} edition's timeline holds no picture values`);
  const { words = {} } = film.picture;
  if (!Object.hasOwn(words, id) || typeof words[id] !== "string") {
    throw new Error(`The ${film.edition} edition declares no picture word "${id}"`);
  }
  return words[id];
};
