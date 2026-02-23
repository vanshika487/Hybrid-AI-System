# TODO: Fix Multi-Modal Questions to Use Different Images

## Task
Generated Multi-Modal Questions should use different types of images, not the same image repeatedly.

## Issue
In `src/question_image_pairing.py`, the `generate_multi_modal_questions` method reuses the same images (starting from index 0) for all question types.

## Plan
- [x] Modify `src/question_image_pairing.py`:
  - [x] Add image tracking to avoid reusing the same images
  - [x] Implement image rotation strategy for different question types
  - [x] Ensure visual_reasoning uses 2 DIFFERENT images (not the same pair repeated)
  - [x] Ensure image_essential uses different images than image_labeling
  - [x] Ensure image_enhanced gets diverse images

## Changes to make:
1. [x] Track used images with an index pointer
2. [x] Distribute images across different question types
3. [x] For visual_reasoning, ensure the 2 images are different from each other and from other questions

## Implementation Details (Completed)
The following changes were made to `src/question_image_pairing.py`:

1. **Image Tracking**: Added `used_image_indices = set()` to track which images have been used
2. **Helper Functions**:
   - `get_next_available_image(start_index=0)`: Returns next unused image
   - `get_two_different_images(start_index=0)`: Returns two DIFFERENT images for visual reasoning
   - `get_diverse_images_for_enhanced(start_index=0, count=2)`: Returns multiple diverse images
3. **Question Type Distribution**:
   - `image_essential`: Uses different image for each question
   - `visual_reasoning`: Uses two different images
   - `image_labeling`: Uses different image for each labeling question
   - `image_enhanced`: Uses diverse images for decoration

The implementation ensures that all question types receive unique/different images.
