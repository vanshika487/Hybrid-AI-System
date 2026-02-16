import os
import requests
import json
from PIL import Image
import io
from typing import List, Dict, Optional
import time
from urllib.parse import quote

class OpenLicenseImageRetriever:
    def __init__(self, cache_dir: str = "data/retrieved_images"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)

        # Wikimedia Commons API
        self.wikimedia_api = "https://commons.wikimedia.org/w/api.php"

        # Alternative APIs (fallback)
        self.pixabay_api = "https://pixabay.com/api/"
        self.pixabay_key = None  # Would need API key for Pixabay

    def search_wikimedia_images(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Search for images on Wikimedia Commons
        """
        images = []

        try:
            params = {
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": f"File:{query}",
                "gsrnamespace": 6,  # File namespace
                "gsrlimit": limit,
                "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata",
                "iiurlwidth": 300
            }

            response = requests.get(self.wikimedia_api, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if "query" in data and "pages" in data["query"]:
                for page_id, page in data["query"]["pages"].items():
                    if "imageinfo" in page and page["imageinfo"]:
                        img_info = page["imageinfo"][0]

                        # Check if image is suitable for children
                        if self._is_child_friendly(img_info):
                            image_data = {
                                "url": img_info["url"],
                                "title": page["title"],
                                "description": img_info.get("extmetadata", {}).get("ImageDescription", {}).get("value", ""),
                                "license": img_info.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "Unknown"),
                                "width": img_info.get("width", 0),
                                "height": img_info.get("height", 0),
                                "source": "wikimedia",
                                "query": query
                            }
                            images.append(image_data)

        except Exception as e:
            print(f"Wikimedia search failed: {str(e)}")

        return images

    def search_pixabay_images(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Search for images on Pixabay (requires API key)
        """
        images = []

        if not self.pixabay_key:
            return images

        try:
            params = {
                "key": self.pixabay_key,
                "q": query,
                "image_type": "photo",
                "orientation": "horizontal",
                "safesearch": "true",
                "per_page": limit
            }

            response = requests.get(self.pixabay_api, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            for hit in data.get("hits", []):
                image_data = {
                    "url": hit["webformatURL"],
                    "title": f"Pixabay_{hit['id']}",
                    "description": hit.get("tags", ""),
                    "license": "Pixabay License",
                    "width": hit.get("webformatWidth", 0),
                    "height": hit.get("webformatHeight", 0),
                    "source": "pixabay",
                    "query": query
                }
                images.append(image_data)

        except Exception as e:
            print(f"Pixabay search failed: {str(e)}")

        return images

    def retrieve_and_process_image(self, image_data: Dict, max_size: tuple = (512, 512)) -> Optional[Dict]:
        """
        Download, resize, and process an image
        """
        try:
            response = requests.get(image_data["url"], timeout=15, stream=True)
            response.raise_for_status()

            # Open image
            image = Image.open(io.BytesIO(response.content))

            # Convert to RGB if necessary
            if image.mode not in ('RGB', 'L'):
                image = image.convert('RGB')

            # Resize maintaining aspect ratio
            image.thumbnail(max_size, Image.Resampling.LANCZOS)

            # Generate filename
            safe_title = "".join(c for c in image_data["title"] if c.isalnum() or c in (' ', '-', '_')).rstrip()
            filename = f"{safe_title}_{int(time.time())}.jpg"
            filepath = os.path.join(self.cache_dir, filename)

            # Save image
            image.save(filepath, "JPEG", quality=85)

            # Generate ALT text
            alt_text = self._generate_alt_text(image_data)

            processed_data = {
                **image_data,
                "local_path": filepath,
                "alt_text": alt_text,
                "processed_size": image.size,
                "file_size": os.path.getsize(filepath)
            }

            return processed_data

        except Exception as e:
            print(f"Failed to process image {image_data.get('title', 'Unknown')}: {str(e)}")
            return None

    def search_and_retrieve(self, query: str, limit: int = 3) -> List[Dict]:
        """
        Search for and retrieve images from open-license sources
        """
        all_images = []

        # Try Wikimedia first
        wikimedia_images = self.search_wikimedia_images(query, limit)
        all_images.extend(wikimedia_images)

        # Try Pixabay if we have API key and need more images
        if len(all_images) < limit and self.pixabay_key:
            pixabay_images = self.search_pixabay_images(query, limit - len(all_images))
            all_images.extend(pixabay_images)

        # Process and download images
        processed_images = []
        for img_data in all_images[:limit]:
            processed = self.retrieve_and_process_image(img_data)
            if processed:
                processed_images.append(processed)

        return processed_images

    def _is_child_friendly(self, image_info: Dict) -> bool:
        """
        Basic check if image is suitable for children
        """
        # Check file extension
        url = image_info.get("url", "").lower()
        if not any(url.endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif']):
            return False

        # Check dimensions (avoid very small images)
        width = image_info.get("width", 0)
        height = image_info.get("height", 0)
        if width < 200 or height < 200:
            return False

        # Check license (prefer free licenses)
        extmetadata = image_info.get("extmetadata", {})
        license_info = extmetadata.get("LicenseShortName", {}).get("value", "").lower()

        # Accept common free licenses
        free_licenses = ["cc-by", "cc-by-sa", "cc0", "public domain", "gfdl"]
        if any(lic in license_info for lic in free_licenses):
            return True

        return False

    def _generate_alt_text(self, image_data: Dict) -> str:
        """
        Generate accessibility-friendly ALT text
        """
        title = image_data.get("title", "").replace("File:", "").replace("_", " ")
        description = image_data.get("description", "")
        query = image_data.get("query", "")

        # Build descriptive alt text
        alt_parts = []

        if title:
            alt_parts.append(f"Image: {title}")

        if description and len(description) < 100:
            alt_parts.append(description)

        if query:
            alt_parts.append(f"Related to: {query}")

        alt_text = ". ".join(alt_parts)

        # Ensure reasonable length
        if len(alt_text) > 150:
            alt_text = alt_text[:147] + "..."

        return alt_text or "Educational image"

    def get_images_for_topic(self, topic: str, context: str = "", num_images: int = 2) -> List[Dict]:
        """
        Get relevant images for a topic with context
        """
        # Build search query
        query_parts = [topic]
        if context:
            # Extract key terms from context
            key_terms = self._extract_key_terms(context)
            query_parts.extend(key_terms[:2])  # Add up to 2 key terms

        search_query = " ".join(query_parts)

        # Search and retrieve
        images = self.search_and_retrieve(search_query, num_images)

        return images

    def _extract_key_terms(self, text: str) -> List[str]:
        """
        Extract key terms from text (simple implementation)
        """
        # Remove common words and extract nouns/important terms
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'}

        words = text.lower().split()
        key_terms = [word for word in words if len(word) > 3 and word not in common_words]

        return list(set(key_terms))  # Remove duplicates

if __name__ == "__main__":
    # Example usage
    retriever = OpenLicenseImageRetriever()

    # Search for images
    images = retriever.search_and_retrieve("Mauritius history colonial", limit=3)

    print(f"Found {len(images)} images:")
    for img in images:
        print(f"- {img['title']}: {img['alt_text']}")
        print(f"  License: {img['license']}")
        print(f"  Local path: {img['local_path']}")
