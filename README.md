#  StudyDash

A study progress dashboard for IU International University, built with Python and Streamlit.

> Portfolio project for the course **Objektorientierte und funktionale Programmierung mit Python** (DLBDSOOFPP01_D)  
> Arthur Minasyan · Matrikelnr. 9229135 · Cybersecurity B.Sc.

---

## Features

- **KPI Overview**: GPA, ECTS progress, remaining semesters at a glance
- **Grade Trend**: bar chart of average grade per semester
- **Module Table**: all modules with status colour coding (passed / pending / failed)
- **Goal Tracking**: track GPA target (≤ 2.0) and completion target (3 years)
- **Grade Entry**: enter new exam results directly from the dashboard
- **JSON Persistence**: all data stored locally in JSON file

---

## Architecture

The project follows a clean layered architecture:

```
StreamlitUI (app.py)
     │
     ▼
DashboardService       
     │
     ▼
Studiengang            
├── Semester
│   └── Modul
│       └── Pruefungsleistung
│
StudiengangRepository  ← JSON persistence
```

**Class overview:**

| Layer | Classes |
|-------|---------|
| Enumerations | `ModulStatus`, `PruefungsTyp` |
| Abstract Base | `StudyEntity` (ABC) |
| Entity Classes | `Studiengang`, `Semester`, `Modul`, `Pruefungsleistung` |
| Infrastructure | `StudiengangRepository`, `DashboardService`, StreamlitUI |

---

## Installation

### Requirements
- Python 3.12+
- pip

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/MochaByte/studydash.git
cd studydash

# 2. Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the dashboard
streamlit run app.py
```

The dashboard opens automatically at **http://localhost:8501**

---

## Project Structure

```
studydash/
├── app.py                          # Streamlit UI entry point
├── requirements.txt
├── data/
│   └── studiengang.json            # Persistent data file (sample data included)
├── models/
│   ├── enums.py                    # ModulStatus, PruefungsTyp
│   ├── study_entity.py             # Abstract base class
│   ├── pruefungsleistung.py        # Exam result entity
│   ├── modul.py                    # Module entity
│   ├── semester.py                 # Semester entity
│   └── studiengang.py              # Degree programme (root entity)
├── repository/
│   └── studiengang_repository.py  # JSON load/save
└── services/
    └── dashboard_service.py        # Stateless business logic
```

---

## Tech Stack

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.12 | Core language |
| Streamlit | ≥ 1.33 | Dashboard UI |
| pandas | ≥ 2.0 | Data tables |
| json + pathlib | stdlib | Persistence |

---

## OOP Concepts Used

- **Abstraction**: `StudyEntity` ABC enforces `to_dict()` / `from_dict()` interface
- **Encapsulation**: private attributes via `_name` convention. Lists exposed as copies
- **Composition**: `Studiengang` → `Semester` → `Modul` → `Pruefungsleistung`
- **Enumerations**: `ModulStatus` and `PruefungsTyp` replace error-prone strings
- **Properties**: `@property` used throughout instead of getter methods (Pythonic)
- **Inheritance**: all entity classes inherit from `StudyEntity`

---

## License

This project was created for academic purposes at IU International University.
