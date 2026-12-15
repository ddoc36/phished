<p align="center">
  <img src="docs/logo.svg" width="140" alt="Phished! logo">
</p>

<h1 align="center">Phished!</h1>

<p align="center">
  <b>Don't get hooked.</b><br>
  Learn to spot phishing by playing, with fake messages that look completely real.
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#whats-inside">What's inside</a> ·
  <a href="#phishy-the-mascot">Phishy</a> ·
  <a href="#project-structure">Structure</a>
</p>

---

## Quick start

It takes about two minutes.

- **Windows:** double-click `avvia.bat`.
- **macOS / Linux:** run `./avvia.sh`.

The app picks a free port on its own and opens your browser.

<details>
<summary><b>Manual start</b></summary>

```bash
pip install -r requirements.txt
python app.py          # http://localhost:5000
```

</details>

### Environment variables

| Variable | Purpose | Default |
|---|---|---|
| `PORT` | Port to listen on | a free port (quick start) / 5000 (manual) |
| `HOST` | Address to listen on. Use `0.0.0.0` to open the app from other devices | `127.0.0.1` |
| `PHISHED_DB` | Path of the database file | `instance/phished.db` |
| `NO_BROWSER=1` | Do not open the browser automatically | off |
| `FLASK_DEBUG=1` | Flask debug mode | off |

### In production

```bash
pip install gunicorn
gunicorn -w 2 app:app
```

Keep the database on a persistent disk.

### Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover the API, the scenario generator and the save codes. They use a temporary database, so they never touch your progress.

---

## What's inside

- 🎮 **Unlimited scenarios:** every case is generated on the fly, across five channels (email, SMS, WhatsApp, phone calls, QR codes) and three difficulty levels. About one email in three is a workplace case: supplier bank-detail fraud, CEO fraud, fake payroll portals, dangerous attachments and hijacked email threads.
- 🎯 **Points by difficulty:** each correct answer is worth 10 points on Easy cases, 20 on Medium and 50 on Hard (half if you used a hint). A wrong answer gives no points.
- 👤 **Cases written to you:** the game asks for your name and uses it in every case (greetings, email address, quoted replies), like a real targeted attack. You can change it in your Profile or skip it.
- 📧 **Realistic emails:** more than 70 companies used as educational examples, with greeting, details, signature and legal footer.
- 🔁 **Daily challenge:** five cases a day, the same for everyone. Every case has an ID that makes it reproducible.
- 🎓 **Academy and glossary:** short lessons with quizzes, and a glossary with a dedicated page for every term.
- 🎵 **Lo-fi music:** generated live with WebAudio, no audio files. It fades down while Phishy talks.
- 💾 **Saved progress:** a `PH-XXXX-XXXX-XXXX` code lets you pick up your progress on another device.
- 🌍 **English or Italian:** English is the default. Switch with the small EN/IT menu fixed at the top right of every page, or in your Profile; the choice is remembered and your progress stays the same.

---

## Phishy, the mascot

Phishy is a fish wearing detective glasses. It speaks in a speech bubble, with text that appears letter by letter, and its eyes follow your pointer.

Tap Phishy to get:

- help with the current case
- general tips
- a quick quiz
- a random glossary term
- a joke
- the music on/off switch

---

## Project structure

| Path | Contents |
|---|---|
| `app.py` | Flask app and API |
| `phishlib/` | Generator, storage, game rules and content |
| `templates/` | HTML page |
| `static/` | CSS, JavaScript, fonts, manifest and service worker |
| `tests/` | Automated tests (pytest) |
| `docs/` | Project assets, such as the logo |

### Translations

The app is available in English (default) and Italian.

- Interface text is written in Italian in the JavaScript and the page template, wrapped in `tr('…')` (JavaScript) or `t('…')` (template). The English text lives in `phishlib/ui_en.json`, keyed by the Italian text.
- Game content has one file per language: `phishlib/content_*_en.py`, `phishlib/emails_en.py`, `phishlib/content_work_en.py` and `phishlib/generator_en.py` mirror their Italian versions with the same ids, so scenario ids, save codes and progress work in both languages.
- `pytest` fails if an interface string has no English translation, or if the English and Italian content drift apart.

---

## License

All rights reserved. This is a personal project: see the [LICENSE](LICENSE) file. You may view the code, but you may not copy, modify or redistribute it without written permission.

---

<p align="center"><sub>Phished! is an educational game. Company names are used for teaching purposes only and imply no affiliation with them.</sub></p>
