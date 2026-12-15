"""English version of link_lab_challenges_it.py: Link Lab, find the real domain and decide if it's safe.

Ids, parts, domain index and the safe flag must match the Italian file, so answers are the
same in both languages (tests/test_languages_it_en.py checks this). Only context and why are translated.
"""
from .link_lab_challenges_it import LINKS as _IT

_TEXT = {
    "k1": ("'GitHub' email: check your SSH keys.",
           "The domain is github.com and the path is a settings page. No tricks."),
    "k2": ("'PayPal' text: confirm your identity.",
           "The domain is paypa1-account-update.com: there's a number 1 instead of an l, and it uses unencrypted HTTP."),
    "k3": ("'Microsoft' email: sign in to remove the block.",
           "The real domain is verifica-accesso.net. 'login.microsoft.com.' is just a subdomain chosen by the attacker."),
    "k4": ("'Slack' notice: new sign-in to your workspace.",
           "The domain is slack.com. 'acmecorp' is your workspace's subdomain."),
    "k5": ("'Okta' email: migrate your MFA token.",
           "The domain is okta-sso-acmecorp.com. Okta's real address only appears after the '?' to fool you."),
    "k6": ("Courier email: track your shipment.",
           "The domain is dhl.com. 'www' is an ordinary subdomain."),
    "k7": ("Text: pay €2.99 in customs fees.",
           "A domain unrelated to DHL, a .net ending, HTTP and a request for card details."),
    "k8": ("'Google' email: shared document.",
           "The domain is google.com. 'docs' is the official subdomain for Google Docs."),
    "k9": ("'Agenzia delle Entrate' (Italian tax office) email: tax refund.",
           "The domain is rimborso-fiscale.top. The agency's name is just a subdomain added to deceive you."),
    "k10": ("'Amazon' newsletter: order shipped.",
            "The domain is amazon.it. The path leads to the order details."),
    "k11": ("Message: 'Intesa Sanpaolo' has blocked your card.",
            "The name is written with a '1' instead of an 'l' and contains words like 'sicurezza' (security): it's a third-party domain."),
    "k12": ("'Spotify' email: payment receipt.",
            "The domain is spotify.com. 'accounts' is one of the company's subdomains."),
    "k13": ("Chat: 'Look at this photo of you!'",
            "A shortened link hides where it goes: from an unexpected chat it's a real risk."),
    "k14": ("'Poste Italiane' email: confirm your top-up.",
            "The domain is poste.it, the official site. The path leads to the private area."),
}

LINKS = [{**item, "context": _TEXT[item["id"]][0], "why": _TEXT[item["id"]][1]} for item in _IT]
