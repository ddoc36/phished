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

- **Windows:** double-click `avvia-windows.bat`.
- **macOS / Linux:** run `./avvia-mac-linux.sh`.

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

- 🎮 **1,000 unique cases:** a fixed catalogue of 1,000 realistic cases, identical in English and Italian, across five channels (400 emails, 220 SMS, 150 WhatsApp messages, 130 phone calls, 100 QR codes) and three difficulty levels. No two cases share the same scenario, company and wording, and the game serves cases you haven't seen yet first. Some emails are workplace cases: supplier bank-detail fraud, CEO fraud, fake payroll portals, dangerous attachments and hijacked email threads.
- 🏢 **Almost 200 companies and public bodies:** banks, payment apps, couriers, mobile providers, energy suppliers, streaming, shops, airlines and trains, insurers, gaming platforms, crypto exchanges and public services. Each scenario only uses companies that fit it: a toll fine comes from a motorway operator, never from the pension office.
- 🎯 **Points by difficulty:** each correct answer is worth 10 points on Easy cases, 20 on Medium and 30 on Hard (half if you used a hint). A wrong answer gives no points.
- 🔁 **Review your mistakes:** every catalogue case you get wrong goes into a review list, and the Review mode serves it again until you solve it.
- 🧩 **Tricky genuine messages:** on Hard, genuine messages include a detail that sounds suspicious but is harmless (a 24-hour deadline, a security warning, a caller in a hurry), and the explanation says why it isn't enough to call it a scam.
- ✅ **Fair play:** hints are the same whether the email is a scam or not, so they never give away the answer, and the bonuses of the office shift and the daily challenge are counted by the server from the answers it received.
- 👤 **Cases written to you:** when you press Start, the game asks for your name and then uses it everywhere: in the cases (greetings, email address, quoted replies, like a real targeted attack), in the top bar, in Phishy's greetings and in your results. You can change it in your Profile or skip it.
- 📧 **Realistic emails:** greeting, details, signature and legal footer, like the real ones.
- 🔁 **Daily challenge:** five cases a day, the same for everyone. Every case has an ID that makes it reproducible.
- 🎓 **Academy and glossary:** short lessons with quizzes, and a glossary with a dedicated page for every term.
- 🎵 **Lo-fi music:** generated live with WebAudio, no audio files. It fades down while Phishy talks.
- 💾 **Saved progress:** a `PH-XXXX-XXXX-XXXX` code lets you pick up your progress on another device.
- 🌍 **English or Italian:** English is the default. Switch with the small EN/IT menu fixed at the top right of every page, or in your Profile; the choice is remembered and your progress stays the same.

---

## Phishy, the mascot

Phishy is a fish wearing detective glasses, and it looks exactly the same on every page. It speaks in a speech bubble, with text that appears letter by letter, and its eyes follow your pointer.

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
| `tools/` | `build_case_catalog.py`, which rebuilds the 1,000-case catalogue |
| `docs/` | Project assets, such as the logo |

### What each file does

| File | Contents |
|---|---|
| `phishlib/scenario_generator_it.py`, `scenario_generator_en.py` | Build every case (email, SMS, WhatsApp, call, QR) from its id |
| `phishlib/case_catalog.py`, `case_catalog_1000.json` | The 1,000 cases of the game and how the next one is picked |
| `phishlib/companies_by_sector.py` | Companies and public bodies, grouped by sector |
| `phishlib/sms_templates_bilingual.py`, `whatsapp_templates_bilingual.py`, `call_templates_bilingual.py`, `qr_templates_bilingual.py` | Scenario templates written in both languages |
| `phishlib/bilingual_template_tools.py` | Turns the bilingual templates into cases; adds the harmless red flag to hard genuine cases |
| `phishlib/email_templates_it.py`, `email_templates_en.py` | Email templates and email companies |
| `phishlib/workplace_email_builder.py`, `workplace_email_texts_it.py`, `workplace_email_texts_en.py` | Workplace emails: supplier fraud, CEO fraud, payroll, attachments |
| `phishlib/scenario_building_blocks.py` | Shared pieces of a case and the recipient (the player's name) |
| `phishlib/tutorial_case.py` | The tutorial case |
| `phishlib/game_rules.py` | Points, levels, badges, streaks, review list and office shifts |
| `phishlib/progress_storage.py` | Saving progress in the database and the save codes |
| `phishlib/languages.py`, `interface_translations_en.json` | Language switch and English interface texts |
| `phishlib/glossary_*.py`, `academy_lessons_*.py`, `link_lab_challenges_*.py`, `branching_stories_*.py` | Glossary, Academy, Link Lab and stories |
| `static/js/shared-helpers.js` | Translations, page router, Phishy's drawing, shared helpers |
| `static/js/landing-page.js` | The project page with the Start button |
| `static/js/home-profile-settings.js` | Home, profile, name, settings and saving |
| `static/js/game-play.js` | Play menu, cases, office shift, review mode, tutorial |
| `static/js/linklab-stories-academy.js` | Link Lab, stories and Academy |
| `static/js/glossary.js` | Glossary |
| `static/js/phishy-mascot.js` | Phishy: speech bubble, tips, quiz and jokes |
| `static/js/lofi-music.js` | Background music |
| `static/service-worker.js` | Offline cache for the installed app |

### Translations

The app is available in English (default) and Italian.

- Interface text is written in Italian in the JavaScript and the page template, wrapped in `tr('…')` (JavaScript) or `t('…')` (template). The English text lives in `phishlib/interface_translations_en.json`, keyed by the Italian text.
- Game content has one file per language, ending in `_it` or `_en` (for example `phishlib/glossary_it.py` and `phishlib/glossary_en.py`): the English files, such as `phishlib/email_templates_en.py`, `phishlib/workplace_email_texts_en.py` and `phishlib/scenario_generator_en.py` mirror their Italian versions with the same ids, so scenario ids, save codes and progress work in both languages.
- New scenario templates are written once with both languages side by side: `phishlib/sms_templates_bilingual.py`, `whatsapp_templates_bilingual.py`, `call_templates_bilingual.py` and `qr_templates_bilingual.py`. The companies they use are grouped by sector in `phishlib/companies_by_sector.py`.
- `pytest` fails if an interface string has no English translation, or if the English and Italian content drift apart.

### The case catalogue

`phishlib/case_catalog_1000.json` lists the 1,000 cases by id. Each id is a generator id, so the same case exists in both languages and is personalised with the player's name. After adding or changing templates, run `python tools/build_case_catalog.py` to rebuild the catalogue, then `pytest`.

---

## License

All rights reserved. This is a personal project: see the [LICENSE](LICENSE) file. You may view the code, but you may not copy, modify or redistribute it without written permission.

---

<p align="center"><sub>Phished! is an educational game. Company names are used for teaching purposes only and imply no affiliation with them.</sub></p>
