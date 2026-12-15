# Decision Record

**Date:** 2026-12-15

**Title:** Show the owner's contact to logged-in users instead of a built-in chat

**Status:** Accepted

**Decision Maker:** Kateryna Moskaliuk

**Changes:** [Define MVP Scope for ShareFood](2026-05-22-MVP.md) — sections "Messaging System" and "Safety Requirements"

---

# Context

The MVP decision planned a built-in chat, so users would not need to share phone numbers.
The exact pickup address was meant to be shared later through that chat.

A chat is a large feature: messages, conversations, notifications, unread status, moderation.
It would take a lot of time before users can even arrange their first pick-up.

The goal of the MVP is to check if people will give away and collect food.
For that, users only need a simple way to contact each other.

---

# Decision

Instead of a chat, the owner writes **how to contact them** when posting a listing.

* It is a **free text** field: phone, email, WhatsApp, Viber, Telegram — anything.
* The field is **required** for new listings.
* It is **prefilled** from the owner's previous listing, so they only need to check it.
* Other users see it after pressing the **"Pick up"** button on a listing.
* **Only logged-in users** can see the contact. Guests are asked to log in.
* Users then arrange the pick-up **outside the platform**.

The rule "show only the district, not the exact address" stays the same.

---

# Consequences

## Positive

* Much faster to build than a chat.
* Users can arrange a pick-up right away.
* Owners decide themselves which contact to share.

## Negative

* Contact details are shared with every logged-in user, not with one person.
* Communication happens outside the platform, so we cannot moderate it.

## Risk reduction

* Contacts are hidden from guests and search engines (not sent in the page HTML).
* The form explains who will see the contact.
* The Privacy Policy describes that the contact is visible to registered users.

---

# Future

A built-in chat can be added later if the MVP shows that people use the platform
and want to keep their contacts private.
