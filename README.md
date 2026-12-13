# 🏨 AI Hotel Booking System

An AI-powered hotel booking web app built with **Streamlit**, **SQLite** and the **Groq LLM API**.
Users can search hotels by destination, category and price, book a room, get a booking reference, and chat with an AI assistant that knows the real hotels in the database.

---

## 📌 Table of Contents
1. [Features](#-features)
2. [Tech Stack](#-tech-stack)
3. [Project Structure](#-project-structure)
4. [How the App Works](#-how-the-app-works)
5. [Database Design](#-database-design)
6. [Step-by-Step Setup (Windows)](#-step-by-step-setup-windows)
7. [How to Use the App](#-how-to-use-the-app)
8. [How the AI Features Work](#-how-the-ai-features-work)
9. [Troubleshooting](#-troubleshooting)
10. [Future Improvements](#-future-improvements)
11. [Author](#-author)

---

## ✨ Features

| Page | What it does |
|------|--------------|
| **Book a Hotel** | Filter hotels by destination, category (Budget / 3-Star / 4-Star / 5-Star) and max price per night. Click **Book**, fill in guest details, and get a booking confirmation. |
| **AI Assistant** | Chat with an LLM that answers questions using the real hotel data, e.g. "Suggest a 4-star hotel in Goa under 7000". |
| **My Booking** | Look up a booking using its reference number and cancel it if needed. |
| **Admin** | See all bookings, total bookings, confirmed count and revenue. |

**AI features**
- 🤖 **AI Hotel Assistant**: a chatbot that recommends hotels from the database.
- ✉️ **AI Confirmation Email**: after booking, the LLM writes a friendly email with travel tips.

---

## 🛠 Tech Stack

- **Python 3.9+**
- **Streamlit**: web interface
- **SQLite**: database for hotels and guest bookings
- **Pandas**: showing bookings as a table
- **Groq API** (`openai/gpt-oss-120b`): the LLM
- **python-dotenv**: loading the API key from a `.env` file

---

## 📁 Project Structure

```
Hotel-booking-streamlit-llm/
├── app.py            # Streamlit UI (all pages)
├── db.py             # SQLite tables and database functions
├── llm.py            # All LLM code (Groq API)
├── requirements.txt  # Python packages
├── .env.example      # Example for the API key file
├── .gitignore        # Stops .env and hotel.db from being uploaded
└── README.md
```

`hotel.db` (the database) is created automatically the first time you run the app.

---

## ⚙️ How the App Works

1. **`db.py`** creates two tables (`hotels`, `bookings`) and inserts sample hotels on first run.
2. **`app.py`** shows the pages. It reads hotels from the database and saves new bookings.
3. **`llm.py`** talks to the Groq API. It sends the hotel list and the user's question to the LLM and returns the answer.

Booking flow:

```
Select filters → Click Book → Fill guest form → Validate inputs
→ Save to SQLite → Show confirmation + booking reference
→ (optional) Generate AI confirmation email
```

---

## 🗄 Database Design

**hotels**

| Column | Description |
|--------|-------------|
| id | Primary key |
| name | Hotel name |
| destination | City (Delhi, Goa, Udaipur, Manali) |
| category | Budget, 3-Star, 4-Star, 5-Star |
| price_per_night | Price in rupees |

**bookings**

| Column | Description |
|--------|-------------|
| id | Primary key |
| booking_ref | Unique reference, e.g. `HB1A2B3C4D` |
| hotel_id | Links to the hotels table |
| guest_name, email, phone | Guest details |
| check_in, check_out | Stay dates |
| nights, guests | Number of nights and guests |
| total_price | nights × price per night |
| status | Confirmed or Cancelled |
| created_at | Booking date and time |

---

## 🚀 Step-by-Step Setup (Windows)

### Step 1: Install requirements
- Install **Python 3.9 or higher** from https://www.python.org/downloads/ (tick **"Add Python to PATH"** during install).
- Install **Git** from https://git-scm.com/downloads.

Check both are installed:
```
python --version
git --version
```

### Step 2: Clone the project
```
git clone https://github.com/balagamanoharbabu123/Hotel-booking-streamlit-llm.git
cd Hotel-booking-streamlit-llm
```

### Step 3: Create a virtual environment (recommended)
```
python -m venv venv
venv\Scripts\activate
```
You should now see `(venv)` at the start of the command line.

On Mac/Linux use `source venv/bin/activate` instead.

### Step 4: Install the packages
```
pip install -r requirements.txt
```

### Step 5: Get a free Groq API key
1. Go to https://console.groq.com and sign up or log in.
2. Open **API Keys** and click **Create API Key**.
3. Copy the key (you will not see it again).

### Step 6: Create the `.env` file
1. Copy `.env.example` and rename the copy to `.env`:
   ```
   copy .env.example .env
   ```
2. Open `.env` in any editor and paste your key:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```

> ⚠️ Never upload `.env` to GitHub or share your key. The `.gitignore` file already blocks it.

### Step 7: Run the app
```
streamlit run app.py
```
Your browser opens at `http://localhost:8501`.

---

## 🧭 How to Use the App

**Book a hotel**
1. Open **Book a Hotel** from the left sidebar.
2. Choose a destination, hotel category and max price.
3. Click **Book** on the hotel you like.
4. Enter guest name, email, phone, check-in and check-out dates, and number of guests.
5. Click **Confirm Booking**. Your booking reference and total price are shown.
6. Click **Generate confirmation email with AI** to get a ready-to-send email.

**Ask the AI assistant**
1. Open **AI Assistant**.
2. Type a question like *"Cheapest hotel in Manali?"* or *"Suggest a 5-star in Udaipur"*.

**Check or cancel a booking**
1. Open **My Booking** and enter your booking reference.
2. Click **Cancel this booking** if you want to cancel.

**View all bookings**
- Open **Admin** to see every booking and basic revenue numbers.

---

## 🤖 How the AI Features Work

**AI Hotel Assistant**
1. `llm.py` reads all hotels from SQLite and turns them into plain text.
2. That text is placed in the **system prompt** with the rule: *"Answer ONLY using these hotels."*
3. The chat history is sent to the Groq LLM.
4. The reply is shown in the chat window.

Because the LLM only sees the real hotel data, it does not make up hotels. This technique is called **context stuffing**. For thousands of hotels you would use **RAG** (embeddings + a vector database) instead.

**AI Confirmation Email**
- After a booking, the booking details are sent to the LLM with a prompt asking for a short, friendly confirmation email and two travel tips.

---

## 🩺 Troubleshooting

| Problem | Fix |
|---------|-----|
| `'streamlit' is not recognized` | Activate the virtual environment (`venv\Scripts\activate`) and run `pip install -r requirements.txt` again. |
| `GROQ_API_KEY not found` warning in the app | Check that the file is named exactly `.env` (not `.env.txt`) and is in the project folder. Restart the app. |
| `AI error: ...` message | Your API key may be wrong or the model name may have changed. Check your key in the Groq console. |
| Want to reset all data | Stop the app, delete `hotel.db`, and run again. Sample hotels are recreated. |
| Want to add or change hotels | Edit the `SAMPLE_HOTELS` list in `db.py`, then delete `hotel.db` and run again. |

---

## 🔮 Future Improvements
- Room availability check so the same room cannot be double booked
- Admin login and the ability to add or edit hotels
- Hotel images and ratings
- Let the AI assistant make bookings directly (function calling)
- RAG for large hotel datasets
- Email sending and online payment

---

## 📸 Screenshots
<img width="1920" height="860" alt="Screenshot 2026-12-13 193245" src="https://github.com/user-attachments/assets/36368026-758c-46bb-a5c6-536dcd9affcc" />
<img width="1920" height="870" alt="Screenshot 2026-12-13 193328" src="https://github.com/user-attachments/assets/03f3e211-9ae9-44d2-85ef-7c5107710338" />
<img width="1920" height="860" alt="Screenshot 2026-12-13 193448" src="https://github.com/user-attachments/assets/0cf36884-1afc-4cba-b2ed-a5eb800a8e22" />
<img width="1920" height="885" alt="Screenshot 2026-12-13 193503" src="https://github.com/user-attachments/assets/58589d9b-027b-40c9-88d2-132346925310" />
<img width="1920" height="868" alt="Screenshot 2026-12-13 193715" src="https://github.com/user-attachments/assets/854af49f-fb7d-41a4-ac88-b35dbfbd9987" />






```
![Book a Hotel](screenshots/book.png)
![AI Assistant](screenshots/assistant.png)
```

---

## 👤 Author

**Balaga Manohar Babu**
GitHub: [balagamanoharbabu123](https://github.com/balagamanoharbabu123)
