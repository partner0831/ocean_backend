# 🌊 Oceans Backend

**Oceans** is a Bittensor subnet focused on providing liquidity to other subnets. This is the backend API, built with **FastAPI** and **MongoDB**, for managing votes, retrieving coldkey details, and summarizing subnet liquidity and weight distributions.

---

## 🚀 Installation

### Prerequisites

This project requires **Rust** for compiling substrate-interface dependencies.

1. **Install Rust (Required for signature verification):**
   - Visit https://rustup.rs/
   - Download and install Rust
   - Restart your terminal/command prompt after installation

### Setup Steps

1. **Clone the repository:**

   ```bash
   git clone <your-repo-url>
   cd oceans-backend
   ```

2. **(Recommended) Create and activate a virtual environment:**

   **Windows:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

   **Linux/macOS:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Python dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

   **Note:** If you encounter compilation errors, ensure Rust is properly installed and restart your terminal.

4. **Create a `.env` file in the root directory:**

   ```env
   MONGO_URI=mongodb+srv://oceans-s66:Oceans-s66.DB@cluster0.9lcrr.mongodb.net
   ```

5. **Start the development server:**
   ```bash
   uvicorn app.main:app --reload
   ```

The server will start at `http://127.0.0.1:8000`

---

## 📁 Project Structure

```
oceans-backend/
├── app/
│   ├── api/
│   │   ├── endpoints/
│   │   │   ├── votes.py
│   │   │   ├── summary.py
│   │   │   └── coldkey.py
│   │   └── dependencies.py
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   ├── mongodb.py
│   │   └── mock_data.py
│   ├── models/
│   │   └── vote.py
│   └── main.py
├── .env
├── requirements.txt
└── README.md
```

---

## 📌 Available Endpoints

| Method | Endpoint                     | Description                                |
| ------ | ---------------------------- | ------------------------------------------ |
| `POST` | `/vote/`                     | Submit or overwrite a vote                 |
| `POST` | `/vote/verify`               | Verify Bittensor wallet signature          |
| `GET`  | `/votes`                     | List all votes                             |
| `GET`  | `/vote/{subnet_id}`          | Get all votes for a specific subnet        |
| `GET`  | `/summary/votes_summary`     | Return static subnet weight summary (mock) |
| `GET`  | `/summary/liquidity_summary` | Return static liquidity summary (mock)     |
| `GET`  | `/coldkey/{coldkey}`         | Retrieve coldkey details and role          |

---

## 🧪 Testing

Use the following tools to test the API:

- `curl`
- `httpie`
- `Postman`
- **Swagger UI:** 👉 http://localhost:8000/docs

---

## ⚙️ Tech Stack

- **FastAPI** — modern async Python web framework
- **MongoDB** — document database
- **Motor** — async MongoDB driver
- **Pydantic** — data validation and serialization
- **Uvicorn** — ASGI server for FastAPI
- **substrate-interface** — Substrate/Polkadot signature verification

---

## ⚠️ Notes

- This project includes mock data (`MOCK_MINERS`, `SUBNET_WEIGHTS`, etc.) for testing purposes.
- Votes are unique per coldkey. Submitting a vote with an existing coldkey will replace the previous one.
