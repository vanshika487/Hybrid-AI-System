import os
import json
import numpy as np
import faiss
import pickle
from sentence_transformers import SentenceTransformer
import torch
from typing import List, Dict, Tuple, Optional
import open_clip

class RAGPipeline:
    def __init__(self, data_dir: str = "data", models_dir: str = "models"):
        self.data_dir = data_dir
        self.models_dir = models_dir

        # Initialize models and indices
        self.text_model = None
        self.image_model = None
        self.image_preprocess = None
        self.text_index = None
        self.image_index = None
        self.text_metadata = None
        self.image_metadata = None

        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    def load_text_model(self):
        """Load text embedding model"""
        if self.text_model is None:
            print("Loading text embedding model...")
            self.text_model = SentenceTransformer('all-MiniLM-L6-v2')
        return self.text_model

    def load_image_model(self):
        """Load CLIP model for image embeddings"""
        if self.image_model is None:
            print("Loading CLIP model...")
            self.image_model, _, self.image_preprocess = open_clip.create_model_and_transforms(
                "ViT-B-32", pretrained="laion2b_s34b_b79k", device=self.device
            )
        return self.image_model, self.image_preprocess

    def load_indices_and_metadata(self):
        """Load FAISS indices and metadata"""
        try:
            # Load text index and metadata
            text_index_path = os.path.join(self.models_dir, "text_index.faiss")
            text_metadata_path = os.path.join(self.models_dir, "text_metadata.pkl")

            if os.path.exists(text_index_path):
                self.text_index = faiss.read_index(text_index_path)
                with open(text_metadata_path, 'rb') as f:
                    self.text_metadata = pickle.load(f)
                print(f"Loaded text index with {self.text_index.ntotal} vectors")
            else:
                print("Text index not found. Please run embeddings generation first.")

            # Load image index and metadata
            image_index_path = os.path.join(self.models_dir, "image_index.faiss")
            image_metadata_path = os.path.join(self.models_dir, "image_metadata.pkl")

            if os.path.exists(image_index_path):
                self.image_index = faiss.read_index(image_index_path)
                with open(image_metadata_path, 'rb') as f:
                    self.image_metadata = pickle.load(f)
                print(f"Loaded image index with {self.image_index.ntotal} vectors")
            else:
                print("Image index not found. Some features may not be available.")

        except Exception as e:
            print(f"Error loading indices: {str(e)}")

    def retrieve_text(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Retrieve relevant text passages
        Uses CLIP text encoder to ensure consistent 512-dimensional embeddings
        """
        if self.text_index is None or self.image_model is None:
            print("Text retrieval not available. Please load models and indices first.")
            return []

        # Generate query embedding using CLIP (512-dimensional)
        model, _ = self.load_image_model()
        
        # Tokenize text
        text_tokens = open_clip.tokenize([query]).to(self.device)
        
        # Get text features using CLIP text encoder
        with torch.no_grad():
            query_embedding = model.encode_text(text_tokens)
            query_embedding = query_embedding.cpu().numpy()
            faiss.normalize_L2(query_embedding)

        # Search
        scores, indices = self.text_index.search(query_embedding, top_k)

        # Get results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.text_metadata):
                result = self.text_metadata[idx].copy()
                result['similarity_score'] = float(score)
                result['retrieval_type'] = 'text'
                results.append(result)

        return results

    def retrieve_images(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Retrieve relevant images based on text query
        """
        if self.image_index is None or self.image_model is None:
            print("Image retrieval not available. Please load models and indices first.")
            return []

        # Use text encoder from CLIP to encode text query
        model, _ = self.load_image_model()

        # Tokenize text
        text_tokens = open_clip.tokenize([query]).to(self.device)

        # Get text features
        with torch.no_grad():
            text_features = model.encode_text(text_tokens)
            text_features = text_features.cpu().numpy()
            faiss.normalize_L2(text_features)

        # Search
        scores, indices = self.image_index.search(text_features, top_k)

        # Get results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.image_metadata):
                result = self.image_metadata[idx].copy()
                result['similarity_score'] = float(score)
                result['retrieval_type'] = 'image'
                results.append(result)

        return results

    def retrieve_multimodal(self, query: str, text_top_k: int = 5, image_top_k: int = 3) -> Dict[str, List[Dict]]:
        """
        Retrieve both text and images for a query
        """
        text_results = self.retrieve_text(query, text_top_k)
        image_results = self.retrieve_images(query, image_top_k)

        return {
            'text': text_results,
            'images': image_results
        }

    def build_grounded_prompt(self, query: str, question_type: str = "general",
                             include_images: bool = True) -> Dict[str, str]:
        """
        Build a grounded prompt with retrieved context for question generation
        """
        # Retrieve relevant content
        retrieval_results = self.retrieve_multimodal(query)

        # Debug: print what was retrieved
        print(f"DEBUG: Retrieved {len(retrieval_results['text'])} text items, {len(retrieval_results['images'])} images")

        # Build concise context from text (limit to prevent token overflow)
        text_context = ""
        if retrieval_results['text']:
            text_context = "Key facts:\n"
            # Extract only the most relevant sentences (limit length)
            for i, text_item in enumerate(retrieval_results['text'][:2]):  # Limit to top 2
                print(f"DEBUG: Text item {i}: {text_item['text'][:100]}...")
                # Take first 2-3 sentences from each text chunk
                sentences = text_item['text'].split('.')[:3]
                relevant_text = '. '.join(sentences).strip()
                if len(relevant_text) > 200:  # Limit each chunk
                    relevant_text = relevant_text[:200] + "..."
                text_context += f"- {relevant_text}\n"

        # Build image context (keep minimal)
        image_context = ""
        image_paths = []
        if include_images and retrieval_results['images']:
            image_context = "Images available: "
            for img_item in retrieval_results['images'][:1]:  # Limit to top 1
                image_context += f"Image showing {img_item['metadata']['context_text'][:50]}..."
                # Get actual image path
                img_path = os.path.join(self.data_dir, 'extracted_images',
                                       f"{img_item['image_id']}.{img_item['image_ext']}")
                if os.path.exists(img_path):
                    image_paths.append(img_path)

        # Build concise prompt
        if question_type == "mcq":
            prompt = f"""Create a multiple choice question for children aged 7-9 about: {query}

{text_context}
{image_context}

Format exactly:
Question: [question here]
A) [option1]
B) [option2]
C) [option3]
D) [option4]
Answer: [correct letter]"""
        else:
            prompt = f"""Create a {question_type} question for children aged 7-9 about: {query}

{text_context}
{image_context}

Format exactly:
Question: [question here]
Answer: [answer here]"""

        print(f"DEBUG: Generated prompt length: {len(prompt)} characters")
        return {
            'prompt': prompt,
            'text_context': text_context,
            'image_context': image_context,
            'image_paths': image_paths,
            'retrieval_sources': retrieval_results
        }

    def generate_with_citations(self, query: str, question_type: str = "general") -> Dict:
        """
        Generate question with full traceability and citations
        """
        prompt_data = self.build_grounded_prompt(query, question_type)

        # Add citation information
        citations = []

        # Text citations
        for text_item in prompt_data['retrieval_sources']['text'][:3]:
            citations.append({
                'type': 'text',
                'source': text_item['source'],
                'page': text_item['page'],
                'chunk_id': text_item.get('chunk_id', ''),
                'similarity': text_item['similarity_score']
            })

        # Image citations
        for img_item in prompt_data['retrieval_sources']['images'][:2]:
            citations.append({
                'type': 'image',
                'source': img_item['source'],
                'page': img_item['page'],
                'image_id': img_item['image_id'],
                'similarity': img_item['similarity_score']
            })

        result = prompt_data.copy()
        result['citations'] = citations

        return result

    def initialize(self):
        """Initialize the RAG pipeline"""
        self.load_text_model()
        self.load_image_model()
        self.load_indices_and_metadata()
        print("RAG Pipeline initialized successfully!")

if __name__ == "__main__":
    # Example usage
    rag = RAGPipeline()
    rag.initialize()

    # Test retrieval
    query = "history of Mauritius"
    results = rag.retrieve_multimodal(query)
    print(f"Retrieved {len(results['text'])} text passages and {len(results['images'])} images")

    # Test prompt building
    prompt_data = rag.build_grounded_prompt(query, "mcq")
    print("Generated prompt with retrieved context")
