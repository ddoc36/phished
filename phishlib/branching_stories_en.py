"""English version of branching_stories_it.py: branching simulations where your choices have consequences.

Story ids, node ids, links between nodes, points and stars must match the Italian file
(tests/test_languages_it_en.py checks this).
"""
from .branching_stories_it import _c, _end

STORIES = {
    "clicked": {
        "id": "clicked", "emoji": "💥", "level": 2, "minutes": 3,
        "title": "I entered my password!",
        "summary": "Two minutes ago you entered your credentials on a fake page. What do you do now?",
        "intro": "It's 10:42. You clicked a link in an 'urgent' email and entered your email and password. Then you noticed the address was strange. Your heart is racing.",
        "start": "n1",
        "nodes": {
            "n1": {
                "title": "The first minute",
                "text": "The page reloaded to the home page of a normal website. No error. What do you do first?",
                "choices": [
                    _c("I close the tab and pretend nothing happened", "e_bad", -30, "Whoever stole the password can get in right away. Ignoring the problem gives them time."),
                    _c("I go to the official site by typing the address myself and change my password", "n2", 30, "Great move: typing the address yourself avoids further traps and makes the stolen password useless."),
                    _c("I turn off the computer and go to lunch", "n_off", -10, "Turning it off doesn't help: the password is already in the wrong hands."),
                ],
            },
            "n_off": {
                "title": "Still in time",
                "text": "When you get back, you remember the email. Meanwhile, the attacker has had an hour's head start. What do you do now?",
                "choices": [
                    _c("I change my password on the official site and tell IT", "n2", 15, "Better late than never: now the damage can be limited."),
                    _c("I wait to see if anything happens", "e_bad", -25, "Attackers act quietly: they often create forwarding rules to steal your mail."),
                ],
            },
            "n2": {
                "title": "Password changed",
                "text": "The new password is set. But the attacker may already have an active session or have changed your settings. What do you check?",
                "choices": [
                    _c("I end all active sessions and check forwarding rules and connected apps", "n3", 30, "Perfect: anyone already inside gets kicked out and can't leave a door open."),
                    _c("I think that's enough", "e_ok", -5, "You were quick, but active sessions and possible hidden rules are still open."),
                ],
            },
            "n3": {
                "title": "Reporting",
                "text": "The account is cleaned up. Now you have to decide whether to involve IT.",
                "choices": [
                    _c("I report it right away with the time, sender and link", "e_great", 40, "Exactly: your report makes it possible to block the domain and warn your colleagues."),
                    _c("I'll wait until Monday, I don't want to bother anyone", "e_ok", -10, "Meanwhile the same email can hit other people. Reporting right away is always better."),
                ],
            },
            "e_bad": _end(1, "The attacker got in",
                          "A few hours later the attacker read your mail and sent emails from your account. Lesson: every minute counts, and ignoring it is never a good choice."),
            "e_ok": _end(2, "Damage limited",
                         "You got away with it, but you could have done more. Lesson: changing the password is only the first step; you also need to end sessions and report it."),
            "e_great": _end(3, "A professional response",
                            "You stopped the attack in under an hour and protected your colleagues. Lesson: react quickly, methodically and without shame."),
        },
    },
    "ceo": {
        "id": "ceo", "emoji": "💼", "level": 2, "minutes": 3,
        "title": "The boss asks for a transfer",
        "summary": "An urgent, confidential request from the CEO. Trust it or check it?",
        "intro": "It's 11:20. An email arrives from 'Richard Vance (CEO)': he's in a confidential meeting and asks you for an urgent transfer to a new supplier by 1pm. He wants complete discretion.",
        "start": "n1",
        "nodes": {
            "n1": {
                "title": "The request",
                "text": "The email says: 'Reply here and I'll send you the IBAN. Don't call me, I'm in a meeting. Keep this between us.' What do you do?",
                "choices": [
                    _c("I reply right away: the boss is always right", "n_reply", -30, "Replying confirms to the attacker that you're an available target."),
                    _c("I check the sender and the Reply-To", "n2", 20, "Great habit: checking the real address is the first step."),
                    _c("I call the CEO on a number I already know", "n3", 40, "That's the best move: an out-of-band check takes the scam apart in seconds."),
                ],
            },
            "n_reply": {
                "title": "The IBAN arrives",
                "text": "The attacker replies with a foreign IBAN and reminds you of the 1pm deadline. What do you do?",
                "choices": [
                    _c("I make the transfer", "e_bad", -50, "The money has gone to the scammers' account. Getting it back is almost impossible."),
                    _c("I stop and call the CEO on the internal number", "n3", 25, "You stopped in time: better late than never."),
                ],
            },
            "n2": {
                "title": "The Reply-To is suspicious",
                "text": "The sender looks internal but the Reply-To is a Gmail address, and the Return-Path is an outside server. What do you conclude?",
                "choices": [
                    _c("It might just be a technical problem", "e_ok", -10, "The clues point to a scam: don't play them down."),
                    _c("It's a BEC attempt: I check with the CEO on the internal number", "n3", 25, "Perfect: the technical clues and the context point the same way."),
                ],
            },
            "n3": {
                "title": "The CEO knows nothing",
                "text": "The CEO answers the call: he didn't write any email. What's the next step?",
                "choices": [
                    _c("I report the email to the security team and warn the finance department", "e_great", 40, "That way you block the campaign and also protect the people who work in finance."),
                    _c("I delete the email and move on", "e_ok", -5, "You avoided the damage but didn't warn anyone: other colleagues could fall into the trap."),
                ],
            },
            "e_bad": _end(1, "Transfer lost",
                          "The money is gone. Lesson: no deadline justifies skipping the procedure. Always check before paying."),
            "e_ok": _end(2, "A near miss",
                         "You avoided the scam, but without a method. Lesson: always report it and check through an independent channel."),
            "e_great": _end(3, "Scam foiled",
                            "You checked out of band and reported it. Lesson: a request outside normal procedure is the warning sign."),
        },
    },
    "bank": {
        "id": "bank", "emoji": "📞", "level": 1, "minutes": 3,
        "title": "The call from the 'bank'",
        "summary": "A friendly agent tells you there's a suspicious transaction on your account.",
        "intro": "It's 18:05. The phone rings: the number really looks like your bank's. A calm voice introduces himself as 'Marco, fraud department'.",
        "start": "n1",
        "nodes": {
            "n1": {
                "title": "The suspicious transaction",
                "text": "'We have stopped a €1,850 transfer abroad. To cancel it I need to verify your identity. Can you confirm the code you're about to receive?'",
                "choices": [
                    _c("I read him the code: I want to cancel the transfer", "e_bad", -50, "That code actually authorized a real transfer. A bank never asks for an OTP over the phone."),
                    _c("I say I'll call back myself and hang up", "n2", 40, "Exactly: the number shown can be faked, so calling back yourself is the only guarantee."),
                    _c("I ask for his employee ID number", "n_prove", 5, "It could be made up: it isn't real proof, and meanwhile you keep talking to him."),
                ],
            },
            "n_prove": {
                "title": "Growing pressure",
                "text": "'Employee ID 40291. Please hurry, you only have two minutes before the transfer goes through.' The voice becomes insistent.",
                "choices": [
                    _c("I read out the code just to be safe", "e_bad", -50, "Haste is the attacker's lever. Never give out an OTP."),
                    _c("I hang up and call the number on my card", "n2", 30, "The right choice, if a little late."),
                ],
            },
            "n2": {
                "title": "I call the bank back",
                "text": "You call the number on the back of your card. The real agent confirms that no fraud department has contacted you.",
                "choices": [
                    _c("I block the card and report the scam attempt", "e_great", 40, "Excellent: you closed the door and let the bank warn other customers."),
                    _c("I say thanks and hang up", "e_ok", 0, "You avoided the scam but didn't report the attempt."),
                ],
            },
            "e_bad": _end(1, "Account emptied",
                          "With the code, the attacker authorized a real transfer. Lesson: no bank asks for an OTP or PIN over the phone."),
            "e_ok": _end(2, "Scam avoided",
                         "Great instinct. On top of that, remember to report it: you help the bank protect other customers."),
            "e_great": _end(3, "Vishing defeated",
                            "You ended the call, checked on the official channel and reported it. A textbook response."),
        },
    },
}
