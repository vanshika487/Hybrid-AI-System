import os
import json
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import torch
from PIL import Image
import open_clip
from typing import List, Dict, Tuple
import pickle

class EmbeddingGenerator:
    def __init__(self, data_dir: str = "data", models_dir: str = "models"):
        self.data_dir = data_dir
        self.models_dir = models_dir
        os.makedirs(self.models_dir, exist_ok=True)

        # Initialize models
        self.text_model = None
        self.image_model = None
        self.image_preprocess = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    def load_text_model(self):
        """Load CLIP model for text embeddings"""
        if self.text_model is None:
            print("Loading CLIP model for text embeddings...")
            self.text_model, _, _ = open_clip.create_model_and_transforms(
                "ViT-B-32", pretrained="laion2b_s34b_b79k", device=self.device
            )
        return self.text_model

    def load_image_model(self):
        """Load CLIP model for image embeddings"""
        if self.image_model is None:
            print("Loading CLIP model for image embeddings...")
            self.image_model, _, self.image_preprocess = open_clip.create_model_and_transforms(
                "ViT-B-32", pretrained="laion2b_s34b_b79k", device=self.device
            )
        return self.image_model, self.image_preprocess

    def generate_text_embeddings(self, text_chunks: List[Dict]) -> Tuple[np.ndarray, List[str]]:
        """
        Generate embeddings for text chunks
        Returns: (embeddings_array, text_list)
        """
        model = self.load_text_model()

        texts = [chunk['text'] for chunk in text_chunks]
        print(f"Generating embeddings for {len(texts)} text chunks...")

        # Generate embeddings in batches to manage memory
        batch_size = 100
        all_embeddings = []

        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i+batch_size]
            batch_embeddings = model.encode(batch_texts, convert_to_numpy=True, show_progress_bar=False)
            all_embeddings.append(batch_embeddings)

        embeddings = np.vstack(all_embeddings)
        print(f"Generated text embeddings with shape: {embeddings.shape}")

        return embeddings, texts

    def generate_image_embeddings(self, image_metadata: List[Dict], images_dir: str) -> Tuple[np.ndarray, List[str]]:
        """
        Generate embeddings for images
        Returns: (embeddings_array, image_paths)
        """
        model, preprocess = self.load_image_model()

        valid_images = []
        image_paths = []

        # Filter valid images and get paths
        for img_meta in image_metadata:
            img_path = os.path.join(images_dir, f"{img_meta['image_id']}.{img_meta['image_ext']}")
            if os.path.exists(img_path):
                try:
                    # Quick validation
                    with Image.open(img_path) as img:
                        img.verify()
                    valid_images.append(img_meta)
                    image_paths.append(img_path)
                except Exception as e:
                    print(f"Skipping invalid image {img_path}: {str(e)}")

        print(f"Generating embeddings for {len(valid_images)} images...")

        # Generate embeddings in batches
        batch_size = 50
        all_embeddings = []

        for i in range(0, len(image_paths), batch_size):
            batch_paths = image_paths[i:i+batch_size]
            batch_images = []

            for img_path in batch_paths:
                try:
                    image = preprocess(Image.open(img_path)).unsqueeze(0).to(self.device)
                    batch_images.append(image)
                except Exception as e:
                    print(f"Error processing {img_path}: {str(e)}")
                    continue

            if batch_images:
                image_input = torch.cat(batch_images, dim=0)
                with torch.no_grad():
                    batch_embeddings = model.encode_image(image_input).cpu().numpy()
                all_embeddings.append(batch_embeddings)

        if all_embeddings:
            embeddings = np.vstack(all_embeddings)
        else:
            embeddings = np.array([])

        print(f"Generated image embeddings with shape: {embeddings.shape}")
        return embeddings, image_paths

    def create_faiss_index(self, embeddings: np.ndarray, index_type: str = "IndexFlatIP") -> faiss.Index:
        """
        Create FAISS index for embeddings
        """
        dimension = embeddings.shape[1]

        if index_type == "IndexFlatIP":
            # Inner product (cosine similarity with normalized vectors)
            index = faiss.IndexFlatIP(dimension)
        elif index_type == "IndexIVFFlat":
            # IVF with flat quantizer (faster search for large datasets)
            nlist = min(100, max(4, int(np.sqrt(len(embeddings)))))
            quantizer = faiss.IndexFlatIP(dimension)
            index = faiss.IndexIVFFlat(quantizer, dimension, nlist)
            # Train the index
            embeddings_for_training = embeddings[:min(10000, len(embeddings))]  # Use subset for training
            index.train(embeddings_for_training)
        else:
            raise ValueError(f"Unsupported index type: {index_type}")

        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)

        # Add vectors to index
        index.add(embeddings)

        return index

    def save_embeddings_and_index(self, embeddings: np.ndarray, index: faiss.Index,
                                 metadata: List, embedding_type: str):
        """
        Save embeddings, index, and metadata
        """
        # Save embeddings
        embeddings_path = os.path.join(self.models_dir, f"{embedding_type}_embeddings.npy")
        np.save(embeddings_path, embeddings)

        # Save FAISS index
        index_path = os.path.join(self.models_dir, f"{embedding_type}_index.faiss")
        faiss.write_index(index, index_path)

        # Save metadata
        metadata_path = os.path.join(self.models_dir, f"{embedding_type}_metadata.pkl")
        with open(metadata_path, 'wb') as f:
            pickle.dump(metadata, f)

        print(f"Saved {embedding_type} embeddings and index to {self.models_dir}")

    def process_all_data(self):
        """
        Main function to process all extracted data and generate embeddings
        """
        # Load extracted data
        text_chunks_path = os.path.join(self.data_dir, 'text_chunks.json')
        images_metadata_path = os.path.join(self.data_dir, 'images_metadata.json')

        if not os.path.exists(text_chunks_path):
            print("Text chunks not found. Please run data extraction first.")
            return

        with open(text_chunks_path, 'r', encoding='utf-8') as f:
            text_chunks = json.load(f)

        # Generate text embeddings
        text_embeddings, text_list = self.generate_text_embeddings(text_chunks)
        text_index = self.create_faiss_index(text_embeddings, "IndexFlatIP")
        self.save_embeddings_and_index(text_embeddings, text_index, text_chunks, "text")

        # Generate image embeddings if images exist
        if os.path.exists(images_metadata_path):
            with open(images_metadata_path, 'r', encoding='utf-8') as f:
                images_metadata = json.load(f)

            images_dir = os.path.join(self.data_dir, 'extracted_images')
            if os.path.exists(images_dir) and images_metadata:
                image_embeddings, image_paths = self.generate_image_embeddings(images_metadata, images_dir)
                if len(image_embeddings) > 0:
                    image_index = self.create_faiss_index(image_embeddings, "IndexFlatIP")
                    self.save_embeddings_and_index(image_embeddings, image_index, images_metadata, "image")
                else:
                    print("No valid images found for embedding generation.")
            else:
                print("No extracted images found.")
        else:
            print("No image metadata found.")

        print("Embedding generation completed!")

if __name__ == "__main__":
    # Example usage
    generator = EmbeddingGenerator()
    generator.process_all_data()
