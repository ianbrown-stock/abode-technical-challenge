# Name Verification Application

A Flask web application with two independent components:
1. **Target Name Generator** - Generates names from user prompts
2. **Name Verifier** - Verifies candidate names against the latest generated target name

## Key Design Constraint

The verifier treats the generator as a **black box**. It only receives the latest generated target name string and cannot access generator internals, chat history, or call back into the generator.

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. (Optional) Set up OpenAI API key for LLM-based generation:
   - Create a `.env` file in the project root
   - Add: `OPENAI_API_KEY=your_api_key_here`
   - If not provided, the generator will use a deterministic fallback

## Running the Application

Start the Flask server:
```bash
python app.py
```

Then open your browser to `http://localhost:5000`

## Usage

### Generate a Target Name
1. Enter a prompt describing the desired name (e.g., "Generate a random Arabic sounding name with an Al and ibn both involved")
2. Click "Generate Target Name"
3. The generated name becomes the latest target name

### Verify a Candidate Name
1. Enter a candidate name to verify
2. Click "Verify Name"
3. View the result showing:
   - Match status (MATCH / NO MATCH)
   - Confidence score (0-100%)
   - Explanation

## Running Tests

Run the test suite to verify matching behavior:
```bash
python test_verifier.py
```

The test suite includes 30 test cases covering:
- Transpositions and misspellings
- Hyphen and casing differences
- Phonetic variations
- Nickname vs formal name matching
- Transliteration differences
- Spacing variations
- Token order validation (should not match if order is swapped)

## Architecture

- **`app.py`**: Flask web server and API endpoints
- **`name_generator.py`**: Name generation logic (LLM or deterministic)
- **`name_verifier.py`**: Name verification logic with fuzzy matching
- **`test_verifier.py`**: Test suite for verification accuracy
- **`templates/index.html`**: Web interface

## Matching Algorithm

The verifier uses a multi-factor approach:
- String similarity (SequenceMatcher)
- Token-level matching with nickname mappings
- Phonetic similarity for transliterations
- Token order validation (prevents false matches on reversed names)
- Common name variation handling (Mc/Mac, O'/O, etc.)

Confidence threshold: 65% for a match

