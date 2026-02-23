"""
Test script for Multi-Modal Question Generation with Semantic Image-Text Pairing
and Relevance Scoring using CLIP.

This script demonstrates:
1. Loading CLIP models for text and image embeddings
2. Finding similar images to a text query
3. Computing relevance scores between questions and images
4. Generating multi-modal questions with semantic pairing
"""

import os
import sys
import json
import numpy as np

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.question_image_pairing import QuestionImagePairing, MultiModalQuestionGenerator
from src.embeddings import EmbeddingGenerator


def test_image_search_with_clip():
    """Test searching for images using text queries with CLIP"""
    print("=" * 60)
    print("TEST 1: Image Search with CLIP Semantic Matching")
    print("=" * 60)
    
    # Initialize the pairing system
    pairing = QuestionImagePairing(data_dir="data", models_dir="models")
    
    # Load models and embeddings
    print("\nLoading CLIP models and embeddings...")
    pairing.load_models()
    pairing.load_embeddings_and_indexes()
    
    # Test queries - including "where is the photo"
    test_queries = [
        "where is the photo",
        "map of Mauritius districts",
        "capital city Port Louis",
        "mountain landscape",
        "climate weather rainfall"
    ]
    
    for query in test_queries:
        print(f"\n--- Query: '{query}' ---")
        results = pairing.find_similar_images(query, top_k=3)
        
        if results:
            print(f"Found {len(results)} similar images:")
            for i, result in enumerate(results):
                print(f"  {i+1}. Title: {result.get('title', 'N/A')}")
                print(f"      Source: {result.get('source', 'N/A')}")
                print(f"      Similarity Score: {result.get('similarity_score', 0):.4f}")
                print(f"      Context: {result.get('metadata', {}).get('context_text', 'N/A')[:50]}...")
        else:
            print("  No similar images found.")


def test_relevance_scoring():
    """Test computing relevance scores between questions and images"""
    print("\n" + "=" * 60)
    print("TEST 2: Relevance Scoring between Questions and Images")
    print("=" * 60)
    
    pairing = QuestionImagePairing(data_dir="data", models_dir="models")
    pairing.load_models()
    pairing.load_embeddings_and_indexes()
    
    # Test question-image pairs
    test_cases = [
        {
            "question": "Where is the photo of the capital city?",
            "image_context": "Port Louis map showing capital location"
        },
        {
            "question": "What is the highest mountain in Mauritius?",
            "image_context": "Piton de la Petite Rivière Noire mountain"
        },
        {
            "question": "Show me the climate diagram",
            "image_context": "Climate graph temperature rainfall"
        }
    ]
    
    for i, case in enumerate(test_cases):
        print(f"\n--- Test Case {i+1} ---")
        print(f"Question: {case['question']}")
        print(f"Image Context: {case['image_context']}")
        
        # Create a mock image data dict
        image_data = {
            'path': '',  # Will use text instead
            'description': case['image_context'],
            'title': case['image_context']
        }
        
        # Compute relevance score
        score = pairing.compute_relevance_score(case['question'], image_data)
        print(f"Relevance Score: {score:.4f}")
        
        # Interpret the score
        if score >= 0.9:
            interpretation = "Highly Relevant (image directly answers the question)"
        elif score >= 0.7:
            interpretation = "Relevant (image provides good context)"
        elif score >= 0.5:
            interpretation = "Somewhat Relevant (image is tangentially related)"
        else:
            interpretation = "Not Relevant"
        print(f"Interpretation: {interpretation}")


def test_question_type_detection():
    """Test automatic question type detection"""
    print("\n" + "=" * 60)
    print("TEST 3: Question Type Detection")
    print("=" * 60)
    
    pairing = QuestionImagePairing(data_dir="data", models_dir="models")
    
    test_questions = [
        "Look at the map and tell me where is the photo of the capital",
        "Compare these two images of Port Louis",
        "What is the history of Mauritius?",
        "Label the parts of this map",
        "Where is the photo showing the mountain?",
        "What do you see in this picture?",
        "Identify the landmark in the photograph"
    ]
    
    print("\nQuestion Type Detection Results:")
    for question in test_questions:
        qtype = pairing.determine_question_type(question)
        print(f"\n  Question: {question}")
        print(f"  Detected Type: {qtype}")


def test_multi_modal_question_generation():
    """Test generating multi-modal questions"""
    print("\n" + "=" * 60)
    print("TEST 4: Multi-Modal Question Generation")
    print("=" * 60)
    
    generator = MultiModalQuestionGenerator(data_dir="data", models_dir="models")
    
    topics = [
        "Geography of Mauritius",
        "History of Mauritius",
        "Climate and Weather"
    ]
    
    for topic in topics:
        print(f"\n--- Generating questions for: {topic} ---")
        result = generator.generate_for_topic(topic)
        
        questions = result['questions']
        print(f"Generated {len(questions)} questions:")
        
        for i, q in enumerate(questions[:3]):
            print(f"\n  {i+1}. Type: {q.get('type', 'N/A')}")
            print(f"     Question: {q.get('question', 'N/A')[:80]}...")
            print(f"     Relevance Score: {q.get('best_match_score', 'N/A')}")
            
            # Show image info if available
            if 'image_data' in q and q['image_data']:
                img = q['image_data']
                print(f"     Paired Image: {img.get('title', img.get('image_id', 'N/A'))}")
            elif 'images' in q and q['images']:
                print(f"     Paired Images: {len(q['images'])} images")


def test_where_is_photo_specific():
    """Specific test for 'where is the photo' type queries"""
    print("\n" + "=" * 60)
    print("TEST 5: Specific Test for 'Where is the Photo' Queries")
    print("=" * 60)
    
    pairing = QuestionImagePairing(data_dir="data", models_dir="models")
    pairing.load_models()
    pairing.load_embeddings_and_indexes()
    
    # Specific queries related to "where is the photo"
    queries = [
        "where is the photo located",
        "where can I find the photo of",
        "photo of the map",
        "show me the photograph",
        "find the image showing"
    ]
    
    for query in queries:
        print(f"\n--- Query: '{query}' ---")
        results = pairing.find_similar_images(query, top_k=5)
        
        if results:
            print(f"Found {len(results)} relevant images:")
            for i, result in enumerate(results):
                print(f"  {i+1}. {result.get('title', result.get('image_id', 'N/A'))}")
                print(f"      Score: {result.get('similarity_score', 0):.4f}")
        else:
            print("  No images found for this query.")


def demonstrate_full_workflow():
    """Demonstrate the full workflow of generating multi-modal questions"""
    print("\n" + "=" * 60)
    print("FULL WORKFLOW DEMONSTRATION")
    print("=" * 60)
    
    # Initialize
    pairing = QuestionImagePairing(data_dir="data", models_dir="models")
    pairing.load_models()
    pairing.load_embeddings_and_indexes()
    
    # Step 1: Generate a topic-based question
    topic = "Geography of Mauritius"
    print(f"\n1. Topic: {topic}")
    
    # Step 2: Find relevant images
    print("2. Finding relevant images...")
    relevant_images = pairing.find_similar_images(topic, top_k=5)
    print(f"   Found {len(relevant_images)} relevant images")
    
    # Step 3: Generate multi-modal questions
    print("3. Generating multi-modal questions...")
    questions = pairing.generate_multi_modal_questions(topic, num_questions=4)
    
    # Step 4: Display results
    print("4. Generated Questions with Relevance Scores:")
    for i, q in enumerate(questions):
        print(f"\n   Question {i+1}:")
        print(f"   - Type: {q.get('type')}")
        print(f"   - Text: {q.get('question')[:60]}...")
        print(f"   - Best Match Score: {q.get('best_match_score', 0):.4f}")
        
        if q.get('paired_images'):
            print(f"   - Paired Images: {len(q['paired_images'])}")
            for j, img in enumerate(q['paired_images'][:2]):
                print(f"     * Image {j+1}: {img.get('title', 'N/A')} (score: {img.get('relevance_score', 0):.4f})")


if __name__ == "__main__":
    print("Multi-Modal Question Generation with CLIP Semantic Pairing")
    print("=" * 60)
    
    # Run all tests
    try:
        test_image_search_with_clip()
    except Exception as e:
        print(f"Error in test_image_search_with_clip: {e}")
    
    try:
        test_relevance_scoring()
    except Exception as e:
        print(f"Error in test_relevance_scoring: {e}")
    
    try:
        test_question_type_detection()
    except Exception as e:
        print(f"Error in test_question_type_detection: {e}")
    
    try:
        test_multi_modal_question_generation()
    except Exception as e:
        print(f"Error in test_multi_modal_question_generation: {e}")
    
    try:
        test_where_is_photo_specific()
    except Exception as e:
        print(f"Error in test_where_is_photo_specific: {e}")
    
    try:
        demonstrate_full_workflow()
    except Exception as e:
        print(f"Error in demonstrate_full_workflow: {e}")
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
