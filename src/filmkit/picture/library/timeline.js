/* The film's timeline as staging hands it to the page: its edition's data and its picture words. */

export const film = window.FILM;
export const word = (id) => {
  const text = film.picture?.words?.[id];
  if (typeof text !== "string") {
    throw new Error(`The ${film.edition} edition declares no picture word "${id}"`);
  }
  return text;
};
