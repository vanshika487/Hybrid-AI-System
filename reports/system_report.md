
# Hybrid AI Question Generation System - Technical Report

## System Overview
**Name:** Hybrid AI Question Generation System for Children
**Version:** 1.0.0
**Target Age:** 7-9 years
**Content Source:** Mauritius History & Geography Textbooks (PSAC)

## Architecture Components

### Data Processing
- **PDF Extraction:** ✅ Complete (16 PDFs processed)
- **Text Chunks:** 1,220 chunks extracted
- **Images:** 8,963 images extracted with metadata
- **Embeddings:** Sentence-Transformers + CLIP models

### AI Models
- **Text Embeddings:** all-MiniLM-L6-v2
- **Image Embeddings:** CLIP ViT-B-32
- **Base LLM:** GPT-2
- **Fine-tuning:** PEFT/LoRA

### RAG System
- **Vector Database:** FAISS
- **Retrieval:** Multi-modal (text + images)
- **Traceability:** Source citations included

## Question Types Supported
- Multiple Choice Questions (MCQ)
- Recall Questions
- Comprehension Questions
- Application Questions
- Fill in the Blanks
- True/False Questions
- Matching Questions
- Ordering Questions
- Image Labeling
- Visual Reasoning

## Key Features
- Grounded question generation using RAG
- Multi-modal content processing
- Age-appropriate vocabulary and complexity
- Answer evaluation and feedback
- Batch question generation
- Interactive web interface
- Comprehensive traceability

## Ethics & Safety
This section outlines measures to ensure ethical and safe operation of the system, particularly for child users aged 7-9 years.

### Age-Appropriate Content
- Content is filtered to align with developmental stages, using simple language, avoiding complex vocabulary, and excluding mature or sensitive topics.
- Question generation incorporates age-specific guidelines to maintain engagement without overwhelming cognitive load.

### Bias Prevention
- Implement diversity checks in training data and prompts to minimize cultural, gender, racial, or socioeconomic biases.
- Regular audits of generated content for balanced representation, with manual overrides for flagged biases.

### Hallucination Control
- Reliance on RAG ensures responses are grounded in source material, reducing fabricated information.
- Post-generation fact-checking against retrieved documents to validate accuracy.

### Copyright Compliance
- Use of open-source models (e.g., GPT-2, CLIP) and publicly available datasets.
- Attribution and licensing checks for all content sources, ensuring no infringement on copyrighted materials.

## Evaluation Metrics
Objective metrics are employed to assess system performance across key dimensions.

### Question Relevance
- **Metric:** Semantic similarity score between generated questions and source text chunks (using cosine similarity on embeddings).
- **Target:** >0.8 average similarity to ensure questions are directly derived from content.

### Difficulty Alignment
- **Metric:** Flesch-Kincaid readability score and vocabulary complexity analysis aligned to 7-9 year age group.
- **Target:** Readability score between 60-80, with <5% advanced words.

### Retrieval Accuracy
- **Metric:** Precision and recall for top-k retrieved documents/images in RAG pipeline.
- **Target:** Precision >0.85, Recall >0.75 for relevant retrievals.

## Testing and Validation
Testing combines automated and manual approaches for comprehensive validation.

### Automated Testing
- Unit tests for individual components (e.g., embedding generation, retrieval accuracy).
- Integration tests for end-to-end pipelines (e.g., question generation with RAG).
- Performance benchmarks for latency and accuracy under load.

### Manual Validation
- Small-scale teacher review: Sample of 50 generated questions evaluated by educators for relevance, age-appropriateness, and educational value.
- User feedback loops in UI for iterative improvements.

## Reproducibility
To ensure consistent and repeatable results:

- **Random Seeds:** Fixed seeds (e.g., 42) in all random operations for embeddings, model training, and generation.
- **Model Versioning:** Save and version fine-tuned models in models/fine_tuned_llm/ with timestamps and commit hashes.
- **Experiment Logging:** Detailed logs of experiments including hyperparameters, data versions, and outputs in reports/experiment_logs.json.

## System Diagrams
Clear diagrams enhance understanding of the system's architecture and flows. (Note: Actual diagrams would be included as images; descriptions provided here for reference.)

### Architecture Diagram
- **Components:** Data Extraction (PDFs → Text/Images), Embeddings (Text + Image → Vectors), RAG Pipeline (Query → Retrieval → Generation), UI (Gradio Interface), Storage (FAISS Indexes, Metadata).
- **Flow:** Data flows from extraction to embeddings, then into RAG for question generation, presented via UI.

### RAG Flow Diagram
- **Steps:** User Query → Vector Search (Text/Image Indexes) → Retrieve Top-K Results → Augment Prompt with Retrieved Content → Generate Questions with LLM → Output with Citations.

### Data Flow Diagram
- **Steps:** Input PDFs → Extract Text Chunks and Images with Metadata → Generate Embeddings → Store in FAISS → Retrieval on Query → Grounded Generation.

## Usage Instructions
- **setup:** Run 'python psac.py --setup' to initialize environment
- **full_pipeline:** Run 'python psac.py --full-pipeline' for complete setup
- **ui:** Run 'python psac.py --ui' to launch web interface
- **generate:** Run 'python psac.py --generate --topic "History of Mauritius" --count 10'

## Evaluation Criteria (50 marks total)
- **knowledge_base:** Text and image extraction with metadata (8 marks)
- **llm_finetuning:** Age-appropriate question generation with PEFT (10 marks)
- **rag_integration:** Multi-modal retrieval and grounding (9 marks)
- **question_types:** 8 different types with semantic pairing (8 marks)
- **image_processing:** Quality filtering and open-license sources (10 marks)
- **ui_presentation:** Child-friendly interface with export (5 marks)
