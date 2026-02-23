"""
Script to regenerate text embeddings using CLIP instead of sentence-transformers
This ensures consistent 512-dimensional embeddings for both text and images
"""

import os
import json
import numpy as np
import faiss
import pickle
import torch
import open_clip
from typing import List, Dict, Tuple

# Configuration
DATA_DIR = "data"
MODELS_DIR = "models"

def load_clip_model():
    """Load CLIP model for text embeddings"""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model, _, preprocess = open_clip.create_model_and_transforms(
        "ViT-B-32", pretrained="laion2b_s34b_b79k", device=device
    )
    return model, preprocess, device

def generate_text_embeddings_clip(text_chunks: List[Dict], model, device) -> Tuple[np.ndarray, List[str]]:
    """
    Generate embeddings for text chunks using CLIP
    Returns: (embeddings_array, text_list)
    """
    texts = [chunk['text'] for chunk in text_chunks]
    print(f"Generating CLIP embeddings for {len(texts)} text chunks...")

    # Generate embeddings in batches
    batch_size = 100
    all_embeddings = []

    for i in range(0, len(texts), batch_size):
        batch_texts = texts[i:i+batch_size]
        
        # Tokenize text using CLIP
        text_tokens = open_clip.tokenize(batch_texts).to(device)
        
        # Get text features
        with torch.no_grad():
            batch_embeddings = model.encode_text(text_tokens)
            batch_embeddings = batch_embeddings.cpu().numpy()
        
        all_embeddings.append(batch_embeddings)
        print(f"Processed batch {i//batch_size + 1}/{(len(texts) + batch_size - 1)//batch_size}")

    embeddings = np.vstack(all_embeddings)
    print(f"Generated text embeddings with shape: {embeddings.shape}")

    return embeddings, texts

def create_faiss_index(embeddings: np.ndarray) -> faiss.Index:
    """
    Create FAISS index for embeddings
    """
    dimension = embeddings.shape[1]
    
    # Inner product (cosine similarity with normalized vectors)
    index = faiss.IndexFlatIP(dimension)
    
    # Normalize embeddings for cosine similarity
    faiss.normalize_L2(embeddings)
    
    # Add vectors to index
    index.add(embeddings)
    
    return index

def main():
    print("=" * 60)
    print("Regenerating Text Embeddings using CLIP")
    print("=" * 60)
    
    # Load text chunks
    text_chunks_path = os.path.join(DATA_DIR, 'text_chunks.json')
    if not os.path.exists(text_chunks_path):
        print(f"Error: {text_chunks_path} not found!")
        return
    
    with open(text_chunks_path, 'r', encoding='utf-8') as f:
        text_chunks = json.load(f)
    
    print(f"Loaded {len(text_chunks)} text chunks")
    
    # Load CLIP model
    print("\nLoading CLIP model...")
    model, _, device = load_clip_model()
    print(f"Using device: {device}")
    
    # Generate embeddings
    print("\nGenerating text embeddings...")
    embeddings, texts = generate_text_embeddings_clip(text_chunks, model, device)
    
    # Create FAISS index
    print("\nCreating FAISS index...")
    index = create_faiss_index(embeddings)
    
    # Save embeddings
    print("\nSaving embeddings and index...")
    embeddings_path = os.path.join(MODELS_DIR, "text_embeddings.npy")
    np.save(embeddings_path, embeddings)
    print(f"Saved embeddings to {embeddings_path}")
    
    # Save FAISS index
    index_path = os.path.join(MODELS_DIR, "text_index.faiss")
    faiss.write_index(index, index_path)
    print(f"Saved index to {index_path}")
    
    # Save metadata
    metadata_path = os.path.join(MODELS_DIR, "text_metadata.pkl")
    with open(metadata_path, 'wb') as f:
        pickle.dump(text_chunks, f)
    print(f"Saved metadata to {metadata_path}")
    
    print("\n" + "=" * 60)
    print("Text embeddings regenerated successfully!")
    print(f"New embedding dimension: {embeddings.shape[1]} (was 384)")
    print("=" * 60)

if __name__ == "__main__":
    main()
