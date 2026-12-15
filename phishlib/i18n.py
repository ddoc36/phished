"""Languages: English (default) and Italian.

The player's choice is kept in a cookie. Every piece of content exists in both languages with
the same ids, so progress, save codes and scenario ids work the same whichever one is chosen.
"""
import json
import os
from types import SimpleNamespace

from . import (content_glossary, content_glossary_en, content_lessons, content_lessons_en, content_links,
               content_links_en, content_stories, content_stories_en, generator, generator_en, tutorial)

LANGS = ("en", "it")
DEFAULT = "en"
COOKIE = "ph_lang"

CONTENT = {
    "it": SimpleNamespace(generator=generator, lessons=content_lessons.LESSONS, stories=content_stories.STORIES,
                          links=content_links.LINKS, glossary=content_glossary.glossary_payload(),
                          tutorial=tutorial.TUTORIAL_IT),
    "en": SimpleNamespace(generator=generator_en, lessons=content_lessons_en.LESSONS, stories=content_stories_en.STORIES,
                          links=content_links_en.LINKS,
                          glossary=content_glossary.glossary_payload(content_glossary_en.CATEGORIES, content_glossary_en.GLOSSARY),
                          tutorial=tutorial.TUTORIAL_EN),
}


def pick(raw):
    """Returns a supported language code, falling back to the default."""
    return raw if raw in LANGS else DEFAULT


def _load_ui(lang):
    if lang == "it":
        return {}  # the interface is written in Italian: keys are already the Italian text
    with open(os.path.join(os.path.dirname(__file__), f"ui_{lang}.json"), encoding="utf-8") as f:
        return json.load(f)


# Interface strings: {Italian text: translation}. Used by the page template and by static/js/core.js.
UI = {lang: _load_ui(lang) for lang in LANGS}


def ui_text(lang, text):
    return UI[lang].get(text, text)


# Messages from the API that the player can see.
MESSAGES = {
    "not_found": {"it": "Non trovato", "en": "Not found"},
    "scenario_not_found": {"it": "Scenario non trovato", "en": "Scenario not found"},
    "code_not_found": {"it": "Codice non trovato. Controlla di averlo scritto giusto.", "en": "Code not found. Check that you typed it correctly."},
    "bad_save": {"it": "File di salvataggio non valido.", "en": "Invalid save file."},
    "no_link": {"it": "Nessun link", "en": "No link"},
    "unavailable": {"it": "Non disponibile", "en": "Not available"},
    "link_not_found": {"it": "Link non trovato", "en": "Link not found"},
    "story_not_found": {"it": "Storia non trovata", "en": "Story not found"},
    "bad_node": {"it": "Nodo non valido", "en": "Invalid step"},
    "bad_choice": {"it": "Scelta non valida", "en": "Invalid choice"},
    "bad_ending": {"it": "Finale non valido", "en": "Invalid ending"},
    "lesson_not_found": {"it": "Lezione non trovata", "en": "Lesson not found"},
    "bad_lang": {"it": "Lingua non supportata", "en": "Unsupported language"},
    "bad_name": {"it": "Usa solo lettere, spazi, apostrofi o trattini (massimo 30 caratteri).", "en": "Use only letters, spaces, apostrophes or hyphens (30 characters at most)."},
}

HINTS = {
    "attachment": {"it": "Guarda il nome dell'allegato: conta solo l'ultima estensione dopo l'ultimo punto.",
                   "en": "Look at the attachment's name: only the last extension after the last dot counts."},
    "email_phish": {"it": "I controlli tecnici sono puliti, ma controlla con attenzione il dominio nel link: leggilo da destra verso sinistra.",
                    "en": "The technical checks look clean, but look carefully at the domain in the link: read it from right to left."},
    "email_legit": {"it": "Verifica che mittente e link appartengano allo stesso dominio ufficiale e che non ci siano richieste urgenti.",
                    "en": "Check that the sender and the link belong to the same official domain and that there are no urgent requests."},
    "chat": {"it": "Guarda il numero del mittente: lo conosci? Poi tocca il link per vedere dove porta davvero.",
             "en": "Look at the sender's number: do you know it? Then tap the link to see where it really goes."},
    "other": {"it": "Chiediti: me lo aspettavo? Mi mette fretta? Mi chiede soldi o dati?",
              "en": "Ask yourself: was I expecting this? Is it rushing me? Is it asking for money or data?"},
}

EXPORT_NAME = {"it": "phished-progressi.json", "en": "phished-progress.json"}


def msg(key, lang):
    return MESSAGES[key][lang]
