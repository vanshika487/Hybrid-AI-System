"""
Question-Image Pairing & Multi-Modal Types Module

This module implements:
1. Image-essential questions (require images to answer)
2. Visual reasoning questions (compare/identify images)
3. Image-enhanced questions (decorative/contextual images for text questions)
4. Semantic pairing using CLIP/text similarity with relevance scoring
"""

import os
import json
import numpy as np
from typing import List, Dict, Optional, Tuple
import torch
import open_clip
from PIL import Image
import faiss
import pickle
from sentence_transformers import SentenceTransformer


class QuestionImagePairing:
    """
    Handles question-image pairing and multi-modal question generation.
    """
    
    def __init__(self, data_dir: str = "data", models_dir: str = "models"):
        self.data_dir = data_dir
        self.models_dir = models_dir
        os.makedirs(models_dir, exist_ok=True)
        
        # Initialize models
        self.text_model = None
        self.image_model = None
        self.image_preprocess = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Load existing embeddings and indexes if available
        self.text_embeddings = None
        self.image_embeddings = None
        self.text_index = None
        self.image_index = None
        self.text_metadata = None
        self.image_metadata = None
        
        # Question type configurations
        self.question_types = {
            "image_essential": {
                "description": "Questions that require an image to answer",
                "requires_image": True,
                "examples": [
                    "Look at the picture and answer the question",
                    "What do you see in this image?",
                    "Identify the landmark shown in the photograph"
                ]
            },
            "visual_reasoning": {
                "description": "Questions that compare or identify images",
                "requires_image": True,
                "examples": [
                    "Compare these two images and tell the difference",
                    "Which of these images shows...?",
                    "What is similar/different about these pictures?"
                ]
            },
            "image_enhanced": {
                "description": "Text questions with decorative/contextual images",
                "requires_image": False,
                "examples": [
                    "Learn about [topic] with this illustration",
                    "This image shows an example of..."
                ]
            },
            "image_labeling": {
                "description": "Questions that ask to label parts of an image",
                "requires_image": True,
                "examples": [
                    "Label the parts of the map",
                    "What is the name of this landmark?",
                    "Point to the capital city on the map"
                ]
            }
        }
    
    def load_models(self):
        """Load CLIP model for both text and image embeddings"""
        if self.text_model is None:
            print("Loading CLIP model for text embeddings...")
            self.text_model, _, _ = open_clip.create_model_and_transforms(
                "ViT-B-32", pretrained="laion2b_s34b_b79k", device=self.device
            )
        
        if self.image_model is None:
            print("Loading CLIP model for image embeddings...")
            self.image_model, self.image_preprocess, _ = open_clip.create_model_and_transforms(
                "ViT-B-32", pretrained="laion2b_s34b_b79k", device=self.device
            )
        
        return self.text_model, self.image_model, self.image_preprocess
    
    def load_embeddings_and_indexes(self):
        """Load pre-computed embeddings and FAISS indexes"""
        # Load text embeddings
        text_emb_path = os.path.join(self.models_dir, "text_embeddings.npy")
        text_idx_path = os.path.join(self.models_dir, "text_index.faiss")
        text_meta_path = os.path.join(self.models_dir, "text_metadata.pkl")
        
        if os.path.exists(text_emb_path):
            self.text_embeddings = np.load(text_emb_path)
            print(f"Loaded text embeddings: {self.text_embeddings.shape}")
        
        if os.path.exists(text_idx_path):
            self.text_index = faiss.read_index(text_idx_path)
            print("Loaded text FAISS index")
        
        if os.path.exists(text_meta_path):
            with open(text_meta_path, 'rb') as f:
                self.text_metadata = pickle.load(f)
            print(f"Loaded text metadata: {len(self.text_metadata)} items")
        
        # Load image embeddings
        img_emb_path = os.path.join(self.models_dir, "image_embeddings.npy")
        img_idx_path = os.path.join(self.models_dir, "image_index.faiss")
        img_meta_path = os.path.join(self.models_dir, "image_metadata.pkl")
        
        if os.path.exists(img_emb_path):
            self.image_embeddings = np.load(img_emb_path)
            print(f"Loaded image embeddings: {self.image_embeddings.shape}")
        
        if os.path.exists(img_idx_path):
            self.image_index = faiss.read_index(img_idx_path)
            print("Loaded image FAISS index")
        
        if os.path.exists(img_meta_path):
            with open(img_meta_path, 'rb') as f:
                self.image_metadata = pickle.load(f)
            print(f"Loaded image metadata: {len(self.image_metadata)} items")
    
    def generate_text_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for a single text string using CLIP"""
        model = self.load_models()[0]
        text_tokens = open_clip.tokenize([text]).to(self.device)
        with torch.no_grad():
            embedding = model.encode_text(text_tokens).cpu().numpy()[0]
        return embedding
    
    def generate_image_embedding(self, image_path: str) -> np.ndarray:
        """Generate embedding for a single image"""
        model, preprocess = self.load_models()[1:]
        
        try:
            image = preprocess(Image.open(image_path)).unsqueeze(0).to(self.device)
            with torch.no_grad():
                embedding = model.encode_image(image).cpu().numpy()[0]
            return embedding
        except Exception as e:
            print(f"Error generating image embedding for {image_path}: {e}")
            return None
    
    def compute_similarity(self, text_embedding: np.ndarray, image_embeddings: np.ndarray) -> np.ndarray:
        """Compute cosine similarity between text and image embeddings"""
        # Normalize embeddings
        text_norm = text_embedding / np.linalg.norm(text_embedding)
        img_norm = image_embeddings / np.linalg.norm(image_embeddings, axis=1, keepdims=True)
        
        # Compute cosine similarity
        similarities = np.dot(img_norm, text_norm)
        return similarities
    
    def find_similar_images(self, query_text: str, top_k: int = 5) -> List[Dict]:
        """Find images most similar to the query text"""
        if self.image_embeddings is None or self.image_metadata is None:
            print("Image embeddings not loaded. Loading...")
            self.load_embeddings_and_indexes()
        
        if self.image_embeddings is None or len(self.image_embeddings) == 0:
            return []
        
        # Generate query embedding
        query_embedding = self.generate_text_embedding(query_text)
        
        # Compute similarities
        similarities = self.compute_similarity(query_embedding, self.image_embeddings)
        
        # Get top-k results
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if self.image_metadata and idx < len(self.image_metadata):
                result = {
                    **self.image_metadata[idx],
                    'similarity_score': float(similarities[idx]),
                    'rank': len(results) + 1
                }
                results.append(result)
        
        return results
    
    def find_similar_texts(self, query_text: str, top_k: int = 5) -> List[Dict]:
        """Find text chunks most similar to the query"""
        if self.text_embeddings is None or self.text_metadata is None:
            print("Text embeddings not loaded. Loading...")
            self.load_embeddings_and_indexes()
        
        if self.text_embeddings is None or len(self.text_embeddings) == 0:
            return []
        
        # Generate query embedding
        query_embedding = self.generate_text_embedding(query_text)
        
        # Normalize for cosine similarity
        query_norm = query_embedding / np.linalg.norm(query_embedding)
        text_norm = self.text_embeddings / np.linalg.norm(self.text_embeddings, axis=1, keepdims=True)
        
        # Compute similarities
        similarities = np.dot(text_norm, query_norm)
        
        # Get top-k results
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if self.text_metadata and idx < len(self.text_metadata):
                result = {
                    **self.text_metadata[idx],
                    'similarity_score': float(similarities[idx]),
                    'rank': len(results) + 1
                }
                results.append(result)
        
        return results
    
    def compute_relevance_score(self, question: str, image_data: Dict) -> float:
        """
        Compute relevance score between a question and an image.
        
        Returns a score between 0 and 1, where:
        - 0.9-1.0: Highly relevant (image directly answers the question)
        - 0.7-0.9: Relevant (image provides good context)
        - 0.5-0.7: Somewhat relevant (image is tangentially related)
        - 0.0-0.5: Not relevant
        """
        # Generate embeddings
        question_embedding = self.generate_text_embedding(question)
        
        # Check if we have the image path
        image_path = image_data.get('path', '')
        if not image_path or not os.path.exists(image_path):
            # Use metadata text if image not available
            image_text = image_data.get('description', '') + ' ' + image_data.get('title', '')
            if not image_text:
                return 0.0
            
            image_embedding = self.generate_text_embedding(image_text)
        else:
            image_embedding = self.generate_image_embedding(image_path)
            if image_embedding is None:
                return 0.0
        
        # Compute similarity
        similarity = self.compute_similarity(question_embedding, image_embedding.reshape(1, -1))[0]
        
        # Scale to 0-1 range (similarity is typically -1 to 1)
        relevance_score = (similarity + 1) / 2
        
        return float(relevance_score)
    
    def pair_question_with_images(self, question: str, candidate_images: List[Dict], 
                                   min_relevance_score: float = 0.5) -> List[Dict]:
        """
        Pair a question with the most relevant images.
        
        Args:
            question: The question text
            candidate_images: List of candidate images with metadata
            min_relevance_score: Minimum relevance score to consider
            
        Returns:
            List of images sorted by relevance, with scores
        """
        paired_images = []
        
        for img in candidate_images:
            score = self.compute_relevance_score(question, img)
            if score >= min_relevance_score:
                paired_images.append({
                    **img,
                    'relevance_score': score,
                    'is_essential': score >= 0.8  # High relevance = image essential
                })
        
        # Sort by relevance score
        paired_images.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return paired_images
    
    def determine_question_type(self, question: str, topic: str = "") -> str:
        """
        Determine the appropriate question type based on question content.
        
        Returns one of: image_essential, visual_reasoning, image_enhanced, image_labeling
        """
        question_lower = question.lower()
        
        # Check for visual reasoning indicators
        visual_reasoning_keywords = [
            'compare', 'difference', 'similar', 'different', 'which one', 
            'what is the same', 'what is different', 'match', 'pair'
        ]
        if any(kw in question_lower for kw in visual_reasoning_keywords):
            return "visual_reasoning"
        
        # Check for image labeling indicators
        labeling_keywords = [
            'label', 'name this', 'identify', 'point to', 'show me',
            'where is', 'what is this called', 'label the'
        ]
        if any(kw in question_lower for kw in labeling_keywords):
            return "image_labeling"
        
        # Check for image essential indicators
        essential_keywords = [
            'look at', 'in the picture', 'in the image', 'in this photo',
            'in the photograph', 'shown in', 'in the map', 'in the diagram'
        ]
        if any(kw in question_lower for kw in essential_keywords):
            return "image_essential"
        
        # Default to image_enhanced for text-based questions with potential for illustration
        return "image_enhanced"
    
    def generate_image_essential_question(self, topic: str, context: str = "",
                                          image_data: Dict = None) -> Dict:
        """
        Generate an image-essential question.
        
        These questions REQUIRE an image to answer properly.
        """
        # Template questions for image-essential type
        templates = [
            "Look at the {topic_image} and answer: {question}",
            "In this picture of {topic}, {question}",
            "What do you see in this image showing {topic}?",
            "Based on the {topic_image}, {question}",
            "Study the {topic_image} carefully and answer: {question}"
        ]
        
        topic_image = image_data.get('title', 'image') if image_data else 'image'
        
        # Generate the question based on topic
        import random
        template = random.choice(templates)
        
        # Create question content based on topic
        question_content = self._generate_topic_question(topic, "image_essential")
        
        question_text = template.format(topic_image=topic_image, topic=topic, question=question_content)
        
        return {
            'question': question_text,
            'type': 'image_essential',
            'topic': topic,
            'requires_image': True,
            'image_data': image_data,
            'context': context,
            'answer': question_content.get('answer', ''),
            'hint': question_content.get('hint', 'Look carefully at the image to find the answer.')
        }
    
    def generate_visual_reasoning_question(self, topic: str, images: List[Dict] = None) -> Dict:
        """
        Generate a visual reasoning question.
        
        These questions require comparing or identifying images.
        """
        # Template questions for visual reasoning
        templates = [
            {
                'question': "Compare the two images of {topic} and describe one similarity and one difference.",
                'answer': "Similarity: [Students should identify a shared characteristic]. Difference: [Students should identify a distinguishing feature].",
                'type': 'compare'
            },
            {
                'question': "Which image shows {aspect} of {topic}? Explain your answer.",
                'answer': "Image [A/B/C] shows this because...",
                'type': 'identify'
            },
            {
                'question': "What changes can you observe between these images of {topic}?",
                'answer': "The changes include: [list observable changes]",
                'type': 'observe'
            },
            {
                'question': "Look at the images and identify which one represents {concept}.",
                'answer': "The correct image is: [identify]",
                'type': 'identify'
            }
        ]
        
        import random
        template = random.choice(templates)
        
        question_text = template['question'].format(topic=topic, aspect=template.get('aspect', 'different aspects'))
        
        return {
            'question': question_text,
            'type': 'visual_reasoning',
            'subtype': template['type'],
            'topic': topic,
            'requires_multiple_images': True,
            'images': images if images else [],
            'answer': template['answer'],
            'hint': 'Look carefully at both images and compare their features.'
        }
    
    def generate_image_enhanced_question(self, topic: str, question_data: Dict,
                                        relevant_images: List[Dict] = None) -> Dict:
        """
        Generate an image-enhanced question.
        
        These are text questions that have relevant images for context/decoration.
        """
        base_question = question_data.get('question', '')
        
        # Add image context
        image_context = ""
        if relevant_images and len(relevant_images) > 0:
            best_image = relevant_images[0]
            image_context = f"\n\n[Image: {best_image.get('title', 'related image')} - {best_image.get('description', '')}]"
        
        enhanced_question = base_question + image_context
        
        return {
            'question': enhanced_question,
            'type': 'image_enhanced',
            'topic': topic,
            'requires_image': False,  # Can be answered without image
            'has_decorative_image': relevant_images is not None and len(relevant_images) > 0,
            'images': relevant_images[:2] if relevant_images else [],  # Keep top 2 for decoration
            'answer': question_data.get('answer', ''),
            'options': question_data.get('options', []),
            'explanation': question_data.get('explanation', '')
        }
    
    def generate_image_labeling_question(self, topic: str, image_data: Dict,
                                         labels: List[str] = None) -> Dict:
        """
        Generate an image labeling question.
        
        These questions ask students to identify or label parts of an image.
        """
        # Template for labeling questions
        templates = [
            "Look at the {image_title}. Label the {label_hint}.",
            "What is labeled in this {image_type}?",
            "Identify and name the {label_hint} shown in the image.",
            "Label the following parts of the {image_type}: {labels}",
            "Point to or name the {label_hint} in this image."
        ]
        
        import random
        template = random.choice(templates)
        
        image_title = image_data.get('title', 'image').replace('File:', '')
        image_type = image_data.get('type', 'image')
        
        if labels:
            labels_str = ', '.join(labels[:3])  # Limit to 3 labels
            label_hint = f"parts: {labels_str}"
        else:
            label_hint = "main features"
        
        question_text = template.format(
            image_title=image_title,
            image_type=image_type,
            label_hint=label_hint
        )
        
        return {
            'question': question_text,
            'type': 'image_labeling',
            'topic': topic,
            'requires_image': True,
            'image_data': image_data,
            'labels': labels or [],
            'answer': labels[0] if labels else "",
            'hint': 'Look carefully at the image and identify the labeled parts.'
        }
    
    def _generate_topic_question(self, topic: str, question_type: str) -> Dict:
        """Generate a topic-specific question based on type"""
        
        # Questions database by topic and type
        question_db = {
            "Geography": {
                "image_essential": [
                    {"question": "What is the capital city of Mauritius?", "answer": "Port Louis"},
                    {"question": "Name the highest mountain in Mauritius.", "answer": "Piton de la Petite Rivière Noire"},
                    {"question": "Which district is shown in this map?", "answer": "[Based on map]"},
                    {"question": "What direction does the arrow point to?", "answer": "North"},
                    {"question": "What is the name of this physical feature?", "answer": "[Based on image]"}
                ],
                "image_labeling": [
                    {"question": "Label the compass directions on the map.", "answer": "N, S, E, W"},
                    {"question": "Name the mountain shown in the picture.", "answer": "Le Morne Brabant"},
                    {"question": "What is the name of this district?", "answer": "[Based on map]"}
                ]
            },
            "History": {
                "image_essential": [
                    {"question": "Who was this person?", "answer": "[Based on image]"},
                    {"question": "What event does this picture show?", "answer": "[Based on image]"},
                    {"question": "When was this building constructed?", "answer": "[Based on image/text]"}
                ],
                "image_labeling": [
                    {"question": "Name the historical building shown.", "answer": "[Based on image]"},
                    {"question": "Label the different parts of this artifact.", "answer": "[Based on image]"}
                ]
            },
            "default": {
                "image_essential": [
                    {"question": f"What do you see in this image related to {topic}?", "answer": "[Based on image]"},
                    {"question": f"Describe what is shown in this picture about {topic}.", "answer": "[Student's description]"}
                ],
                "image_labeling": [
                    {"question": f"Name the main features shown in this {topic} image.", "answer": "[Based on image]"}
                ]
            }
        }
        
        # Get topic-specific questions or use default
        topic_questions = question_db.get(topic, question_db.get("default", question_db["default"]))
        questions_for_type = topic_questions.get(question_type, question_db["default"].get(question_type, []))
        
        if not questions_for_type:
            questions_for_type = question_db["default"].get(question_type, [])
        
        import random
        if questions_for_type:
            return random.choice(questions_for_type)
        else:
            return {"question": f"Question about {topic}", "answer": ""}
    
    def process_question_with_images(self, question: str, topic: str,
                                      candidate_images: List[Dict] = None) -> Dict:
        """
        Main method: Process a question and find the best image pairing.
        
        This method:
        1. Determines the question type
        2. Finds relevant images if not provided
        3. Computes relevance scores
        4. Returns structured question with paired images
        """
        # Determine question type
        question_type = self.determine_question_type(question, topic)
        
        result = {
            'original_question': question,
            'topic': topic,
            'determined_type': question_type,
            'paired_images': [],
            'relevance_scores': []
        }
        
        # If no candidate images provided, search for relevant images
        if candidate_images is None or len(candidate_images) == 0:
            # Try to find relevant images using text similarity
            candidate_images = self.find_similar_images(question, top_k=10)
        
        if candidate_images and len(candidate_images) > 0:
            # Compute relevance scores for all candidates
            paired = self.pair_question_with_images(question, candidate_images)
            result['paired_images'] = paired[:3]  # Keep top 3
            result['relevance_scores'] = [p['relevance_score'] for p in paired[:3]]
            
            # Determine if image is essential based on scores
            if result['relevance_scores']:
                max_score = max(result['relevance_scores'])
                result['image_essential'] = max_score >= 0.7
                result['best_match_score'] = max_score
        
        return result
    
    def generate_multi_modal_questions(self, topic: str, num_questions: int = 5) -> List[Dict]:
        """
        Generate a batch of multi-modal questions of different types.
        
        Returns a mix of:
        - Image-essential questions
        - Visual reasoning questions
        - Image-enhanced questions
        - Image labeling questions
        
        Uses DIFFERENT images for each question type to ensure variety.
        """
        questions = []
        
        # Distribution of question types
        type_distribution = {
            'image_essential': max(1, num_questions // 4),
            'visual_reasoning': max(1, num_questions // 4),
            'image_labeling': max(1, num_questions // 4),
            'image_enhanced': max(1, num_questions // 4)
        }
        
        # Find relevant images for the topic
        relevant_images = self.find_similar_images(topic, top_k=10)
        
        # Track which images have been used to ensure diversity
        used_image_indices = set()
        
        # Get image by index, skipping already used ones
        def get_next_available_image(start_index=0):
            """Get the next available image that hasn't been used yet"""
            for i in range(start_index, len(relevant_images)):
                if i not in used_image_indices:
                    used_image_indices.add(i)
                    return relevant_images[i] if relevant_images else None
            # If all images used, cycle back but mark as used again
            if relevant_images:
                idx = start_index % len(relevant_images)
                return relevant_images[idx]
            return None
        
        def get_two_different_images(start_index=0):
            """Get two DIFFERENT images for visual reasoning"""
            img1 = get_next_available_image(start_index)
            img2 = get_next_available_image(start_index + 1)
            return [img1, img2] if img1 and img2 else [img1] if img1 else []
        
        def get_diverse_images_for_enhanced(start_index=0, count=2):
            """Get multiple diverse images for enhanced questions"""
            imgs = []
            for i in range(count):
                img = get_next_available_image(start_index + i)
                if img:
                    imgs.append(img)
            return imgs
        
        # Generate questions for each type using different images
        for qtype, count in type_distribution.items():
            for _ in range(count):
                if len(questions) >= num_questions:
                    break
                
                if qtype == 'image_essential':
                    # Use a different image for each image_essential question
                    img_data = get_next_available_image(len(used_image_indices))
                    q = self.generate_image_essential_question(topic, image_data=img_data)
                elif qtype == 'visual_reasoning':
                    # Use two DIFFERENT images for visual reasoning
                    imgs = get_two_different_images(len(used_image_indices))
                    q = self.generate_visual_reasoning_topic_question(topic, imgs)
                elif qtype == 'image_labeling':
                    # Use a different image for each labeling question
                    img_data = get_next_available_image(len(used_image_indices))
                    labels = self._get_labels_for_topic(topic)
                    q = self.generate_image_labeling_question(topic, img_data, labels)
                else:  # image_enhanced
                    # Use diverse images for enhanced questions
                    imgs = get_diverse_images_for_enhanced(len(used_image_indices), count=2)
                    q = self.generate_image_enhanced_question(topic, 
                        {'question': f'Question about {topic}', 'answer': 'Answer'}, 
                        imgs if imgs else relevant_images[:2])
                
                # Add relevance scores
                if q.get('images') or q.get('image_data'):
                    images_to_check = q.get('images', [q.get('image_data')]) if q.get('images') else [q.get('image_data')]
                    scores = []
                    for img in images_to_check:
                        if img:
                            score = self.compute_relevance_score(q['question'], img)
                            scores.append(score)
                    q['relevance_scores'] = scores
                    q['best_match_score'] = max(scores) if scores else 0.0
                
                questions.append(q)
        
        return questions[:num_questions]
    
    def generate_visual_reasoning_topic_question(self, topic: str, images: List[Dict]) -> Dict:
        """Generate a visual reasoning question for a specific topic"""
        
        templates = [
            {
                'question': f"Compare these two images related to {topic}. What is similar and what is different?",
                'answer': "Similarity: [Students identify shared features]. Difference: [Students identify distinguishing features].",
                'type': 'compare'
            },
            {
                'question': f"Which of these images best represents {topic}? Explain your choice.",
                'answer': "Image [A/B] best represents {topic} because...",
                'type': 'identify'
            },
            {
                'question': f"Observe the images showing {topic}. What changes or developments can you identify?",
                'answer': "The changes include: [list observable changes from the images]",
                'type': 'observe'
            },
            {
                'question': f"These images show different aspects of {topic}. Describe what you see in each image.",
                'answer': "Image 1 shows: [description]. Image 2 shows: [description].",
                'type': 'describe'
            }
        ]
        
        import random
        template = random.choice(templates)
        
        return {
            'question': template['question'],
            'type': 'visual_reasoning',
            'subtype': template['type'],
            'topic': topic,
            'requires_multiple_images': True,
            'images': images[:2] if images else [],
            'answer': template['answer'],
            'hint': 'Look carefully at each image and compare their features.'
        }
    
    def _get_labels_for_topic(self, topic: str) -> List[str]:
        """Get potential labels for a topic"""
        
        labels_db = {
            "Geography": ["capital city", "mountain", "river", "district", "coast", "plain"],
            "History": ["building", "monument", "person", "event", "artifact"],
            "default": ["feature", "landmark", "location", "area"]
        }
        
        return labels_db.get(topic, labels_db["default"])
    
    def save_question_image_pairs(self, questions: List[Dict], filename: str):
        """Save question-image pairs to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(questions, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(questions)} questions to {filename}")
    
    def load_question_image_pairs(self, filename: str) -> List[Dict]:
        """Load question-image pairs from JSON file"""
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)


class MultiModalQuestionGenerator:
    """
    High-level generator for multi-modal questions.
    Uses QuestionImagePairing to generate various types of questions.
    """
    
    def __init__(self, data_dir: str = "data", models_dir: str = "models"):
        self.pairing = QuestionImagePairing(data_dir, models_dir)
        
        # Load embeddings for similarity search
        self.pairing.load_embeddings_and_indexes()
    
    def generate_for_topic(self, topic: str, question_type: str = None) -> Dict:
        """
        Generate questions for a topic.
        
        Args:
            topic: The topic to generate questions for
            question_type: Specific type or None for auto-detection
            
        Returns:
            Dict with generated questions and metadata
        """
        # Find relevant images
        relevant_images = self.pairing.find_similar_images(topic, top_k=5)
        
        if question_type is None:
            # Auto-generate all types
            questions = self.pairing.generate_multi_modal_questions(topic)
        else:
            # Generate specific type
            if question_type == 'image_essential':
                img = relevant_images[0] if relevant_images else None
                questions = [self.pairing.generate_image_essential_question(topic, image_data=img)]
            elif question_type == 'visual_reasoning':
                questions = [self.pairing.generate_visual_reasoning_question(topic, relevant_images[:2])]
            elif question_type == 'image_labeling':
                img = relevant_images[0] if relevant_images else None
                labels = self.pairing._get_labels_for_topic(topic)
                questions = [self.pairing.generate_image_labeling_question(topic, img, labels)]
            elif question_type == 'image_enhanced':
                questions = [self.pairing.generate_image_enhanced_question(topic, 
                    {'question': f'Question about {topic}', 'answer': ''}, relevant_images)]
            else:
                questions = []
        
        return {
            'topic': topic,
            'question_type': question_type,
            'questions': questions,
            'relevant_images': relevant_images
        }
    
    def generate_batch(self, topics: List[str], questions_per_topic: int = 3) -> List[Dict]:
        """Generate questions for multiple topics"""
        all_questions = []
        
        for topic in topics:
            result = self.generate_for_topic(topic)
            all_questions.extend(result['questions'])
        
        return all_questions


if __name__ == "__main__":
    # Example usage
    print("Initializing Question-Image Pairing system...")
    
    pairing = QuestionImagePairing()
    
    # Load models and embeddings
    pairing.load_models()
    pairing.load_embeddings_and_indexes()
    
    # Test finding similar images
    test_query = "Mauritius map districts capital"
    print(f"\nSearching for images related to: {test_query}")
    similar_images = pairing.find_similar_images(test_query, top_k=5)
    
    print(f"\nFound {len(similar_images)} similar images:")
    for i, img in enumerate(similar_images[:3]):
        print(f"  {i+1}. {img.get('title', 'Untitled')} (score: {img.get('similarity_score', 0):.3f})")
    
    # Test question type determination
    test_questions = [
        "Look at the map and name the capital city",
        "Compare these two images of Port Louis",
        "What is the history of Mauritius?",
        "Label the parts of this map"
    ]
    
    print("\nQuestion type detection:")
    for q in test_questions:
        qtype = pairing.determine_question_type(q)
        print(f"  '{q[:50]}...' -> {qtype}")
    
    # Test multi-modal question generation
    print("\nGenerating multi-modal questions for 'Geography of Mauritius':")
    questions = pairing.generate_multi_modal_questions("Geography of Mauritius", num_questions=4)
    
    for i, q in enumerate(questions):
        print(f"\n{i+1}. Type: {q['type']}")
        print(f"   Question: {q['question'][:80]}...")
        if q.get('relevance_scores'):
            print(f"   Relevance: {q.get('best_match_score', 0):.3f}")
