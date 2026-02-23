import os
import json
import torch
import logging
from transformers import GPT2LMHeadModel, GPT2Tokenizer
from peft import PeftModel
from typing import List, Dict, Optional
import re

# Set up logging
logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class QuestionGenerator:
    def __init__(self, model_dir: str = "models/fine_tuned_llm", rag_pipeline=None):
        self.model_dir = model_dir
        self.rag_pipeline = rag_pipeline
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # Fallback questions database - comprehensive questions for children aged 7-9
        self.fallback_questions = {
            "History of Mauritius": {
                "mcq": [
                    {
                        "question": "Who were the first settlers of Mauritius?",
                        "options": ["Dutch", "French", "British", "Portuguese"],
                        "answer": "Dutch"
                    },
                    {
                        "question": "In which year did the Dutch first arrive in Mauritius?",
                        "options": ["1598", "1638", "1715", "1810"],
                        "answer": "1598"
                    },
                    {
                        "question": "Which European power gave Mauritius its name?",
                        "options": ["Dutch", "French", "British", "Portuguese"],
                        "answer": "Dutch"
                    },
                    {
                        "question": "What was Mauritius originally called?",
                        "options": [" Isle de France", "Mauritius", "Ceylon", "Rodrigues"],
                        "answer": "Dutch"
                    },
                    {
                        "question": "Who brought enslaved people to Mauritius?",
                        "options": ["Dutch", "French", "British", "All of the above"],
                        "answer": "All of the above"
                    }
                ],
                "recall": [
                    {
                        "question": "When did the Dutch first arrive in Mauritius?",
                        "answer": "1598"
                    },
                    {
                        "question": "When did the French colonize Mauritius?",
                        "answer": "1715"
                    },
                    {
                        "question": "When did Mauritius become independent?",
                        "answer": "1968"
                    },
                    {
                        "question": "Who was the first Governor of Mauritius under British rule?",
                        "answer": "Sir Robert Townsend Farley"
                    },
                    {
                        "question": "What was the main crop grown by the Dutch in Mauritius?",
                        "answer": "Sugar cane"
                    }
                ],
                "comprehension": [
                    {
                        "question": "Why did the Dutch leave Mauritius?",
                        "answer": "The Dutch left Mauritius because the colony was not profitable and they faced difficulties with the climate and diseases."
                    },
                    {
                        "question": "How did the French transform Mauritius?",
                        "answer": "The French developed Mauritius as a strategic trading base, built Port Louis as a port, and introduced sugar cane plantations."
                    }
                ],
                "application": [
                    {
                        "question": "If you wanted to visit the place where the Dutch first landed in Mauritius, which town would you go to?",
                        "answer": "Port Mathurin"
                    },
                    {
                        "question": "Why is sugar cane important to Mauritius?",
                        "answer": "Sugar cane is important because it has been the main crop and export product of Mauritius for centuries."
                    }
                ],
                "fill_blanks": [
                    {
                        "question": "The Dutch first arrived in Mauritius in ____.",
                        "answer": "1598",
                        "blanks": ["1598"]
                    },
                    {
                        "question": "Mauritius was originally called ____ by the Dutch.",
                        "answer": "Mauritius",
                        "blanks": ["Mauritius"]
                    },
                    {
                        "question": "The Dutch left Mauritius because the colony was not ____.",
                        "answer": "profitable",
                        "blanks": ["profitable"]
                    },
                    {
                        "question": "The main crop grown by the Dutch in Mauritius was ____.",
                        "answer": "sugar cane",
                        "blanks": ["sugar cane"]
                    },
                    {
                        "question": "Mauritius gained independence in the year ____.",
                        "answer": "1968",
                        "blanks": ["1968"]
                    }
                ],
                "true_false": [
                    {
                        "question": "The Dutch were the first European settlers in Mauritius.",
                        "answer": "True",
                        "explanation": "The Dutch arrived in 1598 and were the first European settlers."
                    },
                    {
                        "question": "The French gave Mauritius its name.",
                        "answer": "False",
                        "explanation": "The Dutch gave Mauritius its name, calling it after Prince Maurice."
                    },
                    {
                        "question": "Mauritius became independent in 1968.",
                        "answer": "True",
                        "explanation": "Mauritius gained independence from Britain on March 12, 1968."
                    },
                    {
                        "question": "The Dutch successfully established a permanent colony in Mauritius.",
                        "answer": "False",
                        "explanation": "The Dutch abandoned Mauritius in 1710 due to difficulties."
                    },
                    {
                        "question": "Port Louis was the capital during Dutch rule.",
                        "answer": "True",
                        "explanation": "Port Louis has been the capital since the early days of settlement."
                    }
                ],
                "matching": [
                    {
                        "question": "Match the European power with their period of rule in Mauritius:",
                        "pairs": [
                            {"left": "Dutch", "right": "1598-1710"},
                            {"left": "French", "right": "1715-1810"},
                            {"left": "British", "right": "1810-1968"}
                        ]
                    },
                    {
                        "question": "Match the year with the event:",
                        "pairs": [
                            {"left": "1598", "right": "Dutch arrive"},
                            {"left": "1715", "right": "French colonization begins"},
                            {"left": "1810", "right": "British take control"},
                            {"left": "1968", "right": "Independence"}
                        ]
                    },
                    {
                        "question": "Match the governor with their nationality:",
                        "pairs": [
                            {"left": "Mahé de Labourdonnais", "right": "French"},
                            {"left": "Sir Robert Townsend Farley", "right": "British"},
                            {"left": "Didier de la Tour", "right": "French"}
                        ]
                    }
                ],
                "ordering": [
                    {
                        "question": "Order the European powers in the sequence they colonized Mauritius:",
                        "correct_order": ["Dutch", "French", "British"]
                    },
                    {
                        "question": "Arrange these events in chronological order:",
                        "correct_order": [
                            "Dutch arrive in Mauritius",
                            "French colonization begins",
                            "British take control",
                            "Mauritius gains independence"
                        ]
                    },
                    {
                        "question": "Order these years from earliest to latest:",
                        "correct_order": ["1598", "1715", "1810", "1968"]
                    }
                ]
            },
            "Geography of Mauritius": {
                "mcq": [
                    {
                        "question": "What is the capital city of Mauritius?",
                        "options": ["Port Louis", "Curepipe", "Vacoas", "Quatre Bornes"],
                        "answer": "Port Louis"
                    },
                    {
                        "question": "What is the highest mountain in Mauritius?",
                        "options": ["Piton de la Petite Rivière Noire", "Le Morne Brabant", "Mount Timor", "Piton des Neiges"],
                        "answer": "Piton de la Petite Rivière Noire"
                    },
                    {
                        "question": "Which ocean surrounds Mauritius?",
                        "options": ["Indian Ocean", "Pacific Ocean", "Atlantic Ocean", "Arabian Sea"],
                        "answer": "Indian Ocean"
                    },
                    {
                        "question": "What is the shape of Mauritius?",
                        "options": ["Heart-shaped", "Round", "Triangular", "Square"],
                        "answer": "Heart-shaped"
                    },
                    {
                        "question": "Which is the largest city in Mauritius?",
                        "options": ["Port Louis", "Curepipe", "Vacoas-Phoenix", "Beau Bassin-Rose Hill"],
                        "answer": "Port Louis"
                    }
                ],
                "recall": [
                    {
                        "question": "What is the highest mountain in Mauritius?",
                        "answer": "Piton de la Petite Rivière Noire"
                    },
                    {
                        "question": "What are the main cities in Mauritius?",
                        "answer": "Port Louis, Curepipe, Vacoas-Phoenix, Beau Bassin-Rose Hill, and Quatre Bornes"
                    },
                    {
                        "question": "What is the national flower of Mauritius?",
                        "answer": "Trochetia"
                    },
                    {
                        "question": "Which countries are near Mauritius?",
                        "answer": "Madagascar, Réunion, and Seychelles"
                    }
                ],
                "comprehension": [
                    {
                        "question": "Why is Mauritius called a island nation?",
                        "answer": "Mauritius is called an island nation because it is completely surrounded by the Indian Ocean and has no land borders with any country."
                    },
                    {
                        "question": "How does the climate affect life in Mauritius?",
                        "answer": "The warm tropical climate makes Mauritius a popular beach destination and allows sugar cane and other tropical crops to grow well."
                    }
                ],
                "application": [
                    {
                        "question": "If you wanted to go to the beach in Mauritius, which coast would you visit?",
                        "answer": "The east coast (for example, Belle Mare) or the west coast (for example, Le Morne)"
                    },
                    {
                        "question": "Why do most people in Mauritius live in the plains rather than in the mountains?",
                        "answer": "Most people live in the plains because the land is flatter, easier to build on, and more suitable for agriculture."
                    }
                ],
                "image_labeling": [
                    {
                        "question": "Look at the map of Mauritius. What is the capital city? Label it on the map.",
                        "answer": "Port Louis",
                        "image_id": "HIS&GEO_G4_PUPILS_web2023.pdf_p10_i0",
                        "image_ext": "jpeg",
                        "label_hint": "The capital city is marked on the map"
                    },
                    {
                        "question": "Look at the compass rose. What does N stand for?",
                        "answer": "North",
                        "image_id": "HIS&GEO_G4_PUPILS_web2023.pdf_p16_i0",
                        "image_ext": "jpeg",
                        "label_hint": "N, E, S, W are the cardinal directions"
                    },
                    {
                        "question": "Look at the map showing the districts. Can you name the district shown in the picture?",
                        "answer": "Rivière du Rempart",
                        "image_id": "HIS&GEO_G4_PUPILS_web2023.pdf_p10_i0",
                        "image_ext": "jpeg",
                        "label_hint": "Look for the district name on the map"
                    },
                    {
                        "question": "What direction is shown by the arrow on the compass?",
                        "answer": "East",
                        "image_id": "HIS&GEO_G4_PUPILS_web2023.pdf_p16_i1",
                        "image_ext": "jpeg",
                        "label_hint": "The sun rises in this direction"
                    },
                    {
                        "question": "Look at the picture of the mountain. What is the name of this mountain?",
                        "answer": "Le Morne Brabant",
                        "image_id": "HIS&GEO_G4_PUPILS_web2023.pdf_p11_i0",
                        "image_ext": "jpeg",
                        "label_hint": "This is a famous landmark in Mauritius"
                    }
                ],
                "fill_blanks": [
                    {
                        "question": "The capital city of Mauritius is ____.",
                        "answer": "Port Louis",
                        "blanks": ["Port Louis"]
                    },
                    {
                        "question": "Mauritius is surrounded by the ____ Ocean.",
                        "answer": "Indian",
                        "blanks": ["Indian"]
                    },
                    {
                        "question": "The highest mountain in Mauritius is ____.",
                        "answer": "Piton de la Petite Rivière Noire",
                        "blanks": ["Piton de la Petite Rivière Noire"]
                    },
                    {
                        "question": "Mauritius is located in the ____ Ocean.",
                        "answer": "Indian",
                        "blanks": ["Indian"]
                    },
                    {
                        "question": "The national flower of Mauritius is ____.",
                        "answer": "Trochetia",
                        "blanks": ["Trochetia"]
                    }
                ],
                "true_false": [
                    {
                        "question": "Port Louis is the capital city of Mauritius.",
                        "answer": "True",
                        "explanation": "Port Louis is the capital and largest city of Mauritius."
                    },
                    {
                        "question": "Mauritius is surrounded by the Atlantic Ocean.",
                        "answer": "False",
                        "explanation": "Mauritius is surrounded by the Indian Ocean."
                    },
                    {
                        "question": "Mauritius is heart-shaped.",
                        "answer": "True",
                        "explanation": "Mauritius is often described as heart-shaped."
                    },
                    {
                        "question": "Le Morne Brabant is the highest mountain in Mauritius.",
                        "answer": "False",
                        "explanation": "Piton de la Petite Rivière Noire is the highest mountain."
                    },
                    {
                        "question": "Mauritius has a tropical climate.",
                        "answer": "True",
                        "explanation": "Mauritius has a warm tropical climate."
                    }
                ],
                "matching": [
                    {
                        "question": "Match the city with its description:",
                        "pairs": [
                            {"left": "Port Louis", "right": "Capital city"},
                            {"left": "Curepipe", "right": "Shopping hub"},
                            {"left": "Vacoas-Phoenix", "right": "Largest city"},
                            {"left": "Quatre Bornes", "right": "Market town"}
                        ]
                    },
                    {
                        "question": "Match the landmark with its location:",
                        "pairs": [
                            {"left": "Le Morne Brabant", "right": "Southwest coast"},
                            {"left": "Piton de la Petite Rivière Noire", "right": "Central plateau"},
                            {"left": "Trou aux Cerfs", "right": "Curepipe"},
                            {"left": "Seven Colored Earths", "right": "Chamarel"}
                        ]
                    },
                    {
                        "question": "Match the ocean with its direction from Mauritius:",
                        "pairs": [
                            {"left": "East", "right": "Indian Ocean"},
                            {"left": "West", "right": "Indian Ocean"},
                            {"left": "North", "right": "Indian Ocean"},
                            {"left": "South", "right": "Indian Ocean"}
                        ]
                    }
                ],
                "ordering": [
                    {
                        "question": "Order these districts from north to south:",
                        "correct_order": ["Rivière du Rempart", "Pamplemousses", "Moka", "Port Louis", "Plaines Wilhems"]
                    },
                    {
                        "question": "Order these cities by population (largest to smallest):",
                        "correct_order": ["Port Louis", "Curepipe", "Vacoas-Phoenix", "Beau Bassin-Rose Hill", "Quatre Bornes"]
                    },
                    {
                        "question": "Order these beaches from north to east:",
                        "correct_order": ["Grand Baie", "Belle Mare", "Trou d'Eau Douce", "Le Morne"]
                    }
                ]
            },
            "Colonial History": {
                "mcq": [
                    {
                        "question": "Which European power controlled Mauritius for the longest time?",
                        "options": ["Dutch", "French", "British", "Portuguese"],
                        "answer": "British"
                    },
                    {
                        "question": "When did British take control of Mauritius?",
                        "options": ["1715", "1767", "1810", "1840"],
                        "answer": "1810"
                    },
                    {
                        "question": "What was the main language during French rule?",
                        "options": ["English", "French", "Creole", "Dutch"],
                        "answer": "French"
                    },
                    {
                        "question": "Who was the famous French Governor of Mauritius?",
                        "options": ["Mahé de Labourdonnais", "Sir Robert Farley", "Sir John Shaw", "Sir William Gomm"],
                        "answer": "Mahé de Labourdonnais"
                    },
                    {
                        "question": "What was the capital during French rule?",
                        "options": ["Port Louis", "Port Mathurin", "Curepipe", "Moka"],
                        "answer": "Port Louis"
                    }
                ],
                "recall": [
                    {
                        "question": "In which year did Mauritius become independent?",
                        "answer": "1968"
                    },
                    {
                        "question": "When did Mauritius become a British colony?",
                        "answer": "1810"
                    },
                    {
                        "question": "Who was the first Prime Minister of Mauritius?",
                        "answer": "Sir Seewoosagur Ramgoolam"
                    }
                ],
                "comprehension": [
                    {
                        "question": "Why was Mauritius important to the British Empire?",
                        "answer": "Mauritius was important because of its strategic location on the trade route between Europe and Asia, and its sugar production."
                    },
                    {
                        "question": "How did British rule change Mauritius?",
                        "answer": "The British brought new laws, the English language, and developed the education system and infrastructure."
                    }
                ],
                "application": [
                    {
                        "question": "If you visit the Blue Penny Museum, what historical period would you learn about?",
                        "answer": "The colonial period, particularly the British rule and the famous postal stamps."
                    }
                ],
                "fill_blanks": [
                    {
                        "question": "The British took control of Mauritius in the year ____.",
                        "answer": "1810",
                        "blanks": ["1810"]
                    },
                    {
                        "question": "Mauritius gained independence in the year ____.",
                        "answer": "1968",
                        "blanks": ["1968"]
                    },
                    {
                        "question": "The main language during French rule was ____.",
                        "answer": "French",
                        "blanks": ["French"]
                    },
                    {
                        "question": "The famous French Governor of Mauritius was ____ de Labourdonnais.",
                        "answer": "Mahé",
                        "blanks": ["Mahé"]
                    },
                    {
                        "question": "Port Louis was the ____ during both French and British rule.",
                        "answer": "capital",
                        "blanks": ["capital"]
                    }
                ],
                "true_false": [
                    {
                        "question": "The British controlled Mauritius for the longest time.",
                        "answer": "True",
                        "explanation": "British rule lasted from 1810 to 1968 (158 years), longer than Dutch (112 years), French (95 years), or Portuguese (short period)."
                    },
                    {
                        "question": "Mahé de Labourdonnais was a British Governor.",
                        "answer": "False",
                        "explanation": "Mahé de Labourdonnais was a French Governor who served from 1735 to 1746."
                    },
                    {
                        "question": "French was the main language during British rule.",
                        "answer": "False",
                        "explanation": "English became the official language during British rule, though French remained widely spoken."
                    },
                    {
                        "question": "Sir Seewoosagur Ramgoolam was the first Prime Minister of Mauritius.",
                        "answer": "True",
                        "explanation": "Sir Seewoosagur Ramgoolam became the first Prime Minister after independence in 1968."
                    },
                    {
                        "question": "The Blue Penny Museum displays colonial-era stamps.",
                        "answer": "True",
                        "explanation": "The Blue Penny Museum in Port Louis displays the famous Mauritius Penny Red and Two Pence Blue stamps from the colonial era."
                    }
                ],
                "matching": [
                    {
                        "question": "Match the colonial period with its years:",
                        "pairs": [
                            {"left": "Dutch rule", "right": "1598-1710"},
                            {"left": "French rule", "right": "1715-1810"},
                            {"left": "British rule", "right": "1810-1968"}
                        ]
                    },
                    {
                        "question": "Match the governor with their nationality:",
                        "pairs": [
                            {"left": "Mahé de Labourdonnais", "right": "French"},
                            {"left": "Sir Robert Townsend Farley", "right": "British"},
                            {"left": "Didier de la Tour", "right": "French"}
                        ]
                    },
                    {
                        "question": "Match the year with the event:",
                        "pairs": [
                            {"left": "1598", "right": "Dutch arrive"},
                            {"left": "1715", "right": "French colonization begins"},
                            {"left": "1810", "right": "British take control"},
                            {"left": "1968", "right": "Independence"}
                        ]
                    }
                ],
                "ordering": [
                    {
                        "question": "Order the European powers in the sequence they colonized Mauritius:",
                        "correct_order": ["Dutch", "French", "British"]
                    },
                    {
                        "question": "Arrange these events in chronological order:",
                        "correct_order": [
                            "Dutch arrive in Mauritius",
                            "French colonization begins",
                            "British take control",
                            "Mauritius gains independence"
                        ]
                    },
                    {
                        "question": "Order these years from earliest to latest:",
                        "correct_order": ["1598", "1715", "1810", "1968"]
                    }
                ]
            },
            "Independence Movement": {
                "mcq": [
                    {
                        "question": "Who was the first Prime Minister of Mauritius?",
                        "options": ["Sir Seewoosagur Ramgoolam", "Maurice Rault", "Sir John Major", "Sir Anerood Jugnauth"],
                        "answer": "Sir Seewoosagur Ramgoolam"
                    },
                    {
                        "question": "In which year did Mauritius gain independence?",
                        "options": ["1960", "1968", "1970", "1992"],
                        "answer": "1968"
                    }
                ],
                "recall": [
                    {
                        "question": "In which year did Mauritius become independent?",
                        "answer": "1968"
                    },
                    {
                        "question": "Who was the Father of Independence in Mauritius?",
                        "answer": "Sir Seewoosagur Ramgoolam"
                    }
                ]
            },
            "Natural Resources": {
                "mcq": [
                    {
                        "question": "What is the main natural resource of Mauritius?",
                        "options": ["Sugar cane", "Tea", "Coffee", "Cotton"],
                        "answer": "Sugar cane"
                    },
                    {
                        "question": "What mineral is found in Mauritius?",
                        "options": ["Basalt", "Gold", "Diamond", "Coal"],
                        "answer": "Basalt"
                    }
                ],
                "recall": [
                    {
                        "question": "What are the main natural resources of Mauritius?",
                        "answer": "Sugar cane, fish, and minerals like basalt"
                    }
                ]
            },
            "Climate and Weather": {
                "mcq": [
                    {
                        "question": "What type of climate does Mauritius have?",
                        "options": ["Tropical", "Desert", "Temperate", "Arctic"],
                        "answer": "Tropical"
                    },
                    {
                        "question": "When is the cyclone season in Mauritius?",
                        "options": ["December to March", "April to June", "July to September", "October to November"],
                        "answer": "December to March"
                    }
                ],
                "recall": [
                    {
                        "question": "What is the weather like in Mauritius?",
                        "answer": "Mauritius has a warm tropical climate with temperatures between 20°C and 30°C"
                    }
                ]
            },
            "Population and Culture": {
                "mcq": [
                    {
                        "question": "What is the main language spoken in Mauritius?",
                        "options": ["English", "French", "Creole", "Mauritian Bhojpuri"],
                        "answer": "Creole"
                    },
                    {
                        "question": "What religions are practiced in Mauritius?",
                        "options": ["Hinduism only", "Christianity only", "Islam only", "Hinduism, Christianity, Islam, and Buddhism"],
                        "answer": "Hinduism, Christianity, Islam, and Buddhism"
                    }
                ],
                "recall": [
                    {
                        "question": "What languages are spoken in Mauritius?",
                        "answer": "English (official), Creole, French, and Mauritian Bhojpuri"
                    }
                ]
            },
            "Economy and Trade": {
                "mcq": [
                    {
                        "question": "What is the main export of Mauritius?",
                        "options": ["Sugar", "Rice", "Textiles", "Electronics"],
                        "answer": "Sugar"
                    },
                    {
                        "question": "Which sector is important to Mauritius economy?",
                        "options": ["Tourism", "Mining", "Fishing", "Manufacturing"],
                        "answer": "Tourism"
                    }
                ],
                "recall": [
                    {
                        "question": "What are the main industries in Mauritius?",
                        "answer": "Sugar, textiles, tourism, and financial services"
                    }
                ]
            },
            "Tourism in Mauritius": {
                "mcq": [
                    {
                        "question": "What is Mauritius famous for?",
                        "options": ["Beaches only", "Beaches and luxury resorts", "Mountains only", "Deserts"],
                        "answer": "Beaches and luxury resorts"
                    },
                    {
                        "question": "What is a popular tourist activity in Mauritius?",
                        "options": ["Skiing", "Snorkeling and diving", "Desert safari", "Mountain climbing"],
                        "answer": "Snorkeling and diving"
                    }
                ],
                "recall": [
                    {
                        "question": "Why do tourists visit Mauritius?",
                        "answer": "Tourists visit Mauritius for its beautiful beaches, clear blue water, luxury resorts, and outdoor activities"
                    }
                ]
            },
            "Environmental Conservation": {
                "mcq": [
                    {
                        "question": "What animal is protected in Mauritius?",
                        "options": ["Dodo", "Giant tortoise", "Sea turtle", "All of the above"],
                        "answer": "All of the above"
                    },
                    {
                        "question": "What is being done to protect the environment in Mauritius?",
                        "options": ["Creating national parks", "Banning plastic bags", "Protecting coral reefs", "All of the above"],
                        "answer": "All of the above"
                    }
                ],
                "recall": [
                    {
                        "question": "What endangered animal is native to Mauritius?",
                        "answer": "The Pink Pigeon and the Mauritius Kestrel"
                    }
                ]
            }
        }

    def _retrieve_images_for_topic(self, topic: str, question_type: str) -> List[Dict]:
        """
        Retrieve images for a given topic and question type from the fallback questions database.
        
        Args:
            topic: The topic to retrieve images for
            question_type: The type of question (e.g., 'mcq', 'image_labeling')
            
        Returns:
            List of image dictionaries with path, image_id, context, etc.
        """
        images_list = []
        
        # Find the matching topic in fallback questions
        topic_key = None
        for key in self.fallback_questions.keys():
            if key.lower() in topic.lower() or topic.lower() in key.lower():
                topic_key = key
                break
        
        if not topic_key:
            # Try to find images using topic-based search in images_metadata.json
            return self._search_images_by_topic(topic)
        
        # For image_labeling questions, try to get images from the fallback database
        if question_type == "image_labeling":
            if question_type in self.fallback_questions[topic_key]:
                for q in self.fallback_questions[topic_key][question_type]:
                    if 'image_id' in q and 'image_ext' in q:
                        img_path = os.path.join('data', 'extracted_images', 
                                               f"{q['image_id']}.{q['image_ext']}")
                        images_list.append({
                            'path': img_path,
                            'image_id': q.get('image_id', ''),
                            'context_text': q.get('label_hint', ''),
                            'page': 0,
                            'source': 'fallback_database',
                            'similarity_score': 1.0
                        })
        
        # Also check if there are any questions with images in other types
        # that might be relevant for illustration purposes
        if not images_list and question_type != "image_labeling":
            # Check if there are any image_labeling questions for this topic
            # that we could use as illustrations
            if "image_labeling" in self.fallback_questions[topic_key]:
                sample_questions = self.fallback_questions[topic_key]["image_labeling"]
                if sample_questions and 'image_id' in sample_questions[0] and 'image_ext' in sample_questions[0]:
                    q = sample_questions[0]
                    img_path = os.path.join('data', 'extracted_images', 
                                           f"{q['image_id']}.{q['image_ext']}")
                    images_list.append({
                        'path': img_path,
                        'image_id': q.get('image_id', ''),
                        'context_text': q.get('label_hint', ''),
                        'page': 0,
                        'source': 'fallback_database',
                        'similarity_score': 0.8
                    })
        
        # If still no images found, search in images_metadata.json
        if not images_list:
            images_list = self._search_images_by_topic(topic)
        
        return images_list
    
    def _search_images_by_topic(self, topic: str) -> List[Dict]:
        """
        Search for images related to a topic using the images_metadata.json file.
        
        Args:
            topic: The topic to search images for
            
        Returns:
            List of image dictionaries with path, image_id, context, etc.
        """
        import json
        images_list = []
        
        # Define topic keywords for matching
        topic_keywords = self._get_topic_keywords(topic)
        
        # Load images metadata
        metadata_path = os.path.join('data', 'images_metadata.json')
        if not os.path.exists(metadata_path):
            return images_list
        
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                images_metadata = json.load(f)
        except Exception as e:
            print(f"Error loading images metadata: {e}")
            return images_list
        
        # Search for matching images
        for img_data in images_metadata:
            context_text = img_data.get('metadata', {}).get('context_text', '').lower()
            source = img_data.get('source', '').lower()
            
            # Check if any keyword matches
            matched = False
            for keyword in topic_keywords:
                if keyword.lower() in context_text or keyword.lower() in source:
                    matched = True
                    break
            
            if matched:
                image_id = img_data.get('image_id', '')
                image_ext = img_data.get('image_ext', 'jpeg')
                img_path = os.path.join('data', 'extracted_images', 
                                       f"{image_id}.{image_ext}")
                
                # Only add if image file exists
                if os.path.exists(img_path):
                    images_list.append({
                        'path': img_path,
                        'image_id': image_id,
                        'context_text': img_data.get('metadata', {}).get('context_text', ''),
                        'page': img_data.get('page', 0),
                        'source': img_data.get('source', ''),
                        'similarity_score': 0.7,
                        'topic_matched': True
                    })
        
        # Return up to 3 most relevant images
        return images_list[:3]
    
    def _get_topic_keywords(self, topic: str) -> List[str]:
        """
        Get keywords for topic-based image search.
        
        Args:
            topic: The topic to get keywords for
            
        Returns:
            List of keywords for matching
        """
        # Topic to keywords mapping
        topic_keywords = {
            "history of mauritius": ["mauritius", "dutch", "french", "british", "colonial", "history", "port louis"],
            "geography of mauritius": ["mauritius", "map", "geography", "district", "port louis", "mountain", "river", "coast"],
            "colonial history": ["colonial", "dutch", "french", "british", "history", "colonial", "plantation"],
            "independence movement": ["independence", "1968", "ramgoolam", "flag", "nation"],
            "natural resources": ["sugar", "cane", "agriculture", "fishing", "ocean", "sea"],
            "climate and weather": ["weather", "rain", "sun", "cyclone", "climate", "temperature"],
            "population and culture": ["people", "population", "culture", "language", "religion"],
            "economy and trade": ["economy", "trade", "sugar", "export", "tourism", "business"],
            "tourism in mauritius": ["tourism", "beach", "hotel", "resort", "tourist"],
            "environmental conservation": ["environment", "conservation", "nature", "park", "protected", "dodo"]
        }
        
        topic_lower = topic.lower()
        for key, keywords in topic_keywords.items():
            if key in topic_lower or topic_lower in key:
                return keywords
        
        # Default: return the topic itself as keyword
        return [topic]

    def load_model(self):
        """Load the fine-tuned model"""
        if self.model is None:
            print("Loading model...")
            base_model = GPT2LMHeadModel.from_pretrained("gpt2")
            self.tokenizer = GPT2Tokenizer.from_pretrained("gpt2")
            self.tokenizer.pad_token = self.tokenizer.eos_token

            # Load PEFT model if it exists
            try:
                if os.path.exists(self.model_dir) and os.path.exists(os.path.join(self.model_dir, "adapter_config.json")):
                    self.model = PeftModel.from_pretrained(base_model, self.model_dir)
                    print("Loaded fine-tuned PEFT model")
                else:
                    self.model = base_model
                    print("Using base GPT-2 model (fine-tuned model not available)")
            except Exception as e:
                print(f"Error loading fine-tuned model: {e}. Using base model.")
                self.model = base_model

            self.model.to(self.device)
            self.model.eval()

    def generate_question(self, topic: str, question_type: str = "mcq",
                         difficulty: str = "medium", include_images: bool = True,
                         use_ai: bool = False) -> Dict:
        """
        Generate a single question with RAG context
        """
        # Check if we have a fine-tuned model available
        has_fine_tuned_model = os.path.exists(self.model_dir) and os.path.exists(os.path.join(self.model_dir, "adapter_config.json"))

        # Use fallback questions by default for reliable, professional output
        # Only use AI generation if explicitly requested and fine-tuned model is available
        if not use_ai or not has_fine_tuned_model:
            question_data = self.get_fallback_question(topic, question_type)
            question_data['generated_with_ai'] = False
            question_data['fallback_used'] = True

            # Add metadata
            question_data.update({
                'topic': topic,
                'type': question_type,
                'difficulty': difficulty,
                'generated_with_rag': False,
                'prompt_used': 'Fallback question database',
                'raw_generated_text': 'Using curated fallback question'
            })
            
            # Retrieve images even for fallback questions if include_images is True
            if include_images:
                images_list = self._retrieve_images_for_topic(topic, question_type)
                if images_list:
                    question_data['images'] = images_list
            
            return question_data

        # AI generation path (only if fine-tuned model available and explicitly requested)
        if self.model is None:
            self.load_model()

        # Build grounded prompt using RAG
        if self.rag_pipeline:
            prompt_data = self.rag_pipeline.build_grounded_prompt(
                topic, question_type, include_images
            )
            prompt = prompt_data['prompt']
        else:
            # Fallback prompt without RAG - more structured
            if question_type == "mcq":
                prompt = f"""Generate a multiple choice question about {topic} for children aged 7-9.

Format your response exactly like this:
Question: [Write the question here]
A) [Option 1]
B) [Option 2]
C) [Option 3]
D) [Option 4]
Answer: [Correct option letter]"""
            else:
                prompt = f"""Generate a {question_type} question about {topic} for children aged 7-9.

Format your response exactly like this:
Question: [Write the question here]
Answer: [Write the answer here]"""

        # Generate question
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

        # Truncate input if too long for GPT-2 (max 1024 tokens)
        max_input_length = 1024 - 150  # Reserve space for generated tokens
        if inputs['input_ids'].shape[1] > max_input_length:
            inputs['input_ids'] = inputs['input_ids'][:, -max_input_length:]
            if 'attention_mask' in inputs:
                inputs['attention_mask'] = inputs['attention_mask'][:, -max_input_length:]

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=150,
                min_new_tokens=50,
                num_return_sequences=1,
                temperature=0.8,
                do_sample=True,
                top_p=0.95,
                top_k=50,
                repetition_penalty=1.2,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )

        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        # Remove the prompt from the generated text
        if prompt in generated_text:
            generated_text = generated_text.replace(prompt, '').strip()

        # Parse the generated question
        question_data = self.parse_generated_question(generated_text, question_type)

        # Check if AI generation failed and use fallback
        ai_failed = self.is_ai_generation_failed(question_data, question_type, generated_text)

        if ai_failed:
            question_data = self.get_fallback_question(topic, question_type)
            question_data['generated_with_ai'] = False
            question_data['fallback_used'] = True
        else:
            question_data['generated_with_ai'] = True
            question_data['fallback_used'] = False

        # Add metadata
        question_data.update({
            'topic': topic,
            'type': question_type,
            'difficulty': difficulty,
            'generated_with_rag': self.rag_pipeline is not None,
            'prompt_used': prompt,
            'raw_generated_text': generated_text
        })

        # Add citations if RAG was used
        if self.rag_pipeline:
            question_data['citations'] = prompt_data.get('citations', [])

        # Add images to question data if RAG was used and images were retrieved
        if self.rag_pipeline and include_images:
            images_list = []
            retrieval_sources = prompt_data.get('retrieval_sources', {})
            image_results = retrieval_sources.get('images', [])
            
            for img in image_results:
                img_path = os.path.join('data', 'extracted_images', 
                                       f"{img['image_id']}.{img['image_ext']}")
                images_list.append({
                    'path': img_path,
                    'image_id': img.get('image_id', ''),
                    'context_text': img.get('metadata', {}).get('context_text', ''),
                    'page': img.get('page', 0),
                    'source': img.get('source', ''),
                    'similarity_score': img.get('similarity_score', 0.0)
                })
            
            if images_list:
                question_data['images'] = images_list

        return question_data

    def parse_generated_question(self, text: str, question_type: str) -> Dict:
        """
        Parse the generated text into structured question format
        """
        result = {
            'question': '',
            'answer': '',
            'options': [],
            'explanation': '',
            'blanks': []
        }

        # Clean up the text
        text = text.strip()

        # Try different parsing strategies
        lines = text.split('\n')
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check for section headers
            if line.lower().startswith('question:') or line.lower().startswith('q:'):
                current_section = 'question'
                content = line.split(':', 1)[1].strip() if ':' in line else ''
                if content:
                    result['question'] = content
            elif line.lower().startswith('answer:') or line.lower().startswith('a:'):
                current_section = 'answer'
                content = line.split(':', 1)[1].strip() if ':' in line else ''
                if content:
                    result['answer'] = content
            elif question_type == "mcq" and re.match(r'^[A-Da-d]\)', line):
                # MCQ option
                option_match = re.match(r'^([A-Da-d])\)\s*(.*)', line)
                if option_match:
                    result['options'].append(option_match.group(2).strip())
            elif current_section == 'question' and not result['question']:
                # Continue question text
                if result['question']:
                    result['question'] += ' ' + line
                else:
                    result['question'] = line
            elif current_section == 'answer' and not result['answer']:
                # Continue answer text
                if result['answer']:
                    result['answer'] += ' ' + line
                else:
                    result['answer'] = line

        # Fallback: if no structured parsing worked, try to extract from raw text
        if not result['question']:
            # Look for the first sentence as question
            sentences = re.split(r'[.!?]+', text)
            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) > 10 and not sentence.lower().startswith(('answer', 'question')):
                    result['question'] = sentence
                    break

        if not result['answer'] and question_type != "mcq":
            # Look for answer after question
            if result['question'] and result['question'] in text:
                after_question = text.split(result['question'], 1)[1]
                # Look for next sentence or line
                answer_parts = re.split(r'[.!?]+', after_question.strip())
                for part in answer_parts:
                    part = part.strip()
                    if len(part) > 3 and not part.lower().startswith(('question', 'answer')):
                        result['answer'] = part
                        break

        # For MCQ, if we have options but no explicit answer, assume first option is correct
        if question_type == "mcq" and not result['answer'] and result['options']:
            result['answer'] = "A"  # Default to first option

        return result

    def is_ai_generation_failed(self, question_data: Dict, question_type: str, raw_text: str) -> bool:
        """
        Determine if AI generation failed and fallback should be used
        """
        # Check if question is empty or too short
        question = question_data.get('question', '').strip()
        if not question or len(question) < 10:
            return True

        # Check for malformed AI responses
        malformed_indicators = [
            "please answer",
            "if any additional",
            "additional details",
            "last two options",
            "i need more",
            "can you provide",
            "could you tell me"
        ]

        raw_lower = raw_text.lower()
        if any(indicator in raw_lower for indicator in malformed_indicators):
            return True

        # For MCQ, check if we have proper options
        if question_type == "mcq":
            options = question_data.get('options', [])
            if len(options) < 4:  # Should have at least 4 options for MCQ
                return True
            if not question_data.get('answer'):
                return True

        # For other types, check if we have an answer
        elif question_type in ["recall", "comprehension", "application", "image_labeling"]:
            if not question_data.get('answer'):
                return True

        return False

    def get_fallback_question(self, topic: str, question_type: str) -> Dict:
        """
        Get a fallback question from the database
        """
        # Try to find the topic in our database
        topic_key = None
        for key in self.fallback_questions.keys():
            if key.lower() in topic.lower() or topic.lower() in key.lower():
                topic_key = key
                break

        # If topic not found, use the first available topic
        if not topic_key:
            topic_key = list(self.fallback_questions.keys())[0]

        # Get the question type, default to mcq if not available
        if question_type not in self.fallback_questions[topic_key]:
            question_type = list(self.fallback_questions[topic_key].keys())[0]

        # Get the list of questions for this topic and type
        question_list = self.fallback_questions[topic_key][question_type]
        
        # Select a random question from the list
        import random
        fallback = random.choice(question_list).copy()

        # Add standard fields
        fallback.update({
            'type': question_type,
            'topic': topic,
            'difficulty': 'medium',
            'explanation': '',
            'blanks': []
        })

        return fallback

    def generate_batch(self, topics: List[str], question_types: List[str] = None,
                      difficulties: List[str] = None, batch_size: int = 5) -> List[Dict]:
        """
        Generate a batch of questions
        """
        if question_types is None:
            question_types = ["mcq", "recall", "comprehension", "application", "image_labeling"]

        if difficulties is None:
            difficulties = ["easy", "medium"]

        questions = []

        for topic in topics:
            for q_type in question_types:
                for difficulty in difficulties:
                    if len(questions) >= batch_size:
                        break

                    try:
                        question = self.generate_question(topic, q_type, difficulty)
                        questions.append(question)
                    except Exception as e:
                        print(f"Error generating question for {topic}: {str(e)}")

        return questions

    def evaluate_answer(self, question_data: Dict, user_answer: str) -> Dict:
        """
        Evaluate a user's answer and provide feedback
        """
        correct_answer = question_data.get('answer', '').strip()
        user_answer_clean = user_answer.strip()
        
        # Determine the question type
        question_type = question_data.get('type', '')
        options = question_data.get('options', [])
        
        # Handle MCQ questions - get the correct answer text from options
        correct_answer_text = correct_answer
        if question_type == 'mcq' and options:
            # Check if correct_answer is an option index (A, B, C, D) or the actual text
            if correct_answer and correct_answer.upper() in ['A', 'B', 'C', 'D']:
                # It's an option letter - get the actual text
                try:
                    option_index = ord(correct_answer.upper()) - ord('A')
                    if 0 <= option_index < len(options):
                        correct_answer_text = options[option_index]
                except (ValueError, IndexError):
                    pass
            elif not correct_answer and options:
                # No answer specified in question_data - try to find answer in options
                # Check if there's an 'answer' field that might contain the correct option text
                for opt in options:
                    if opt.lower() == question_data.get('answer', '').lower():
                        correct_answer_text = opt
                        break
        
        # Convert for comparison
        correct_answer_lower = correct_answer_text.lower()
        user_answer_lower = user_answer_clean.lower()
        
        # Check for empty answers - this should be marked as incorrect
        is_correct = False
        
        if user_answer_clean and correct_answer_text:
            # Both answers have content - compare them
            # Simple string matching for now (can be enhanced with NLP)
            is_correct = correct_answer_lower in user_answer_lower or user_answer_lower in correct_answer_lower
            
            # Special handling for MCQ - also check if user selected the correct option
            if question_type == 'mcq' and options:
                try:
                    user_option = int(user_answer) - 1  # Assuming 1-based indexing (1, 2, 3, 4)
                    if 0 <= user_option < len(options):
                        # User entered a number - check if it matches
                        is_correct = options[user_option].lower() == correct_answer_text.lower()
                except (ValueError, IndexError):
                    # User didn't enter a number - fall back to text matching
                    pass
        # If either answer is empty, is_correct remains False
        
        # Prepare the feedback
        feedback = {
            'is_correct': is_correct,
            'correct_answer': correct_answer_text,
            'user_answer': user_answer_clean,
            'feedback_message': "Correct! Well done!" if is_correct else f"Not quite right. The correct answer is: {correct_answer_text}",
            'score': 1 if is_correct else 0
        }

        return feedback

    def save_questions(self, questions: List[Dict], filename: str):
        """
        Save generated questions to a JSON file
        """
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(questions, f, indent=2, ensure_ascii=False)

    def load_questions(self, filename: str) -> List[Dict]:
        """
        Load questions from a JSON file
        """
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)

if __name__ == "__main__":
    # Example usage
    generator = QuestionGenerator()

    # Generate a sample question
    question = generator.generate_question("history of Mauritius", "mcq")
    print("Generated Question:")
    print(json.dumps(question, indent=2))

    # Test answer evaluation
    test_answer = "Dutch"  # Assuming this is the correct answer
    evaluation = generator.evaluate_answer(question, test_answer)
    print("\nAnswer Evaluation:")
    print(json.dumps(evaluation, indent=2))
