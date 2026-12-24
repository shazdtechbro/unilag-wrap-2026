# UNILAG Wrapped 2026

Relive your 2026 on the real Akoka campus, pick or type what happened to you, and get a film of your year starring your own character.

**Live:** https://unilagwrapped.vercel.app

## What is inside

- `site/` is the whole website. It is plain HTML, CSS and JavaScript with no build step, so any static host can serve it.
  - `app.js` runs the scroll ride, the campus walk and the questions
  - `map.js` draws the campus with moving shuttles, cars, students and birds
  - `stage.js` plays the student scenes
  - `mind.js` reads what you typed, then works out your title and scores
  - `film.js` makes the film and the share card on the visitor's own phone. Nothing is uploaded.
- `studio/` has the Blender scripts that built the campus and the student scenes.
- `research/` holds the campus layout, and `BRIEF.md` is the product brief.
- `prototype/` is the first experiment, kept for reference.

Run it locally with `python3 -m http.server -d site 8123`.

## Credits

Built by [Shazily](https://shazily.tech). Map data © OpenStreetMap contributors (ODbL). Student models and movements from Microsoft Rocketbox (MIT). Textures, props and sky from Poly Haven (CC0). Fonts: Anybody and Instrument Sans (OFL). MP4 writer: mp4-muxer (MIT).

This is an unofficial student project. It is not affiliated with the University of Lagos.
