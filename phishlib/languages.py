"""Languages: English (default) and Italian.

The player's choice is kept in a cookie. Every piece of content exists in both languages with
the same ids, so progress, save codes and scenario ids work the same whichever one is chosen.
"""
import json
import os
from types import SimpleNamespace

from . import (glossary_it as content_glossary, glossary_en as content_glossary_en, academy_lessons_it as content_lessons,
               academy_lessons_en as content_lessons_en, link_lab_challenges_it as content_links,
               link_lab_challenges_en as content_links_en, branching_stories_it as content_stories,
               branching_stories_en as content_stories_en, scenario_generator_it as generator,
               scenario_generator_en as generator_en, tutorial_case as tutorial)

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
    with open(os.path.join(os.path.dirname(__file__), f"interface_translations_{lang}.json"), encoding="utf-8") as f:
        return json.load(f)


# Interface strings: {Italian text: translation}. Used by the page template and by static/js/shared-helpers.js.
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
    "no_mistakes": {"it": "Non hai errori da ripassare: ottimo lavoro!", "en": "You have no mistakes to review: great work!"},
    "bad_name": {"it": "Usa solo lettere, spazi, apostrofi o trattini (massimo 30 caratteri).", "en": "Use only letters, spaces, apostrophes or hyphens (30 characters at most)."},
}

HINTS = {
    "attachment": {"it": "Guarda il nome dell'allegato: conta solo l'ultima estensione dopo l'ultimo punto.",
                   "en": "Look at the attachment's name: only the last extension after the last dot counts."},
    # Lo stesso indizio per tutte le email: non deve far capire se il caso è phishing o no.
    "email": {"it": "Leggi da destra verso sinistra il dominio del mittente e quello di ogni link: appartengono davvero all'azienda? Poi chiediti se il messaggio ti mette fretta o ti chiede dati.",
              "en": "Read the sender's domain and the domain of every link from right to left: do they really belong to the company? Then ask yourself whether the message rushes you or asks for your details."},
    "chat": {"it": "Guarda il numero del mittente: lo conosci? Poi tocca il link per vedere dove porta davvero.",
             "en": "Look at the sender's number: do you know it? Then tap the link to see where it really goes."},
    "other": {"it": "Chiediti: me lo aspettavo? Mi mette fretta? Mi chiede soldi o dati?",
              "en": "Ask yourself: was I expecting this? Is it rushing me? Is it asking for money or data?"},
}

EXPORT_NAME = {"it": "phished-progressi.json", "en": "phished-progress.json"}


def msg(key, lang):
    return MESSAGES[key][lang]
