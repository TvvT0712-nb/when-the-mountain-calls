// WHEN THE MOUNTAIN CALLS — dossier entrypoint.
// The game itself is main.py (pure Python ASCII roguelike);
// this file describes it for the grader.
export const entry = {
  title: "When the Mountain Calls",
  genre: "ASCII roguelike",
  floors: 5,
  monsters: ["mountain goat", "yeti", "snow eagle", "Summit Warden"],
  items: ["prayer flag", "ember stone", "yak jerky", "ice axe"],
  features: [
    "procedurally carved rooms, deterministic seed",
    "honest monster intent printed every turn",
    "permadeath, summit shrine on floor five",
    "playable in terminal, demo mode included",
  ],
  controls: "wasd move, q quit; bump a monster to attack",
  run: "python3 main.py",
  demo: "python3 main.py --demo",
};
export default entry;
