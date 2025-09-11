import asyncio
import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.translateservice import translate_service

async def test_translation():
    """Test Helsinki-NLP model translation"""
    print("Testing Helsinki-NLP Translation Model...")
    
    test_cases = [
        "नमस्ते",
        "धन्यवाद", 
        "गुरु",
        "योग",
        "धर्म",
        "कर्म"
    ]
    
    for sanskrit_text in test_cases:
        try:
            print(f"\nInput: {sanskrit_text}")
            
            # Test translation
            result = await translate_service.model_manager.translate_text(sanskrit_text)
            print(f"Translation: {result}")
            
        except Exception as e:
            print(f"Error translating '{sanskrit_text}': {e}")
    
    print("\nModel test completed!")

if __name__ == "__main__":
    asyncio.run(test_translation())
