#!/usr/bin/env python3
"""
Test script for FSMICROGENERATOR
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fs_micro_generator import generate_code, create_zip

def test_code_generation():
    """Test the code generation functionality"""
    print("🧪 Testing FSMICROGENERATOR code generation...")

    # Test with all options
    generated_files = generate_code("react", "nodejs", "mongodb", "docker")

    # Check if files were generated
    assert len(generated_files) > 0, "No files generated"
    print(f"✅ Generated {len(generated_files)} files")

    # Check expected files
    expected_files = [
        "frontend/package.json",
        "frontend/src/App.js",
        "frontend/src/index.js",
        "frontend/public/index.html",
        "backend/package.json",
        "backend/server.js",
        "backend/.env",
        "database/docker-compose.yml",
        "Dockerfile",
        "docker-compose.yml"
    ]

    for expected_file in expected_files:
        assert expected_file in generated_files, f"Missing file: {expected_file}"
        print(f"✅ Found expected file: {expected_file}")

    # Test ZIP creation
    zip_buffer = create_zip(generated_files)
    assert zip_buffer is not None, "ZIP creation failed"
    print("✅ ZIP file created successfully")

    # Test with minimal options
    minimal_files = generate_code("react", "", "", "")
    assert len(minimal_files) > 0, "Minimal generation failed"
    print(f"✅ Minimal generation created {len(minimal_files)} files")

    print("🎉 All tests passed!")

if __name__ == "__main__":
    test_code_generation()
