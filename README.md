# BriefReady – AI-Powered Project Brief Generator

BriefReady is an AI-powered web application that helps freelancers, developers, and small teams transform unstructured project requests into clear, structured, and professional project briefs.

## Problem Statement

Project requests often arrive through chats or emails without clearly defining the required pages, features, deliverables, deadlines, or acceptance criteria. This can lead to misunderstandings between clients and developers.

BriefReady addresses this problem by analyzing project requirements and generating structured project briefs.

## Key Features

- **AI-Powered Analysis:** Analyzes project descriptions using Google Gemini.
- **Structured Project Brief:** Organizes requirements into clear sections.
- **Requirement Validation:** Identifies missing or unclear project information.
- **PDF Generation:** Generates downloadable project brief PDFs.
- **User-Friendly Interface:** Provides a simple web interface for entering project requirements.

## Technology Stack

**Frontend:**
- HTML
- CSS
- JavaScript

**Backend:**
- Python
- Flask

**AI Integration:**
- Google GenAI

**Other Libraries:**
- python-dotenv
- ReportLab
- Gunicorn

## Project Structure

```text
BriefReady/
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── services/
│   ├── __init__.py
│   ├── ai_analyzer.py
│   └── validator.py
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
└── templates/
    └── index.html
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/pandeyprachi105-code/BriefReady.git
```

### 2. Navigate to the Project Folder

```bash
cd BriefReady
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root directory and add your Google AI API key:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your actual API key to GitHub.

### 7. Run the Application

```bash
python app.py
```

Open the local URL displayed in your terminal in a web browser.

## Future Enhancements

- Support for additional document export formats.
- More detailed project requirement analysis.
- Improved validation of incomplete requirements.
- Enhanced project planning and progress tracking.

## Author

**Prachi Pandey**

GitHub: [pandeyprachi105-code](https://github.com/pandeyprachi105-code)
