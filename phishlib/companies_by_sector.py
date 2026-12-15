"""Aziende ed enti usati nei casi, raggruppati per settore (nomi e domini uguali in ogni lingua).

Ogni modello di caso sceglie l'azienda da un gruppo coerente con quello che racconta:
un pedaggio arriva da Telepass o Autostrade, non dall'INPS; una bolletta da un fornitore
di energia, non da una banca. I domini sono quelli reali delle aziende: nei casi di phishing
vengono sempre contraffatti (vedi scenario_generator_it.squat), mai usati come esca.
"""

COURIERS = [("SDA", "sda.it"), ("BRT", "brt.it"), ("GLS", "gls-italy.com"), ("DHL", "dhl.com"), ("Poste Italiane", "poste.it"),
            ("UPS", "ups.com"), ("FedEx", "fedex.com"), ("Amazon Logistics", "amazon.it"), ("InPost", "inpost.it"),
            ("TNT", "tnt.com"), ("Packlink", "packlink.it"), ("Paack", "paack.co")]

BANKS = [("Intesa Sanpaolo", "intesasanpaolo.com"), ("UniCredit", "unicredit.it"), ("BancoPosta", "poste.it"),
         ("Fineco", "fineco.it"), ("N26", "n26.com"), ("Revolut", "revolut.com"), ("BNL", "bnl.it"), ("Banco BPM", "bancobpm.it"),
         ("Mediolanum", "bancamediolanum.it"), ("Hype", "hype.it"), ("PostePay", "postepay.it"), ("Satispay", "satispay.com"),
         ("Nexi", "nexi.it"), ("PayPal", "paypal.com"),
         ("BPER Banca", "bper.it"), ("Crédit Agricole", "credit-agricole.it"), ("Monte dei Paschi", "mps.it"), ("ING", "ing.it"),
         ("Widiba", "widiba.it"), ("CheBanca!", "chebanca.it"), ("Banca Sella", "sella.it"), ("Wise", "wise.com"),
         ("bunq", "bunq.com"), ("illimity", "illimity.com"), ("Buddybank", "buddybank.com")]

# Enti e servizi pubblici, divisi per quello che fanno davvero.
TAX = [("Agenzia delle Entrate", "agenziaentrate.gov.it"), ("INPS", "inps.it"),
       ("Agenzia Entrate-Riscossione", "agenziaentrateriscossione.gov.it"), ("PagoPA", "pagopa.gov.it")]
TOLL = [("Telepass", "telepass.com"), ("Autostrade per l'Italia", "autostrade.it"), ("UnipolMove", "unipolmove.it"),
        ("ANAS", "stradeanas.it")]
FINES = [("PagoPA", "pagopa.gov.it"), ("Comune di Milano", "comune.milano.it"), ("Comune di Roma", "comune.roma.it"),
         ("Comune di Torino", "comune.torino.it"), ("Comune di Napoli", "comune.napoli.it"), ("ACI", "aci.it"),
         ("Agenzia Entrate-Riscossione", "agenziaentrateriscossione.gov.it")]
# Il gruppo storico usato dagli SMS "gov": resta per compatibilità con i vecchi modelli.
GOV = [("INPS", "inps.it"), ("Agenzia delle Entrate", "agenziaentrate.gov.it"), ("Telepass", "telepass.com"),
       ("Autostrade per l'Italia", "autostrade.it"), ("ACI", "aci.it"), ("Motorizzazione Civile", "ilportaledellautomobilista.it")]

TELCO = [("TIM", "tim.it"), ("Vodafone", "vodafone.it"), ("WindTre", "windtre.it"), ("Iliad", "iliad.it"), ("Fastweb", "fastweb.it"),
         ("ho. Mobile", "ho-mobile.it"), ("Very Mobile", "verymobile.it"), ("Kena Mobile", "kenamobile.it"),
         ("PosteMobile", "postemobile.it"), ("CoopVoce", "coopvoce.it")]
STREAM = [("Netflix", "netflix.com"), ("Spotify", "spotify.com"), ("Disney+", "disneyplus.com"), ("DAZN", "dazn.com"),
          ("Prime Video", "primevideo.com"), ("NOW", "nowtv.it"), ("Sky", "sky.it"), ("Paramount+", "paramountplus.com"),
          ("YouTube Premium", "youtube.com"), ("Apple TV+", "apple.com")]
SHOP = [("Amazon", "amazon.it"), ("Zalando", "zalando.it"), ("eBay", "ebay.it"), ("IKEA", "ikea.com"), ("Decathlon", "decathlon.it"),
        ("MediaWorld", "mediaworld.it"), ("Unieuro", "unieuro.it"), ("Shein", "shein.com"), ("Temu", "temu.com"),
        ("AliExpress", "aliexpress.com"), ("Esselunga", "esselunga.it"), ("Carrefour", "carrefour.it"), ("Lidl", "lidl.it"),
        ("Leroy Merlin", "leroymerlin.it"), ("laFeltrinelli", "lafeltrinelli.it"), ("Sephora", "sephora.it")]
UTIL = [("Enel Energia", "enel.it"), ("Eni Plenitude", "eniplenitude.com"), ("A2A Energia", "a2aenergia.eu"), ("Edison", "edison.it"),
        ("Hera", "gruppohera.it"), ("Iren", "iren.it"), ("Acea", "acea.it"), ("Sorgenia", "sorgenia.it"), ("Engie", "engie.it")]
SOCIAL = [("Facebook", "facebook.com"), ("Instagram", "instagram.com"), ("TikTok", "tiktok.com"), ("Snapchat", "snapchat.com"),
          ("X", "x.com"), ("LinkedIn", "linkedin.com"), ("Telegram", "telegram.org")]
TRAVEL = [("Booking.com", "booking.com"), ("Airbnb", "airbnb.it"), ("Trenitalia", "trenitalia.com"), ("Italo", "italotreno.it"),
          ("Ryanair", "ryanair.com"), ("ITA Airways", "ita-airways.com"), ("easyJet", "easyjet.com"), ("Wizz Air", "wizzair.com"),
          ("FlixBus", "flixbus.it"), ("Volotea", "volotea.com")]
RAIL = [("Trenitalia", "trenitalia.com"), ("Italo", "italotreno.it"), ("FlixBus", "flixbus.it"), ("Trenord", "trenord.it")]
FLIGHTS = [("Ryanair", "ryanair.com"), ("ITA Airways", "ita-airways.com"), ("easyJet", "easyjet.com"), ("Wizz Air", "wizzair.com"),
           ("Volotea", "volotea.com"), ("Lufthansa", "lufthansa.com")]
STAY = [("Booking.com", "booking.com"), ("Airbnb", "airbnb.it"), ("Expedia", "expedia.it"), ("Hotels.com", "hotels.com")]
FOOD = [("Glovo", "glovoapp.com"), ("Just Eat", "justeat.it"), ("Deliveroo", "deliveroo.it"), ("Uber Eats", "ubereats.com"),
        ("Too Good To Go", "toogoodtogo.com")]
TECH = [("Microsoft", "microsoft.com"), ("Apple", "apple.com"), ("Google", "google.com"), ("Samsung", "samsung.com"),
        ("Norton", "norton.com"), ("McAfee", "mcafee.com"), ("Dropbox", "dropbox.com")]
STORAGE = [("iCloud", "apple.com"), ("Google One", "google.com"), ("OneDrive", "microsoft.com"), ("Dropbox", "dropbox.com")]
CRYPTO = [("Coinbase", "coinbase.com"), ("Binance", "binance.com"), ("Kraken", "kraken.com"), ("Young Platform", "youngplatform.com"),
          ("Crypto.com", "crypto.com"), ("Bitpanda", "bitpanda.com")]
HEALTH = [("Ministero della Salute", "salute.gov.it"), ("Fascicolo Sanitario", "fascicolosanitario.gov.it"),
          ("Sistema Tessera Sanitaria", "sistemats.it")]
GAMES = [("Steam", "steampowered.com"), ("PlayStation", "playstation.com"), ("Xbox", "xbox.com"), ("Nintendo", "nintendo.com"),
         ("Epic Games", "epicgames.com"), ("Roblox", "roblox.com")]
INSURE = [("Generali", "generali.it"), ("Allianz", "allianz.it"), ("UnipolSai", "unipolsai.it"), ("AXA", "axa.it"),
          ("Prima Assicurazioni", "prima.it"), ("Zurich", "zurich.it")]
PARKING = [("EasyPark", "easypark.it"), ("MyCicero", "mycicero.it"), ("Telepass", "telepass.com"), ("ATM Milano", "atm.it"),
           ("Roma Mobilità", "romamobilita.it"), ("GTT Torino", "gtt.to.it")]
EV = [("Enel X Way", "enelxway.com"), ("Be Charge", "bec.energy"), ("Free To X", "freetox.it"), ("Ionity", "ionity.eu"),
      ("Plenitude On The Road", "eniplenitude.com")]
MOBILITY = [("Lime", "li.me"), ("Dott", "ridedott.com"), ("Bird", "bird.co"), ("Bolt", "bolt.eu"), ("Free Now", "free-now.com")]
SIGN = [("DocuSign", "docusign.com"), ("Adobe Acrobat Sign", "adobe.com"), ("Microsoft SharePoint", "microsoft.com"),
        ("Google Drive", "google.com"), ("WeTransfer", "wetransfer.com"), ("Dropbox", "dropbox.com")]
LOANS = [("Findomestic", "findomestic.it"), ("Agos", "agos.it"), ("Compass", "compass.it"), ("Klarna", "klarna.com"),
         ("Scalapay", "scalapay.com"), ("Younited", "younited-credit.com")]
WHATSAPP = [("WhatsApp", "whatsapp.com")]

POOLS = {
    "courier": COURIERS, "bank": BANKS, "gov": GOV, "tax": TAX, "toll": TOLL, "fines": FINES, "telco": TELCO,
    "stream": STREAM, "shop": SHOP, "util": UTIL, "social": SOCIAL, "travel": TRAVEL, "rail": RAIL, "flights": FLIGHTS,
    "stay": STAY, "food": FOOD, "tech": TECH, "storage": STORAGE, "crypto": CRYPTO, "health": HEALTH, "games": GAMES,
    "insure": INSURE, "parking": PARKING, "ev": EV, "mobility": MOBILITY, "sign": SIGN, "loans": LOANS, "whatsapp": WHATSAPP,
}

# Aziende aggiunte alle email: (nome, dominio, categoria). Le categorie sono quelle di email_templates_it.CATS.
EXTRA_COMPANIES = [
    ("BPER Banca", "bper.it", "bank"), ("Crédit Agricole", "credit-agricole.it", "bank"), ("Monte dei Paschi", "mps.it", "bank"),
    ("ING", "ing.it", "bank"), ("Widiba", "widiba.it", "bank"), ("CheBanca!", "chebanca.it", "bank"), ("Banca Sella", "sella.it", "bank"),
    ("Wise", "wise.com", "pay"), ("bunq", "bunq.com", "bank"), ("Klarna", "klarna.com", "pay"), ("Scalapay", "scalapay.com", "pay"),
    ("Coinbase", "coinbase.com", "pay"), ("Binance", "binance.com", "pay"), ("Findomestic", "findomestic.it", "pay"),
    ("Temu", "temu.com", "shop"), ("AliExpress", "aliexpress.com", "shop"), ("Esselunga", "esselunga.it", "shop"),
    ("Carrefour", "carrefour.it", "shop"), ("Lidl", "lidl.it", "shop"), ("Leroy Merlin", "leroymerlin.it", "shop"),
    ("laFeltrinelli", "lafeltrinelli.it", "shop"), ("Sephora", "sephora.it", "shop"), ("Etsy", "etsy.com", "shop"),
    ("NOW", "nowtv.it", "stream"), ("Sky", "sky.it", "stream"), ("Paramount+", "paramountplus.com", "stream"),
    ("YouTube Premium", "youtube.com", "stream"), ("Audible", "audible.it", "stream"), ("Canva", "canva.com", "cloud"),
    ("Notion", "notion.so", "cloud"), ("Samsung", "samsung.com", "cloud"), ("Norton", "norton.com", "cloud"),
    ("X", "x.com", "social"), ("Snapchat", "snapchat.com", "social"), ("Telegram", "telegram.org", "social"),
    ("ho. Mobile", "ho-mobile.it", "telco"), ("Very Mobile", "verymobile.it", "telco"), ("Kena Mobile", "kenamobile.it", "telco"),
    ("PosteMobile", "postemobile.it", "telco"), ("Sky Wifi", "sky.it", "telco"),
    ("Hera", "gruppohera.it", "util"), ("Iren", "iren.it", "util"), ("Acea", "acea.it", "util"), ("Sorgenia", "sorgenia.it", "util"),
    ("Engie", "engie.it", "util"),
    ("TNT", "tnt.com", "courier"), ("InPost", "inpost.it", "courier"), ("Packlink", "packlink.it", "courier"),
    ("easyJet", "easyjet.com", "travel"), ("Wizz Air", "wizzair.com", "travel"), ("FlixBus", "flixbus.it", "travel"),
    ("Expedia", "expedia.it", "travel"), ("Volotea", "volotea.com", "travel"), ("Lufthansa", "lufthansa.com", "travel"),
    ("PagoPA", "pagopa.gov.it", "gov"), ("Agenzia Entrate-Riscossione", "agenziaentrateriscossione.gov.it", "gov"),
    ("Comune di Milano", "comune.milano.it", "gov"),
    ("Uber Eats", "ubereats.com", "food"), ("Too Good To Go", "toogoodtogo.com", "food"), ("Free Now", "free-now.com", "food"),
    ("Steam", "steampowered.com", "game"), ("PlayStation", "playstation.com", "game"), ("Xbox", "xbox.com", "game"),
    ("Nintendo", "nintendo.com", "game"), ("Epic Games", "epicgames.com", "game"), ("Roblox", "roblox.com", "game"),
    ("Generali", "generali.it", "insure"), ("Allianz", "allianz.it", "insure"), ("UnipolSai", "unipolsai.it", "insure"),
    ("AXA", "axa.it", "insure"), ("Prima Assicurazioni", "prima.it", "insure"), ("Zurich", "zurich.it", "insure"),
]
