# GrabEx 🍱

GrabEx is a smart food redistribution platform designed to reduce food waste and connect surplus food providers with people in need.

The platform enables:

- Donors to list surplus food
- Recipients to browse and request food
- Delivery partners to complete deliveries and earn reward credits

Built using Flask, SQLite, HTML, CSS, and Jinja templates.

---

# Features

## Donor Module
- Add food listings
- Track active listings
- Auto-expiry of expired food
- Impact dashboard
- Profile settings

## Recipient Module
- Browse available food
- Request food instantly
- Track request status
- Manage profile settings

## Delivery Partner Module
- Accept delivery requests
- Mark deliveries as completed
- Earn reward credits
- Delivery history dashboard

---

# Tech Stack

- Python
- Flask
- SQLite
- HTML5
- CSS3
- Jinja2 Templates

---

# Project Structure

```text
GrabEx/
│
├── static/
│   ├── donor.css
│   ├── recipient.css
│   ├── partner.css
│   ├── signup.css
│   ├── login.css
│   └── style.css
│
├── templates/
│   ├── donor.html
│   ├── recipient.html
│   ├── partner.html
│   ├── donor_impact.html
│   ├── donor_settings.html
│   ├── recipient_requests.html
│   ├── recipient_settings.html
│   ├── partner_deliveries.html
│   ├── partner_rewards.html
│   ├── signup.html
│   ├── login.html
│   └── index.html
│
├── app.py
└── food.db
