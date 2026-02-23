from src.generate import QuestionGenerator

# Test the image retrieval
g = QuestionGenerator()

# Test with different topics and question types
test_cases = [
    ("Geography of Mauritius", "mcq"),
    ("Geography of Mauritius", "recall"),
    ("History of Mauritius", "mcq"),
    ("Climate and Weather", "mcq"),
]

for topic, qtype in test_cases:
    print(f"\n--- Testing: {topic} ({qtype}) ---")
    imgs = g._retrieve_images_for_topic(topic, qtype)
    print(f"Found {len(imgs)} images")
    for i, img in enumerate(imgs[:3]):
        print(f"  {i+1}. {img.get('path', 'N/A')}")
