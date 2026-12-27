PLDS Project 2
# SOCIALMIND AI — Multimodal AI Pipeline

## 1. Project Overview

- **University:** Lebanese University — Faculty of Information, Branch 1
- **Course:** Programming Languages for Data Science (2026–2027)
- **Instructor:** Dr. Hussein Hazimeh
- **Project 2:** Single Multimodal LLM Pipeline
- **Platform & Topic:** Instagram — Artificial Intelligence & Public Discourse

This project implements a single multimodal Large Language Model (`gemini-3.5-flash-lite`) to perform three artificial intelligence tasks:
- **Text:** Sentiment Analysis and Named Entity Recognition (NER).
- **Vision:** Object Detection, Attribute Extraction, and Bounding Box Annotation.
- **Speech:** Audio Transcription.

Instead of using separate specialized models, the project uses one multimodal LLM with three task-specific structured prompts.


## 2. Team Members

- **Lana Hachem** (`feature/vision-lana`): System architecture, GitHub setup, image analysis (OOP), bounding boxes, Streamlit demo, and pipeline integration.
- **Yousra Batrawi** (`feature/text-yousra`): Notion management, Arabic comment preprocessing, sentiment analysis, and NER.
- **Jean-Pierre** (`feature/speech-jean`): Audio acquisition, 16 kHz preprocessing, verbatim speech transcription, and shared LLM client.

---

## 3. Project Architecture

The pipeline consists of the following stages:
1. Data acquisition using Apify.
2. Data cleaning and preprocessing.
3. Task-specific structured prompt preparation (`temperature=0`).
4. Multimodal LLM API requests (`google-genai`).
5. JSON parsing and schema validation.
6. Result generation, visualization, and statistics.


## 4. Text Pipeline — Yousra

### Objectives
- Collect Arabic social media comments.
- Perform sentiment classification.
- Extract named entities.

### Implementation
- Scrape Instagram comments using Apify.
- Clean and anonymize comments (`500` unique comments analyzed in batches of 10).
- Validate responses using Pydantic and generate sentiment/entity statistics.

### Results

| Metric | Result |
| --- | ---: |
| Scraped comments | 1500 |
| Arabic comments collected | 766 |
| Valid candidates | 752 |
| Final analyzed comments | 500 |
| Positive | 117 (23.4%) |
| Neutral | 214 (42.8%) |
| Negative | 169 (33.8%) |
| Named entity mentions | 60 |
| Logged invalid text API responses | 0 |

### Output Files
- `data/comments.csv`
- `outputs/text_results.csv`
- `outputs/figures/sentiment_distribution.png`
- `outputs/tables/top_entities.csv`


## 5. Speech Pipeline — Jean

### Objectives
- Acquire and preprocess audio data.
- Generate verbatim speech transcriptions using Gemini.
- Preserve original spoken content.

### Implementation
- Collect video/audio data using Apify and standardize tracks to 16 kHz mono WAV.
- Send audio files to the multimodal LLM with a structured speech prompt.
- Validate structured JSON responses and export individual TXT files and `transcripts.csv`.


## 6. Vision Pipeline — Lana

### Objectives
- Analyze Instagram images using Gemini (`gemini-3.5-flash-lite`).
- Detect exactly **3 prominent physical objects** per image.
- Extract required attributes (`label`, `confidence`, `bbox`, `color`, `size`, `position`) per object.
- Represent detected objects using Python OOP classes and dynamic subclass generation (`type()`).
- Annotate images with colored bounding boxes and build an interactive Streamlit demo.

### Implementation
- Scraped AI-related Instagram images via Apify (`apify/instagram-scraper`) and cleaned/standardized **10 RGB JPEG images** (`image_001.jpg` – `image_010.jpg`).
- Built an OOP hierarchy in `src/vision/object_models.py` (`DetectedObject`, `Person`, `Car`, plus dynamic `make_class()` using `type()`).
- Sent images to Gemini with `temperature=0` and `response_mime_type="application/json"` (`prompts/vision_prompt.txt`).
- Converted normalized bounding boxes (`0–1000` scale) into pixel coordinates and drew 3 colored rectangles (`red`, `green`, `blue`) with labels using `Pillow` (`src/vision/image_annotator.py`).
- Manually inspected and verified all 10 annotated images and bounding-box coordinates (`image_001`–`image_010`), re-validating edge cases to ensure accurate visual localization.
- Computed object and color frequency statistics using `pandas` (`value_counts()`) and built an interactive dashboard (`app.py`) with `Streamlit`.

### Results

| Metric | Result |
| --- | ---: |
| Cleaned & standardized images | 10 |
| Objects extracted per image | 3 |
| Total structured object instances | 30 |
| Most frequent object category | `Person` (17 occurrences) |
| Average detection confidence | > 93% |
| Annotated images generated | 10 |
| Logged invalid vision API responses | 0 |

### Output Files
- `data/images/image_001.jpg` – `image_010.jpg`
- `outputs/image_objects.json`
- `outputs/image_objects.csv`
- `outputs/annotated/image_001_annotated.jpg` – `image_010_annotated.jpg`
- `app.py` (Interactive Streamlit Vision Dashboard)


## 7. Shared LLM Client

The shared `LLMClient` provides three main methods (`analyze_text()`, `analyze_image()`, `transcribe_audio()`) supporting `temperature=0`, structured JSON responses, retries, disk caching, and token usage logging.


## 8. Technologies Used

- Python 3
- Google GenAI SDK (`gemini-3.5-flash-lite`)
- Apify Client
- Pandas & Pydantic
- Pillow (PIL) & Matplotlib
- Pytest & Unittest
- Streamlit (Interactive Bonus Demo)
- Git, GitHub, Notion & Visual Studio Code


## 9. Installation and Configuration

1. Install required Python dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
2. Create a local `.env` file from `.env.example` and add your `APIFY_TOKEN`, `GEMINI_API_KEY`, and `GEMINI_MODEL=gemini-3.5-flash-lite`.


## 10. Running the Pipelines & Tests

- **Vision Pipeline (CLI):**
  ```bash
  python run_pipeline.py
  ```
- **Interactive Vision Dashboard (Streamlit Bonus):**
  ```bash
  python -m streamlit run app.py
  ```
- **Text Pipeline:**
  ```bash
  python run_text.py
  ```
- **Speech Pipeline:**
  ```bash
  python run_speech.py
  ```
- **Run Unit Tests:**
  ```bash
  python -m pytest tests/test_vision.py
  python -m unittest discover -s tests -v
  ```


## 11. Project Management

- **GitHub:** Version control using isolated feature branches (`feature/vision-lana`, `feature/text-yousra`, `feature/speech-jean`) merged into `main`.
- **Notion:** Tracks task phases, model selection, prompts, data logs, and project results.


## 12. Limitations

- Multimodal LLMs may occasionally misclassify small or partially occluded objects or complex Arabic dialects/sarcasm.
- Valid JSON syntax guarantees structural compliance but still requires visual and manual verification of bounding boxes and labels.

## 13. AI Usage & Academic Integrity

- **Core Multimodal Model (`gemini-3.5-flash-lite`):** Integrated via the official `google-genai` SDK as the primary inference engine for vision object extraction, text sentiment/NER, and audio transcription (`temperature=0`).
- **Vision Pipeline Development:** The OOP architecture (`DetectedObject` and dynamic `type()` subclassing), bounding-box coordinate scaling (`Pillow`), `pandas` statistics, `pytest` unit tests, and `Streamlit` dashboard were designed, implemented, and verified directly by the author. An LLM assistant was consulted solely for debugging API schema edge cases, refining prompt formatting, and documentation review.
- **Team Collaboration:** ChatGPT was also used by team members to assist with debugging and testing across the text and speech modules, with all final outputs manually validated by each owner.

## 14. Conclusion

This project demonstrates how a single multimodal LLM (`gemini-3.5-flash-lite`) can process text, images, and audio within a unified, object-oriented Python architecture to produce reproducible social media analytics.
