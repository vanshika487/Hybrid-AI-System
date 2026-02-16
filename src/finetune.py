import os
import json
import torch
from transformers import (
    GPT2LMHeadModel,
    GPT2Tokenizer,
    Trainer,
    TrainingArguments,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from datasets import Dataset
import numpy as np
from typing import List, Dict

class QuestionGeneratorFinetuner:
    def __init__(self, model_name: str = "gpt2", output_dir: str = "models/fine_tuned_llm"):
        self.model_name = model_name
        self.output_dir = output_dir
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # Initialize model and tokenizer
        self.model = None
        self.tokenizer = None
        self.peft_model = None

    def load_model_and_tokenizer(self):
        """Load base model and tokenizer"""
        print(f"Loading {self.model_name} model and tokenizer...")

        self.tokenizer = GPT2Tokenizer.from_pretrained(self.model_name)
        self.tokenizer.pad_token = self.tokenizer.eos_token  # GPT-2 doesn't have pad token

        self.model = GPT2LMHeadModel.from_pretrained(self.model_name)
        self.model.to(self.device)

        print(f"Model loaded successfully. Device: {self.device}")

    def setup_peft(self):
        """Set up PEFT/LoRA configuration"""
        print("Setting up PEFT/LoRA configuration...")

        # Prepare model for k-bit training (if needed)
        self.model = prepare_model_for_kbit_training(self.model)

        # LoRA configuration
        lora_config = LoraConfig(
            r=16,  # Rank
            lora_alpha=32,
            target_modules=["c_attn", "c_proj", "c_fc"],  # GPT-2 attention and MLP modules
            lora_dropout=0.1,
            bias="none",
            task_type="CAUSAL_LM"
        )

        # Get PEFT model
        self.peft_model = get_peft_model(self.model, lora_config)
        self.peft_model.print_trainable_parameters()

    def create_training_data(self) -> Dataset:
        """
        Create age-appropriate training data for question generation
        """
        print("Creating training data for age-appropriate question generation...")

        # Sample training examples for 7-9 year olds
        # Focus on recall, comprehension, and simple application questions
        training_examples = [
            {
                "input": "Context: Mauritius is an island country in the Indian Ocean. It was first discovered by the Arabs and then colonized by the Dutch, French, and British.\n\nGenerate a simple recall question:",
                "output": "Question: Who were the first Europeans to colonize Mauritius?\nAnswer: The Dutch\nType: Multiple Choice\nOptions: A) Arabs, B) Dutch, C) French, D) British"
            },
            {
                "input": "Context: The capital of Mauritius is Port Louis. It is located on the northwest coast of the island.\n\nGenerate a comprehension question:",
                "output": "Question: Where is Port Louis located on the island of Mauritius?\nAnswer: On the northwest coast\nType: Short Answer"
            },
            {
                "input": "Context: Mauritius has many beautiful beaches and coral reefs. People visit to swim, snorkel, and relax.\n\nGenerate a simple application question:",
                "output": "Question: If you visit Mauritius, what activities can you do at the beach?\nAnswer: Swim, snorkel, and relax\nType: Fill in the Blanks\nBlanks: swim, ______, relax"
            },
            {
                "input": "Context: The Mauritian flag has four colors: red, blue, yellow, and green. Each color represents something important.\n\nGenerate a visual reasoning question:",
                "output": "Question: Look at the Mauritian flag. How many colors does it have?\nAnswer: Four\nType: Image-based\nImage: Flag of Mauritius"
            },
            {
                "input": "Context: In Mauritius, sugar cane is an important crop. It is used to make sugar.\n\nGenerate a matching question:",
                "output": "Question: Match the crop with its use:\n1. Sugar cane\n2. Tea\nA. Make sugar\nB. Drink as beverage\nAnswer: 1-A, 2-B\nType: Matching"
            },
            {
                "input": "Context: Mauritius became independent from Britain in 1968.\n\nGenerate a True/False question:",
                "output": "Question: Mauritius became independent in 1968.\nAnswer: True\nType: True/False"
            },
            {
                "input": "Context: The dodo bird was native to Mauritius but became extinct.\n\nGenerate an ordering question:",
                "output": "Question: Put these events in order:\n1. Dodo becomes extinct\n2. Humans arrive in Mauritius\n3. Dodo lives peacefully\nAnswer: 3, 2, 1\nType: Ordering"
            },
            {
                "input": "Context: Mauritius has mountains, beaches, and forests. The highest mountain is Piton de la Petite Rivière Noire.\n\nGenerate a labeling question:",
                "output": "Question: Label the highest mountain in Mauritius on the map.\nAnswer: Piton de la Petite Rivière Noire\nType: Image Labeling\nImage: Map of Mauritius"
            }
        ]

        # Create multiple variations for each example
        expanded_examples = []
        for example in training_examples:
            # Add the original
            expanded_examples.append(example)

            # Create variations with different wording
            variations = [
                example["input"].replace("Generate a", "Create a").replace("Generate an", "Create an"),
                example["input"].replace("simple", "easy"),
                example["input"].replace("Context:", "Information:")
            ]

            for variation in variations:
                expanded_examples.append({
                    "input": variation,
                    "output": example["output"]
                })

        # Convert to dataset format
        formatted_data = []
        for example in expanded_examples:
            # Format as instruction-response pair
            text = f"Instruction: {example['input']}\nResponse: {example['output']}"
            formatted_data.append({"text": text})

        # Create HuggingFace dataset
        dataset = Dataset.from_list(formatted_data)

        print(f"Created training dataset with {len(dataset)} examples")
        return dataset

    def tokenize_function(self, examples):
        """Tokenize the dataset"""
        return self.tokenizer(
            examples["text"],
            truncation=True,
            padding="max_length",
            max_length=512
        )

    def train(self, dataset: Dataset, num_epochs: int = 3, batch_size: int = 4):
        """
        Fine-tune the model
        """
        print("Starting fine-tuning...")

        # Tokenize dataset
        tokenized_dataset = dataset.map(
            self.tokenize_function,
            batched=True,
            remove_columns=dataset.column_names
        )

        # Data collator
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False  # Causal LM, not masked LM
        )

        # Training arguments
        training_args = TrainingArguments(
            output_dir=self.output_dir,
            num_train_epochs=num_epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size,
            warmup_steps=100,
            weight_decay=0.01,
            logging_dir=os.path.join(self.output_dir, "logs"),
            logging_steps=10,
            save_steps=500,
            save_total_limit=2,
            eval_strategy="no",  # Skip evaluation for simplicity
            load_best_model_at_end=False,
            learning_rate=5e-5,
            fp16=torch.cuda.is_available(),  # Use mixed precision if GPU available
        )

        # Trainer
        trainer = Trainer(
            model=self.peft_model,
            args=training_args,
            train_dataset=tokenized_dataset,
            data_collator=data_collator,
        )

        # Train
        trainer.train()

        # Save the fine-tuned model
        try:
            self.peft_model.save_pretrained(self.output_dir)
            self.tokenizer.save_pretrained(self.output_dir)
            print(f"Fine-tuned model saved to {self.output_dir}")

            # Verify the save worked
            if os.path.exists(os.path.join(self.output_dir, "adapter_config.json")):
                print("✅ Model save verified successfully")
            else:
                print("❌ Model save verification failed - adapter_config.json not found")
        except Exception as e:
            print(f"❌ Error saving model: {e}")
            # Try to save base model as fallback
            try:
                self.model.save_pretrained(self.output_dir)
                self.tokenizer.save_pretrained(self.output_dir)
                print(f"Base model saved as fallback to {self.output_dir}")
            except Exception as e2:
                print(f"❌ Even base model save failed: {e2}")

    def generate_sample_questions(self, context: str, num_questions: int = 3):
        """
        Generate sample questions using the fine-tuned model
        """
        if self.peft_model is None:
            print("Model not loaded. Please load or train the model first.")
            return []

        prompts = [
            f"Context: {context}\n\nGenerate a simple recall question:",
            f"Context: {context}\n\nGenerate a comprehension question:",
            f"Context: {context}\n\nGenerate a simple application question:"
        ]

        generated_questions = []

        for prompt in prompts[:num_questions]:
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

            with torch.no_grad():
                outputs = self.peft_model.generate(
                    **inputs,
                    max_length=200,
                    num_return_sequences=1,
                    temperature=0.7,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )

            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            generated_questions.append(generated_text)

        return generated_questions

    def run_fine_tuning_pipeline(self):
        """
        Complete fine-tuning pipeline
        """
        # Load model and tokenizer
        self.load_model_and_tokenizer()

        # Setup PEFT
        self.setup_peft()

        # Create training data
        dataset = self.create_training_data()

        # Fine-tune
        self.train(dataset)

        print("Fine-tuning pipeline completed!")

if __name__ == "__main__":
    # Example usage
    finetuner = QuestionGeneratorFinetuner()
    finetuner.run_fine_tuning_pipeline()
