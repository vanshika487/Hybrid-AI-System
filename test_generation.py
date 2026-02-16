#!/usr/bin/env python3
"""
Simple test script to check question generation
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from generate import QuestionGenerator
from rag import RAGPipeline

def test_question_generation():
    print("Testing question generation...")

    # Initialize components
    generator = QuestionGenerator()
    rag_pipeline = None

    if os.path.exists("models/text_index.faiss"):
        try:
            rag_pipeline = RAGPipeline()
            rag_pipeline.initialize()
            print("RAG pipeline loaded successfully")
        except Exception as e:
            print(f"RAG pipeline failed: {e}")

    # Set RAG pipeline
    generator.rag_pipeline = rag_pipeline

    # Test simple question generation
    try:
        print("\nGenerating question...")
        question = generator.generate_question(
            topic="History of Mauritius",
            question_type="mcq",
            difficulty="easy",
            include_images=False
        )

        print("Generated question:")
        print(f"Question: {question.get('question', 'N/A')}")
        print(f"Answer: {question.get('answer', 'N/A')}")
        print(f"Type: {question.get('type', 'N/A')}")
        print(f"Raw text: {question.get('raw_generated_text', 'N/A')[:200]}...")

    except Exception as e:
        print(f"Error generating question: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_question_generation()
