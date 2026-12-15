"""English version of academy_lessons_it.py: short lessons with quizzes.

Ids, levels, minutes and quiz answers must match the Italian file (tests/test_languages_it_en.py checks this).
"""
from .academy_lessons_it import _q

LESSONS = [
    {
        "id": "l1", "emoji": "🎣", "level": 1, "minutes": 3,
        "title": "What phishing is",
        "summary": "The bait, the hook and the fish: how an attack works from start to finish.",
        "cards": [
            {"h": "Bait cast at everyone", "p": "Phishing is a fake message that pretends to come from a person or a company you trust. Its goal is to get you to do something: click, pay, open a file or reveal data."},
            {"h": "The three parts of every attack", "p": "1) The bait: a believable message. 2) The hook: a link, an attachment or a request. 3) The goal: stealing credentials or money, or installing malware."},
            {"h": "Not just email", "p": "Today phishing also arrives by text message (smishing), phone call (vishing), chat and QR code (quishing). The channel changes, the technique doesn't."},
            {"h": "Why it works", "p": "It doesn't exploit flaws in computers but in people: haste, fear, curiosity, the wish to help. The attacker forces you to decide in a few seconds."},
        ],
        "quiz": [
            _q("What is the main goal of a phishing attack?",
               ["To slow down your computer", "To get you to take an action that benefits the attacker", "To show you ads", "To update your software"], 1,
               "Phishing aims to get you to click, pay, open a file or reveal data."),
            _q("A scam text message pretending to be a courier is called:",
               ["Vishing", "Quishing", "Smishing", "Pharming"], 2,
               "SMS + phishing = smishing."),
        ],
    },
    {
        "id": "l2", "emoji": "✉️", "level": 1, "minutes": 4,
        "title": "Reading the sender carefully",
        "summary": "The name you see can be made up. The address, the Reply-To and the headers tell you more.",
        "cards": [
            {"h": "Display name vs address", "p": "Anyone can type 'Poste Italiane' as a name. What matters is the real address between the angle brackets: alert@micros0ft-verify.com is not Microsoft."},
            {"h": "After the @", "p": "Read the domain letter by letter. Watch out for zeros instead of 'o', 'rn' instead of 'm', hyphens and words like verify, support, security."},
            {"h": "Reply-To: where your answer goes", "p": "The sender may look like a colleague, but replies can end up at the attacker's Gmail address. Check before answering a sensitive request."},
            {"h": "SPF, DKIM, DMARC", "p": "These are technical checks. FAIL is a big clue. PASS, on the other hand, guarantees nothing: a lookalike domain created by the attacker can pass every test."},
        ],
        "quiz": [
            _q("Which sender is the most suspicious?",
               ["noreply@github.com", "alert@micros0ft-verify-login.com", "no-reply@slack.com", "hr@acmecorp.it"], 1,
               "The zero instead of the 'o' and the extra words reveal a typosquat."),
            _q("SPF, DKIM and DMARC all show PASS. What can you say?",
               ["The message is definitely legitimate", "The sender matches its domain, but the domain could belong to the attacker", "The link is safe", "The attachment is safe"], 1,
               "The checks verify the declared domain, not its intentions."),
            _q("What does the Reply-To field show?",
               ["The sending server", "Where your reply will go", "The attachment type", "The time"], 1,
               "It's the address that receives your reply, often different from the sender in BEC scams."),
        ],
    },
    {
        "id": "l3", "emoji": "🔗", "level": 1, "minutes": 4,
        "title": "Links: find the real domain",
        "summary": "Read an address from right to left, up to the first slash.",
        "cards": [
            {"h": "Anatomy of an address", "p": "In https://accounts.google.com/signin there is: the protocol (https), the subdomain (accounts), the domain (google.com) and the path (/signin). The domain decides who controls the site."},
            {"h": "The first-slash rule", "p": "Look at what comes before the first '/' after https://. The last two words of that part (e.g. google.com) are the real owner."},
            {"h": "The subdomain trick", "p": "login.paypal.com.verify-account.net looks like PayPal, but the domain is verify-account.net. The attacker only used 'paypal.com' as a subdomain."},
            {"h": "Nothing after the question mark counts", "p": "Everything after '?' is a parameter. An address like https://fake-site.com/?redirect=https://bank.it shows the real name only to distract you."},
        ],
        "quiz": [
            _q("What is the real domain of https://login.paypal.com.verify-account.net/id ?",
               ["paypal.com", "login.paypal.com", "verify-account.net", "id"], 2,
               "Before the first slash, the last two words are 'verify-account.net'."),
            _q("Does the padlock in the browser mean the site is trustworthy?",
               ["Yes, always", "No: it only means the connection is encrypted", "Yes, if it's green", "Only on .com sites"], 1,
               "Phishing sites can have HTTPS too."),
        ],
    },
    {
        "id": "l4", "emoji": "🧠", "level": 1, "minutes": 3,
        "title": "The psychology of deception",
        "summary": "The emotional levers scammers use most often.",
        "cards": [
            {"h": "Urgency", "p": "'Within 2 hours', 'today', 'final notice'. The short deadline stops you from checking."},
            {"h": "Fear", "p": "A blocked account, a fine, a lost refund, unauthorized access. When you're afraid, you click without thinking."},
            {"h": "Authority", "p": "Your boss, the bank, the tax office. We are used to obeying authority figures."},
            {"h": "Curiosity and greed", "p": "A prize, a refund, a 'confidential document'. Tempting promises lower your guard."},
        ],
        "quiz": [
            _q("A message says: 'You have 60 minutes to confirm or your account will be closed'. Which lever does it use?",
               ["Curiosity", "Urgency and fear", "Greed", "None"], 1,
               "The countdown creates panic and stops you from checking."),
            _q("What should you do when you feel strong pressure to decide right away?",
               ["Act quickly", "Stop and check on another channel", "Reply immediately", "Forward it to everyone"], 1,
               "The pressure is the signal: stop and check."),
        ],
    },
    {
        "id": "l5", "emoji": "📎", "level": 2, "minutes": 4,
        "title": "Dangerous attachments",
        "summary": "Double extensions, HTML files, macros and archives: what you should never open.",
        "cards": [
            {"h": "The last extension is what counts", "p": "invoice.pdf.exe is a program. Turn on file extensions on your computer so you can see them."},
            {"h": "Risky formats", "p": ".exe, .scr, .js, .lnk, .iso, .img, .html and .svg files sent by email are almost always best avoided. Word and Excel files with macros can be dangerous too."},
            {"h": "HTML smuggling", "p": "An .html attachment opens a fake sign-in page or builds a harmful file by itself in the browser, getting around security filters."},
            {"h": "Before opening", "p": "Were you expecting it? Is the sender reliable? If in doubt, ask in person or on internal chat before opening."},
        ],
        "quiz": [
            _q("Which file is the most suspicious?",
               ["Report_2026.pdf", "MSA-884_Countersigned.pdf.html", "Presentation.pptx", "Menu.png"], 1,
               "The last extension is .html: it is not a PDF."),
            _q("Why do filters sometimes fail to block an HTML attachment?",
               ["Because it's safe", "Because the content is only built in the browser", "Because it's small", "Because it's signed"], 1,
               "With HTML smuggling, the harmful content is generated on your computer."),
        ],
    },
    {
        "id": "l6", "emoji": "📱", "level": 2, "minutes": 4,
        "title": "Beyond email: texts, calls, chats and QR codes",
        "summary": "Smishing, vishing, WhatsApp scams and quishing.",
        "cards": [
            {"h": "Text messages and couriers", "p": "'Parcel on hold, pay €1.99'. The small amount is there to get you to enter your card details. Real couriers don't ask for payment through unknown links."},
            {"h": "Calls from the 'bank'", "p": "No bank asks for your PIN, password or OTP codes over the phone. Even if the number looks right, it can be faked: hang up and call back yourself."},
            {"h": "WhatsApp: 'Hi Mum'", "p": "An unknown number pretends to be a relative with a broken phone and asks for money. Call their old number or ask a question only the real person would know."},
            {"h": "QR codes", "p": "You can't read where they go. Be wary of stickers placed on top of other codes and of QR codes in unexpected emails. Check the address shown before opening it."},
        ],
        "quiz": [
            _q("A caller asks for the OTP code you just received. What do you do?",
               ["Read it out if they seem nice", "Hang up and call the official number", "Send it by chat", "Type it into a website"], 1,
               "Never share an OTP: whoever asks for it is trying to get into your account."),
            _q("What is quishing?",
               ["Phishing via QR code", "Phishing by voice", "Phishing via work email", "An antivirus"], 0,
               "QR + phishing = quishing."),
        ],
    },
    {
        "id": "l7", "emoji": "🕴️", "level": 3, "minutes": 5,
        "title": "Advanced attacks: BEC, AiTM and MFA fatigue",
        "summary": "Scams with no links, proxy sites that steal MFA too, and floods of notifications.",
        "cards": [
            {"h": "BEC: the boss asking for a transfer", "p": "No link, no attachment: just a believable text and a request for secrecy. Defence: a phone call to a known number before any out-of-process transfer."},
            {"h": "AiTM: the proxy that steals MFA", "p": "A page identical to the original forwards your credentials to the real site and copies the session cookie. The domain is the only clue: always check it."},
            {"h": "MFA fatigue", "p": "The attacker sends dozens of notifications until you approve one by mistake. Never approve a request you didn't start yourself."},
            {"h": "The best defence: passkeys", "p": "Passkeys only work on the real site, so a fake page can't use them. They are the strongest answer to these attacks."},
        ],
        "quiz": [
            _q("You get 15 MFA notifications you didn't request. What do you do?",
               ["Approve one to make them stop", "Don't approve, and report it: your password is compromised", "Ignore them without telling anyone", "Uninstall the app"], 1,
               "It means someone has your password: report it and change it."),
            _q("Why do passkeys resist phishing well?",
               ["They're longer", "They only work on the genuine site", "They're secret", "They don't use the internet"], 1,
               "They are tied to the real domain and can't be used on a fake page."),
        ],
    },
    {
        "id": "l8", "emoji": "🚒", "level": 2, "minutes": 4,
        "title": "If you clicked: what to do right away",
        "summary": "The emergency plan and the habits that protect you every day.",
        "cards": [
            {"h": "Don't panic", "p": "It happens to everyone, even experts. What counts is how quickly you react and report it."},
            {"h": "The first moves", "p": "1) Disconnect the device if you opened a file. 2) Change your password on the official site (typing the address yourself). 3) End active sessions. 4) Check forwarding rules and settings."},
            {"h": "Report it right away", "p": "Tell the IT team the time, the sender, the link and what you entered. Don't be embarrassed: every minute counts."},
            {"h": "Habits that protect you", "p": "A password manager, MFA or passkeys everywhere, automatic updates, backups. When you feel rushed, stop."},
        ],
        "quiz": [
            _q("You entered your password on a fake site. What is the first useful move?",
               ["Wait and see", "Change the password on the official site and tell IT", "Turn off the screen", "Just delete the email"], 1,
               "Change it right away and tell the people who can stop the attack."),
            _q("Why is reporting right away important?",
               ["To punish colleagues", "To block the campaign for everyone", "It isn't", "To earn points"], 1,
               "A quick report makes it possible to stop the same attack on others."),
        ],
    },
]
