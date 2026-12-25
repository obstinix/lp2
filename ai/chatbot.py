"""A rule-based support chatbot for a made-up supermarket. It matches keywords and learns nothing."""

import re

RULES = [
    ({"bye", "goodbye"}, "Thank you for visiting Smart Super Market. Have a nice day!"),
    ({"timings", "timing", "hours", "open", "close"}, "Our supermarket is open from 9 AM to 10 PM."),
    ({"offer", "offers", "discount", "discounts", "sale"}, "Yes, there is a 20 percent discount on grocery items."),
    ({"payment", "pay", "upi", "card", "cash", "debit", "credit"}, "We accept cash, UPI, credit and debit cards, and net banking."),
    ({"delivery", "deliver"}, "Home delivery is free within 5 kilometers."),
    ({"contact", "support", "email", "phone"}, "You can contact us at support@smartmarket.example"),
    ({"vegetable", "vegetables", "fruit", "fruits", "dairy", "products", "sell"}, "We have groceries, fresh vegetables, fruits, dairy products and household items."),
    ({"thanks", "thank"}, "You're welcome! Happy to help."),
    ({"hi", "hello", "hey", "morning", "evening"}, "Hello! How can I help you today?"),
]
UNKNOWN = "Sorry, I didn't understand that. Try asking about opening hours, products, offers, payment or delivery."


def reply(message):
    """Answers with the rule that shares the most words with the message. Earlier rules win ties."""
    words = set(re.findall(r"[a-z]+", message.lower()))
    keywords, answer = max(RULES, key=lambda rule: len(words & rule[0]))
    return answer if words & keywords else UNKNOWN


if __name__ == "__main__":
    print("Type 'bye' to leave.")
    message = ""
    while "bye" not in message.lower():
        try:
            message = input("You: ")
        except EOFError:
            break
        print("Bot:", reply(message))
