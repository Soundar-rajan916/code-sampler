# Code Extraction API

FastAPI service that accepts scraped documentation JSON and uses the Groq API to return only executable code examples.

## Features

- Async `POST /extract-code` endpoint
- Groq-backed code-example extraction
- Pydantic request and response validation
- Retry with timeout handling for Groq requests
- Custom error responses for invalid JSON, validation errors, Groq timeout, and invalid LLM output
- Swagger UI at `/docs`
- Health check at `/health`
- Docker support
- Early return when incoming `code_examples` is empty

## Project Structure

```text
project/
├── app/
│   ├── api.py
│   ├── config.py
│   ├── groq_service.py
│   ├── main.py
│   ├── models.py
│   ├── prompts.py
│   └── utils.py
├── .env
├── Dockerfile
├── README.md
└── requirements.txt
```

## Setup

1. Create a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Update `.env` with your Groq API key.

## Run Locally

```bash
uvicorn app.main:app --reload --port 8001
```

Open:

- `http://127.0.0.1:8001/docs`
- `http://127.0.0.1:8001/health`

## API

### `POST /extract-code`

Request body:

```json
{
  "page_title": "React ES6 Classes",
  "url": "https://www.w3schools.com/react/react_es6_classes.asp",
  "headings": [
    "React ES6 Classes",
    "Classes",
    "ExampleGet your own React.js Server",
    "Example",
    "Method in Classes",
    "Example",
    "Class Inheritance",
    "Example"
  ],
  "paragraphs": [
    "ES6 introduced classes.",
    "A class is a type of function...",
    "A simple class constructor...",
    "Try it Yourself »",
    "REMOVE ADS"
  ],
  "code_examples": [
    "function",
    "class",
    "constructor()",
    "extends",
    "super()"
  ]
}
```

Success response:

```json
{
  "code_examples": [
    {
      "title": "Create a Class",
      "language": "javascript",
      "code": "class Car {\n  constructor(name) {\n    this.brand = name;\n  }\n}"
    },
    {
      "title": "Class Inheritance",
      "language": "javascript",
      "code": "class Model extends Car {\n  constructor(name, model) {\n    super(name);\n    this.model = model;\n  }\n}"
    }
  ]
}
```

No-code response:

```json
{
  "code_examples": [],
  "message": "No code examples found."
}
```

## Error Handling

- `400`: Invalid JSON
- `422`: Missing or invalid required fields
- `504`: Groq timeout or repeated transient Groq failure
- `500`: Invalid LLM response or internal server error

## Docker

```bash
docker build -t documentation-cleaner .
docker run --env-file .env -p 8000:8000 documentation-cleaner
```

## Notes

- The service does not scrape websites.
- The exact system prompt is stored in `app/prompts.py`.
- If the incoming request already contains `"code_examples": []`, the app skips Groq and returns the no-code response immediately.
