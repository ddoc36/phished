"""English version of email_templates_it.py: long, realistic emails from real companies (used as teaching examples).

Keep this file in step with email_templates_it.py: the lists must have the same length and order, so the
same seed produces the same case in both languages (tests/test_languages_it_en.py checks this).
"""
from .scenario_building_blocks import EMAIL, HANDLE, P
from .email_templates_it import COMPANIES  # names and domains are the same in every language

# acct = what is "yours" for the user; kv = rows of the details box; teams = sender names
CATS = {
    "bank": {"acct": "your account", "formal": True, "teams": ["Security", "Customer Service", "Personal Area"],
             "kv": [("Account", "IT** **** **** **** **{last4}"), ("Channel", "Online banking"), ("Case", "{ticket}")]},
    "pay": {"acct": "your account", "formal": False, "teams": ["Security", "Support", "Payments"],
            "kv": [("Account", EMAIL), ("Card", "•••• {last4}"), ("Reference", "{ticket}")]},
    "shop": {"acct": "your account", "formal": False, "teams": ["Customer Service", "Orders", "Account Security"],
             "kv": [("Order", "no. {n}"), ("Date", "{date}"), ("Amount", "€{amount}")]},
    "stream": {"acct": "your subscription", "formal": False, "teams": ["Account", "Support", "Subscriptions"],
               "kv": [("Plan", "Standard"), ("Next renewal", "{date}"), ("Amount", "€{amount}")]},
    "cloud": {"acct": "your account", "formal": False, "teams": ["Account Security", "Account Team", "Support"],
              "kv": [("Account", EMAIL), ("Device", "{device}"), ("Reference", "{ticket}")]},
    "social": {"acct": "your profile", "formal": False, "teams": ["Security", "Support", "Help Center"],
               "kv": [("Profile", HANDLE), ("Device", "{device}"), ("Report", "{ticket}")]},
    "telco": {"acct": "your phone line", "formal": True, "teams": ["Customer Service", "Customer Area", "Billing"],
              "kv": [("Line", "+39 3** *** **{last2}"), ("Plan", "Giga Plus"), ("Amount", "€{amount}")]},
    "util": {"acct": "your energy supply", "formal": True, "teams": ["Customer Service", "Bills", "Customer Area"],
             "kv": [("Supply", "Electricity and gas"), ("Customer", "no. {n}"), ("Amount", "€{amount}")]},
    "courier": {"acct": "your shipment", "formal": False, "teams": ["Tracking", "Customer Service", "Shipping"],
                "kv": [("Shipment", "{code}"), ("Expected delivery", "{date}"), ("Service", "Standard")]},
    "travel": {"acct": "your booking", "formal": False, "teams": ["Bookings", "Customer Service", "Support"],
               "kv": [("Booking", "{code}"), ("Date", "{date}"), ("Amount", "€{amount}")]},
    "gov": {"acct": "your records", "formal": True, "teams": ["Online Services", "Notices", "Support"],
            "kv": [("Reference no.", "{n}"), ("Date", "{date}"), ("Status", "Pending")]},
    "food": {"acct": "your account", "formal": False, "teams": ["Support", "Orders", "Security"],
             "kv": [("Order", "no. {n}"), ("Date", "{date}"), ("Total", "€{amount}")]},
}

# ------------------------------------------------------------------ PHISHING
# loud = levels 0/1, calm = level 2. Each one: [p1, p2, p3]
PHISH = [
    {"key": "lock", "cats": None,
     "subject": "URGENT: your {brand} service will be suspended in {hours} hours",
     "calm_subject": "Security check on your {brand} account",
     "loud": ["Our fraud prevention system detected an unrecognized sign-in to {acct_s} with {brand}, made from {device} on {date} at {time}.",
              "To protect you, we have temporarily limited some features. If you do not confirm your identity within {hours} hours, the service will be permanently blocked and you will not be able to recover it.",
              "Verification takes less than two minutes. Just sign in with your credentials and review the security details linked to your account."],
     "calm": ["As part of our regular security review, we are updating the sign-in settings for {brand}.",
              "To complete the process, please confirm the security details linked to your account by the end of the week. If you have already done so, you can ignore this message.",
              "The check takes a few minutes and does not change any of your services."],
     "cta": "Verify account", "path": "/verify/access", "tech": "Credential theft with false urgency",
     "why": "The countdown is there to make you act without checking.",
     "tip": "Don't use sign-in links in urgent messages: open a new tab and type the official address yourself."},
    {"key": "payment", "cats": {"stream", "shop", "pay", "cloud", "telco", "util", "food", "social"},
     "subject": "Payment declined: update your {brand} payment method",
     "calm_subject": "Problem with the payment method linked to {brand}",
     "loud": ["We were unable to charge €{amount} to the payment method linked to your service. Your card may have expired or your details may be out of date.",
              "If you do not update your details right away, the service will be suspended and late fees of €{fee} may apply.",
              "Just enter your card details again on the dedicated page: the process is secure and takes a few seconds."],
     "calm": ["The attempt to charge €{amount} to the payment method linked to your service was not successful.",
              "This often happens when a card has been renewed. You can update your details on the page below within a few days to avoid any interruption.",
              "If you have already updated your payment method, there is nothing else to do."],
     "cta": "Update payment", "path": "/billing/update", "tech": "Payment data harvesting",
     "why": "A failed charge is a classic excuse to get your full card details.",
     "tip": "Check payments in the app or on a website you open yourself, not through links you receive."},
    {"key": "refund", "cats": {"shop", "stream", "pay", "travel", "telco", "util", "gov", "food", "bank"},
     "subject": "A €{amount} refund is waiting for you",
     "calm_subject": "Refund awaiting payment",
     "loud": ["After reviewing your invoices, we found that you were charged more than you owed. You are entitled to a refund of €{amount}.",
              "To pay out the amount we need to verify your card details. This request is only valid for {hours} hours, after which the refund will be cancelled.",
              "Fill in the online form with your card details and the amount will be credited within two business days."],
     "calm": ["We have issued a refund of €{amount} for one of your recent transactions. The payment is waiting for you to confirm your details.",
              "To complete the process, confirm the payment method you would like the refund sent to.",
              "The refund will appear on your statement within a few business days of confirmation."],
     "cta": "Get your refund", "path": "/refund/claim", "tech": "Fake refund (greed)",
     "why": "A refund you must 'claim' plays on greed: a real refund never needs your card details.",
     "tip": "Genuine refunds go back to the payment method you used, without you entering any details."},
    {"key": "unauth", "cats": {"bank", "pay", "shop", "stream", "cloud", "food"},
     "subject": "Suspicious activity: €{amount} transaction to confirm",
     "calm_subject": "Transaction to confirm on your {brand} account",
     "loud": ["A €{amount} transaction that does not match your usual activity was made from {device}. The amount has been put on hold.",
              "If you do not recognize the transaction you must cancel it now, otherwise it will be approved automatically in {hours} hours and the money cannot be recovered.",
              "Sign in with your credentials to cancel the transaction and protect your funds."],
     "calm": ["We recorded a €{amount} transaction awaiting confirmation, made from {device}.",
              "To avoid any interruption to your services, please confirm that you authorized it, or cancel it on the dedicated page.",
              "We are writing to you out of caution: in most cases a simple confirmation is enough."],
     "cta": "Review transaction", "path": "/security/review", "tech": "Suspicious transaction panic",
     "why": "The fear of losing money pushes you to sign in on the fake site to 'cancel' the transaction.",
     "tip": "To check suspicious transactions, open the official app yourself: don't use the link in the email."},
    {"key": "doc", "cats": {"cloud", "stream", "social", "gov"},
     "subject": "{colleague} shared a confidential document with you",
     "calm_subject": "{colleague} shared a file with you",
     "loud": ["{colleague} shared the file 'Salaries_2026.xlsx' with you via {brand}. The document is confidential and only available for a limited time.",
              "To open it you need to sign in with your {brand} account: the link expires in {hours} hours and the file cannot be recovered after that.",
              "If you cannot open the file, reply to this email and we will send you a new invitation."],
     "calm": ["{colleague} shared a document with you via {brand}. You can open it and comment directly in your browser.",
              "The invitation will stay valid for a few days. You may be asked to sign in with your account to view the file.",
              "You received this message because {colleague} entered your email address."],
     "cta": "Open document", "path": "/share/document", "tech": "Fake sharing invitation (curiosity)",
     "why": "Curiosity about a confidential file pushes you to sign in on a fake page.",
     "tip": "If you weren't expecting it, ask your colleague on another channel before opening it."},
    {"key": "mfa", "cats": {"cloud", "bank", "pay", "social"},
     "subject": "Action required: update your two-step verification",
     "calm_subject": "Moving your two-step verification methods",
     "loud": ["The two-step verification method for signing in to {brand} expires in {hours} hours. After that you will no longer be able to access your services.",
              "To avoid being locked out, you must register your device again and enter the code we will send you by text message.",
              "Just follow the guided steps: it will take less than three minutes."],
     "calm": ["We are moving two-step verification methods to a newer, more secure system.",
              "To keep signing in without interruption, please register your device again in the next few days.",
              "During the process you will receive a confirmation code on your phone number."],
     "cta": "Register device", "path": "/mfa/enroll", "tech": "Phishing to steal MFA",
     "why": "Requests to 're-register' MFA are bait to steal codes or sessions.",
     "tip": "MFA changes are only made from your settings, opened by you."},
    {"key": "terms", "cats": None,
     "subject": "Update to the {brand} terms of service",
     "calm_subject": "Changes to the {brand} terms of service",
     "loud": ["New terms of service take effect on the 1st of next month. To keep using {brand} you must accept them within {hours} hours.",
              "If you do not accept them, the service will be suspended and your data may be deleted.",
              "Sign in to read the new terms and confirm that you accept them."],
     "calm": ["We have updated the {brand} terms of service and privacy notice.",
              "The changes cover how we handle data and how we provide support. Please accept them by signing in to your account.",
              "If you keep using the service after the changes take effect, they will be considered accepted."],
     "cta": "Read and accept", "path": "/legal/accept", "tech": "Fake terms update",
     "why": "A 'mandatory update' is a common excuse to bring you to a fake sign-in page.",
     "tip": "Read real terms on the official website, without signing in through an email link."},
    {"key": "loyalty", "cats": {"shop", "stream", "travel", "food", "telco", "pay"},
     "subject": "You won! Your {brand} loyalty prize is waiting",
     "calm_subject": "Your {brand} loyalty reward is available",
     "loud": ["Congratulations! You have been selected as one of the most loyal {brand} customers and you have won a €{amount} voucher.",
              "The prize is reserved for you and expires in {hours} hours. To receive it, just confirm your details and pay a small €{fee} shipping fee.",
              "Click the button below to claim your voucher now."],
     "calm": ["Thank you for being a {brand} customer. As a thank-you, we have prepared a €{amount} voucher for you.",
              "To redeem it, confirm your details and your preferred payment method on the dedicated page.",
              "The voucher will remain available for a few weeks."],
     "cta": "Claim your prize", "path": "/prize/claim", "tech": "Fake prize with a fee to pay",
     "why": "Unexpected prizes with small fees are a way to get your card details.",
     "tip": "If you didn't enter a contest, you didn't win anything."},
    {"key": "delivery", "cats": {"courier", "shop"},
     "subject": "Shipment {code} on hold: €{fee} payment required",
     "calm_subject": "Update on your shipment {code}",
     "loud": ["The courier could not deliver your parcel because the address is incomplete. Shipment {code} is on hold at the depot.",
              "To reschedule delivery you must pay a €{fee} redelivery fee within {hours} hours. After that, the parcel will be returned to the sender.",
              "Pay online by card and choose your new delivery date."],
     "calm": ["Shipment {code} is on its way to your address, but some details need to be confirmed to complete delivery.",
              "You can choose a time slot and confirm your address on the tracking page. A small €{fee} contribution may be required.",
              "Once your details are confirmed, you will receive a message with the expected delivery time."],
     "cta": "Schedule delivery", "path": "/tracking/redelivery", "tech": "Fake delivery notice (smishing/phishing)",
     "why": "Small redelivery fees are a widespread lure: they are used to steal card details.",
     "tip": "Check the status on the courier's official website by typing in the tracking code yourself."},
]

# ----------------------------------------------------------------- LEGITIMATE
LEGIT = [
    {"key": "login", "cats": None, "subject": "New sign-in to your {brand} account",
     "p": ["We noticed a new sign-in to {acct_s} with {brand} from {device}.",
           "If this was you, there is nothing to do: this message is just for your information.",
           "If you don't recognize the sign-in, you can review recent activity and change your password in your security settings."],
     "kv": ["Dispositivo", "Data"], "label": "Check activity", "path": "/account/security", "tech": "Legitimate sign-in notice",
     "tip": "Genuine notices are calm, precise and link to the official domain."},
    {"key": "receipt", "cats": {"shop", "stream", "pay", "cloud", "food", "travel"}, "subject": "Receipt for your payment to {brand}",
     "p": ["Thank you for your payment of €{amount} to {brand}. The transaction was successful.",
           "You will find the details below. For your convenience, a PDF receipt is available in your personal area.",
           "Keep this message: you may need it if you contact support or request an invoice."],
     "kv": None, "label": "Go to receipts", "path": "/account/receipts", "tech": "Legitimate receipt",
     "tip": "If you really made a payment, the receipt is waiting for you on the same site: check it there."},
    {"key": "reset", "cats": None, "subject": "Did you ask to reset your {brand} password?",
     "p": ["We received a request to reset the password for {acct_a} with {brand}.",
           "If you made this request, use the button below within 60 minutes. After that, the link will no longer work.",
           "If it wasn't you, ignore this message: your password will not change and there is nothing else to do."],
     "kv": ["Dispositivo", "Data"], "label": "Reset password", "path": "/password/reset", "tech": "Legitimate password reset",
     "tip": "A reset you asked for is normal; if you didn't ask for it, ignore it and go to the site directly."},
    {"key": "summary", "cats": {"bank", "stream", "cloud", "social", "pay", "gov"}, "subject": "Your monthly {brand} activity summary",
     "p": ["Here is last month's activity summary for {acct_a} with {brand}.",
           "There is no suspicious activity and no action is needed from you.",
           "To see the full details, you can sign in to your personal area on the official website at any time."],
     "kv": None, "label": "Open summary", "path": "/account/summary", "tech": "Legitimate summary",
     "tip": "Informational messages with no requests or deadlines are usually trustworthy."},
    {"key": "bill", "cats": {"util", "telco"}, "subject": "Your new {brand} bill is available",
     "p": ["Your new bill for {acct_a} is available. The payment will be charged automatically to the method you chose.",
           "If your details are correct, there is nothing to do. You can still see a breakdown of your usage in your customer area.",
           "If you have questions about the amount, you can contact customer service using the official contacts on our website."],
     "kv": None, "label": "View bill", "path": "/customer-area/bills", "tech": "Legitimate bill",
     "tip": "Real bills can always be viewed by opening the app or website yourself, without links."},
    {"key": "shipped", "cats": {"shop", "courier", "food"}, "subject": "Your order {n} has shipped",
     "p": ["Good news: your order has been handed to the courier and will be delivered by the expected date.",
           "You can follow the shipment in real time on the tracking page. No extra payment is required.",
           "If you are not at home, the courier will leave a notice with instructions for collection."],
     "kv": ["Ordine", "Data"], "label": "Track shipment", "path": "/orders/tracking", "tech": "Legitimate shipping confirmation",
     "tip": "A shipment you really ordered never asks you to pay fees through a link."},
    {"key": "booking", "cats": {"travel", "food"}, "subject": "Confirmation of your booking {code}",
     "p": ["Thank you for choosing {brand}. Your booking is confirmed and you will find all the details below.",
           "We recommend saving this email: you may be asked for it at check-in or collection.",
           "You can change or cancel your booking in your personal area, according to the conditions shown."],
     "kv": None, "label": "Manage booking", "path": "/bookings/details", "tech": "Legitimate booking confirmation",
     "tip": "Real confirmations contain details you remember: if you didn't book, check on the official website."},
    {"key": "notice", "cats": {"gov", "bank", "telco", "util"}, "subject": "Information notice from {brand}",
     "p": ["We would like to let you know that we have updated some features of our online services. No action is required.",
           "The changes concern how pages are organized and how you access documents. Your data and settings remain the same.",
           "For more information, see the dedicated section on our official website."],
     "kv": None, "label": "See what's new", "path": "/news", "tech": "Legitimate information notice",
     "tip": "A message that asks for no data, money or urgent action is usually trustworthy."},
]


def _fits(tpl, cat):
    return tpl["cats"] is None or cat in tpl["cats"]


def pick_phish(rng, cat):
    return rng.choice([t for t in PHISH if _fits(t, cat)])


def pick_legit(rng, cat):
    return rng.choice([t for t in LEGIT if _fits(t, cat)])


def sender_name(rng, brand_name, cat):
    return f"{brand_name} {rng.choice(CATS[cat]['teams'])}"


def kv_rows(cat, v, tpl_kv=None):
    rows = CATS[cat]["kv"]
    if tpl_kv:
        # The keys are the same as in email_templates_it.py; only the labels shown are translated.
        base = {"Dispositivo": ("Device", v["device"]), "Data": ("Date", f"{v['date']}, {v['time']}"),
                "Ordine": ("Order", f"no. {v['n']}")}
        return [list(base[k]) for k in tpl_kv]
    return [[k, t.format(**v)] for k, t in rows]


def closing(level, formal):
    if level == 2 or formal:
        return "Kind regards,"
    return "Thanks,"


def footer(brand, formal):
    return (f"This is an automated message: please do not reply to it. "
            f"You received this email because your address is registered as a contact for {brand} services. "
            f"© 2026 {brand}. All rights reserved. We process your data in accordance with the GDPR.")


ASSIST = [
    "If you have questions or need help, our customer service team is available Monday to Friday, 8:00 to 20:00, and on Saturday mornings.",
    "If you have any doubts, see the Help section of our website or contact support from your personal area: our team usually replies within one business day.",
    "If you need a hand, you will find answers to the most common questions in our help center. Customer service can be reached from the app and the website.",
]
SECURE = [
    "Please remember that we will never ask for your password or your full card number by phone, text message or chat.",
    "For your security, use a long, different password for each service and turn on two-step verification whenever possible.",
    "To protect your data, we recommend checking your account activity regularly and keeping your browser and antivirus up to date.",
]


def compose(greet, paras, kv, closing_line, team, foot_text, cta_block, link_id="l2", extras=()):
    """Puts the blocks together in the usual order of a commercial email."""
    body = [P(greet), P(paras[0]), P(paras[1])]
    if kv:
        body.append({"type": "kv", "rows": kv})
    body.append(P(paras[2]))
    body.append(cta_block)
    for e in extras:
        body.append(P(e))
    body.append(P(closing_line))
    body.append({"type": "sig", "text": team})
    body.append({"type": "small", "text": foot_text})
    body.append({"type": "link", "label": "Privacy notice", "link": link_id, "small": True})
    return body


# ------------------------------------------------- categories added with the new companies (companies_by_sector.py)
from .email_templates_it import EXTRA_CATS  # noqa: E402

CATS["game"] = {"acct": "your account", "formal": False, "teams": ["Support", "Account Security", "Store"],
                "kv": [("Account", HANDLE), ("Wallet balance", "€{amount}"), ("Reference", "{ticket}")]}
CATS["insure"] = {"acct": "your policy", "formal": True, "teams": ["Customer Service", "Customer Area", "Claims"],
                  "kv": [("Policy", "no. {n}"), ("Expiry", "{date}"), ("Premium", "€{amount}")]}
for _t in PHISH + LEGIT:
    if _t["cats"] is not None:
        _t["cats"] = set(_t["cats"]) | EXTRA_CATS.get(_t["key"], set())
