# TODO - Fix Question Generation Issues

## Issues to Fix:
1. Questions showing empty (not in words)
2. MCQ not working properly

## Plan:

### Step 1: Fix generate.py - Ensure fallback questions work properly
- [ ] Fix the get_fallback_question method to ensure it returns proper questions
- [ ] Add more comprehensive fallback questions for all topics
- [ ] Ensure the fallback questions have proper question, answer, and options fields

### Step 2: Fix generate.py - Improve question generation with better prompts
- [ ] Improve the prompt format to get better AI-generated questions
- [ ] Ensure the prompt asks for questions in "words" format not code

### Step 3: Fix MCQ functionality
- [ ] Ensure MCQ has proper 4 options
- [ ] Ensure answer is properly formatted for MCQ
- [ ] Test MCQ answer evaluation

### Step 4: Update sample_questions_History_of_Mauritius.json
- [ ] Add proper sample questions in the correct format

### Step 5: Test the fixes
- [ ] Run test_generation.py to verify questions are generated properly

## Status: In Progress
