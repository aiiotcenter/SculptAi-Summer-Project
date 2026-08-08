# Sculpt AI 🎨

> A website that creates a downloadable 3D sculpture from just one prompt.

Sculpt AI is a web-based application that allows users to generate 3D sculpture models from plain text descriptions through a simple chat-like interface. No prior knowledge of 3D modelling or design software required.

---

## What it does

1. User types a text description (e.g. "a dragon curled around a crystal")
2. Meshy's AI generates a concept image
3. User can refine the image with up to 2 more prompts
4. User selects their preferred image and converts it to a 3D model
5. Final model is available for download in **GLB** (browser preview) and **STL** (3D printing) formats

Sessions are managed via browser cookies — no account needed. Generation history persists automatically across visits.

---

## Features

- Text-to-image generation with iterative refinement (up to 3 images per generation)
- Image-to-3D sculpture conversion
- Download in GLB and STL format
- Audio notification when generation completes (so you can leave the tab)
- Favorite and delete previous generations
- Session persistence via cookies — no login required
- Dark themed UI

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.13, Flask |
| ORM | Flask-SQLAlchemy |
| Database | SQLite |
| AI API | Meshy (text-to-image, image-to-image, image-to-3D) |
| Frontend | HTML, CSS, Vanilla JavaScript, Jinja2 |

---

## Project Structure

```
ai-sculpture-generator/
├── app/
│   ├── __init__.py           # App factory
│   ├── config.py             # Environment-based config
│   ├── db.py                 # SQLAlchemy instance
│   ├── models/
│   │   ├── session.py
│   │   ├── generation.py
│   │   └── iteration.py
│   ├── routes/
│   │   ├── session_routes.py
│   │   ├── generation_routes.py
│   │   └── iteration_routes.py
│   └── services/
│       ├── meshy_service.py  # All Meshy API logic
│       ├── gemini_service.py # Mockup used during development
│       ├── ai_provider.py    # Provider interface
│       └── file_storage.py  # Local file handling
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── uploads/             # Generated images and models stored here
├── templates/
│   ├── base.html
│   └── index.html
├── tests/
├── .env                     # API keys (not committed)
├── .gitignore
├── requirements.txt
└── run.py
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- A [Meshy API key](https://www.meshy.ai) (free tier available)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/your-username/sculpt-ai.git
cd sculpt-ai
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the root directory:
```
MESHY_API_KEY=your_meshy_api_key_here
SECRET_KEY=any_random_string_here
DATABASE_URL=sqlite:///dev.db
```

5. Run the application:
```bash
python run.py
```

6. Open your browser and go to `http://127.0.0.1:5000`

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/session` | Create or retrieve session via cookie |
| POST | `/api/generation` | Start a new generation |
| POST | `/api/generation/<id>/iterate` | Generate or refine an image (max 3) |
| POST | `/api/generation/<id>/sculpture` | Convert selected image to 3D |
| GET | `/api/generation/<id>` | Get generation details and history |
| GET | `/api/session/<id>/generations` | List all generations for sidebar |
| PATCH | `/api/generation/<id>/favorite` | Toggle favorite status |
| DELETE | `/api/generation/<id>` | Delete generation and associated files |

---

## Known Limitations

- **Third-party dependency** — all AI generation relies on Meshy's API uptime and free-tier credit limits
- **Local file storage** — generated files are stored on the server locally, not suitable for multi-user deployment
- **Cookie-based sessions** — clearing cookies or switching browsers loses access to previous generations
- **Iteration cap** — 3 image generations and 1 sculpture per generation to manage API credits

---

## Future Work

- User accounts for persistent history across devices
- Cloud storage (AWS S3) for generated files
- In-browser 3D model preview using `<model-viewer>`
- React frontend for a richer UI experience

---

## Author

**Ibrahim Elsiddig** — 20234011
Near East University — Software Engineering
Graduation Project, 2026