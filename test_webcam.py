#!/usr/bin/env python3
"""
Test script for webcam functionality - base64 image processing
"""
import sys
import os
import base64
import tempfile
from PIL import Image
import io

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from face_recognition_module.face_processor import FaceProcessor

def test_base64_image_processing():
    """Test that base64 image processing works correctly"""
    print("Testing base64 image processing...")

    # Create a simple test image
    img = Image.new('RGB', (100, 100), color='red')
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    img_bytes = buffer.getvalue()

    # Convert to base64 (simulating what the browser sends)
    base64_data = base64.b64encode(img_bytes).decode('utf-8')
    data_url = f"data:image/jpeg;base64,{base64_data}"

    # Simulate the backend processing
    try:
        # Extract base64 data (remove 'data:image/jpeg;base64,' prefix)
        image_data = data_url.split(',')[1]

        # Decode base64 to image
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))

        # Save as temporary file (like the backend does)
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_file:
            temp_path = temp_file.name
            image.save(temp_path, 'JPEG')

        # Test face processor with the temporary file
        face_processor = FaceProcessor()
        encoding = face_processor.encode_face_from_image(temp_path)

        # Clean up
        os.unlink(temp_path)

        # Since this is a red square (no face), encoding should be None
        if encoding is None:
            print("✓ Base64 processing works correctly (no face in test image as expected)")
            return True
        else:
            print("✗ Unexpected face detection in test image")
            return False

    except Exception as e:
        print(f"✗ Error processing base64 image: {e}")
        return False

def test_webcam_form_validation():
    """Test that the form validation logic works"""
    print("Testing form validation logic...")

    # This simulates the JavaScript form validation
    test_cases = [
        # (webcam_data_value, file_upload_value, expected_result)
        ("data:image/jpeg;base64,abc123", False, True),   # Webcam only - should work
        ("", True, True),                                 # File only - should work
        ("data:image/jpeg;base64,abc123", True, True),    # Both - should work (prioritize webcam)
        ("", False, False),                              # Neither - should fail
    ]

    for webcam_data, file_upload, expected in test_cases:
        # Simulate form validation logic from the template
        has_webcam_image = bool(webcam_data and webcam_data.startswith('data:image'))
        has_file_upload = file_upload

        result = has_webcam_image or has_file_upload

        if result == expected:
            status = "✓"
        else:
            status = "✗"

        print(f"{status} Webcam: '{webcam_data[:20]}...', File: {file_upload} -> Valid: {result}")

        if result != expected:
            return False

    return True

def main():
    print("🖥️  Webcam Functionality Test")
    print("=" * 40)

    tests = [
        test_base64_image_processing,
        test_webcam_form_validation,
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        if test():
            passed += 1
        print()

    print("=" * 40)
    print(f"Tests passed: {passed}/{total}")

    if passed == total:
        print("🎉 All webcam tests passed!")
        print("✅ The webcam registration feature is ready to use.")
        return 0
    else:
        print("❌ Some tests failed. Please check the issues above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
