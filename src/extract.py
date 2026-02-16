import os
import pdfplumber
import fitz  # PyMuPDF
from PIL import Image
import io
from typing import List, Dict, Tuple
import json

class PDFExtractor:
    def __init__(self, dataset_path: str):
        self.dataset_path = dataset_path

    def extract_text_with_metadata(self, pdf_path: str) -> List[Dict]:
        """
        Extract text from PDF with chunking and metadata (page, chapter)
        """
        chunks = []
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    # Simple chunking: split by paragraphs
                    paragraphs = text.split('\n\n')
                    for para_num, paragraph in enumerate(paragraphs):
                        if paragraph.strip():
                            chunk = {
                                'text': paragraph.strip(),
                                'page': page_num + 1,
                                'chunk_id': f"{os.path.basename(pdf_path)}_p{page_num+1}_c{para_num}",
                                'source': os.path.basename(pdf_path),
                                'metadata': {
                                    'page': page_num + 1,
                                    'paragraph': para_num,
                                    'total_pages': len(pdf.pages)
                                }
                            }
                            chunks.append(chunk)
        return chunks

    def extract_images_with_metadata(self, pdf_path: str) -> List[Dict]:
        """
        Extract images from PDF with metadata (page, context/caption)
        """
        images_data = []
        doc = fitz.open(pdf_path)

        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            image_list = page.get_images(full=True)

            for img_index, img in enumerate(image_list):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]

                # Get image position and surrounding text for context
                rect = page.get_image_rects(xref)[0] if page.get_image_rects(xref) else None

                # Extract text near the image for context
                if rect:
                    context_text = page.get_textbox(rect)
                else:
                    context_text = ""

                # Convert rect to serializable format
                rect_data = None
                if rect:
                    rect_data = {
                        'x0': rect.x0,
                        'y0': rect.y0,
                        'x1': rect.x1,
                        'y1': rect.y1
                    }

                image_data = {
                    'image_bytes': image_bytes,
                    'image_ext': image_ext,
                    'page': page_num + 1,
                    'image_id': f"{os.path.basename(pdf_path)}_p{page_num+1}_i{img_index}",
                    'source': os.path.basename(pdf_path),
                    'metadata': {
                        'page': page_num + 1,
                        'image_index': img_index,
                        'context_text': context_text[:200],  # Limit context length
                        'rect': rect_data
                    }
                }
                images_data.append(image_data)

        doc.close()
        return images_data

    def process_all_pdfs(self) -> Tuple[List[Dict], List[Dict]]:
        """
        Process all PDFs in the dataset directory
        Returns: (all_text_chunks, all_images_data)
        """
        all_text_chunks = []
        all_images_data = []

        for filename in os.listdir(self.dataset_path):
            if filename.lower().endswith('.pdf'):
                pdf_path = os.path.join(self.dataset_path, filename)
                print(f"Processing: {filename}")

                try:
                    # Extract text
                    text_chunks = self.extract_text_with_metadata(pdf_path)
                    all_text_chunks.extend(text_chunks)

                    # Extract images
                    images_data = self.extract_images_with_metadata(pdf_path)
                    all_images_data.extend(images_data)

                    print(f"  - Text chunks: {len(text_chunks)}")
                    print(f"  - Images: {len(images_data)}")

                except Exception as e:
                    print(f"Error processing {filename}: {str(e)}")

        return all_text_chunks, all_images_data

    def save_extracted_data(self, text_chunks: List[Dict], images_data: List[Dict], output_dir: str):
        """
        Save extracted text and image metadata to files
        """
        # Save text chunks
        with open(os.path.join(output_dir, 'text_chunks.json'), 'w', encoding='utf-8') as f:
            json.dump(text_chunks, f, indent=2, ensure_ascii=False)

        # Save image metadata (without actual image bytes for storage efficiency)
        images_metadata = []
        for img_data in images_data:
            metadata = img_data.copy()
            metadata.pop('image_bytes', None)  # Remove image bytes from metadata
            images_metadata.append(metadata)

        with open(os.path.join(output_dir, 'images_metadata.json'), 'w', encoding='utf-8') as f:
            json.dump(images_metadata, f, indent=2, ensure_ascii=False)

        # Save actual images to separate directory
        images_dir = os.path.join(output_dir, 'extracted_images')
        os.makedirs(images_dir, exist_ok=True)

        for img_data in images_data:
            try:
                image = Image.open(io.BytesIO(img_data['image_bytes']))
                image_path = os.path.join(images_dir, f"{img_data['image_id']}.{img_data['image_ext']}")
                image.save(image_path)
            except Exception as e:
                print(f"Error saving image {img_data['image_id']}: {str(e)}")

        print(f"Saved {len(text_chunks)} text chunks and {len(images_data)} images to {output_dir}")

if __name__ == "__main__":
    # Example usage
    dataset_path = r"C:\Users\hp\OneDrive\Desktop\DATASET PSAC"
    extractor = PDFExtractor(dataset_path)

    text_chunks, images_data = extractor.process_all_pdfs()

    # Save to data directory
    data_dir = "data"
    extractor.save_extracted_data(text_chunks, images_data, data_dir)
