import requests
import sys
import json
import io
from datetime import datetime
from PIL import Image

class BrainMapperAPITester:
    def __init__(self, base_url="https://virtual-brain-mapper.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "name": name,
            "success": success,
            "details": details
        })

    def test_health_check(self):
        """Test GET /api/ endpoint"""
        try:
            response = requests.get(f"{self.api_url}/", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                expected_keys = ["message", "version"]
                has_expected_structure = all(key in data for key in expected_keys)
                if has_expected_structure:
                    self.log_test("Health Check", True, f"Response: {data}")
                else:
                    self.log_test("Health Check", False, f"Missing expected keys in response: {data}")
            else:
                self.log_test("Health Check", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Health Check", False, f"Exception: {str(e)}")

    def test_text_analysis(self):
        """Test POST /api/analyze/text endpoint"""
        test_text = "The human mind processes complex emotions when viewing art and music together"
        
        try:
            response = requests.post(
                f"{self.api_url}/analyze/text",
                json={"text": test_text},
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                # Check required fields in response
                required_fields = ["id", "input_type", "analysis", "brain_regions_activated", "scan_visualization", "timestamp"]
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    # Check analysis structure
                    analysis = data.get("analysis", {})
                    expected_analysis_keys = [
                        "visual_complexity", "emotional_content", "memory_associations",
                        "cognitive_processing", "attention_elements", "semantic_meaning"
                    ]
                    missing_analysis_keys = [key for key in expected_analysis_keys if key not in analysis]
                    
                    if not missing_analysis_keys:
                        # Check if each analysis section has required structure
                        valid_structure = True
                        for key in expected_analysis_keys:
                            section = analysis.get(key, {})
                            if not isinstance(section, dict) or "score" not in section or "description" not in section:
                                valid_structure = False
                                break
                        
                        if valid_structure:
                            self.log_test("Text Analysis", True, f"Analysis completed with {len(data['brain_regions_activated'])} brain regions")
                        else:
                            self.log_test("Text Analysis", False, "Invalid analysis structure - missing score/description in sections")
                    else:
                        self.log_test("Text Analysis", False, f"Missing analysis keys: {missing_analysis_keys}")
                else:
                    self.log_test("Text Analysis", False, f"Missing required fields: {missing_fields}")
            else:
                self.log_test("Text Analysis", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Text Analysis", False, f"Exception: {str(e)}")

    def test_image_analysis(self):
        """Test POST /api/analyze/image endpoint"""
        try:
            # Create a simple test image
            img = Image.new('RGB', (100, 100), color='red')
            img_buffer = io.BytesIO()
            img.save(img_buffer, format='JPEG')
            img_buffer.seek(0)
            
            files = {'file': ('test_image.jpg', img_buffer, 'image/jpeg')}
            
            response = requests.post(
                f"{self.api_url}/analyze/image",
                files=files,
                timeout=30
            )
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                required_fields = ["id", "input_type", "analysis", "brain_regions_activated", "scan_visualization", "timestamp"]
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields and data.get("input_type") == "image":
                    self.log_test("Image Analysis", True, f"Image analysis completed with {len(data['brain_regions_activated'])} brain regions")
                else:
                    self.log_test("Image Analysis", False, f"Missing fields or wrong input_type: {missing_fields}")
            else:
                self.log_test("Image Analysis", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Image Analysis", False, f"Exception: {str(e)}")

    def test_audio_analysis(self):
        """Test POST /api/analyze/audio endpoint"""
        try:
            # Create a dummy audio file (just bytes for testing)
            audio_data = b"fake_audio_data_for_testing"
            files = {'file': ('test_audio.mp3', io.BytesIO(audio_data), 'audio/mpeg')}
            
            response = requests.post(
                f"{self.api_url}/analyze/audio",
                files=files,
                timeout=30
            )
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                required_fields = ["id", "input_type", "analysis", "brain_regions_activated", "scan_visualization", "timestamp"]
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields and data.get("input_type") == "audio":
                    self.log_test("Audio Analysis", True, f"Audio analysis completed with {len(data['brain_regions_activated'])} brain regions")
                else:
                    self.log_test("Audio Analysis", False, f"Missing fields or wrong input_type: {missing_fields}")
            else:
                self.log_test("Audio Analysis", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Audio Analysis", False, f"Exception: {str(e)}")

    def test_history_endpoint(self):
        """Test GET /api/history endpoint"""
        try:
            response = requests.get(f"{self.api_url}/history", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("History Endpoint", True, f"Retrieved {len(data)} historical analyses")
                else:
                    self.log_test("History Endpoint", False, f"Expected list, got: {type(data)}")
            else:
                self.log_test("History Endpoint", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("History Endpoint", False, f"Exception: {str(e)}")

    def test_gemini_integration(self):
        """Test if Gemini AI integration is working by analyzing response quality"""
        test_text = "A beautiful sunset over the ocean with waves crashing"
        
        try:
            response = requests.post(
                f"{self.api_url}/analyze/text",
                json={"text": test_text},
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                analysis = data.get("analysis", {})
                
                # Check if we get meaningful analysis (not just default fallback)
                visual_score = analysis.get("visual_complexity", {}).get("score", 0)
                emotional_score = analysis.get("emotional_content", {}).get("score", 0)
                
                # If all scores are exactly 50, it might be fallback data
                all_scores = []
                for key in ["visual_complexity", "emotional_content", "memory_associations", 
                           "cognitive_processing", "attention_elements", "semantic_meaning"]:
                    score = analysis.get(key, {}).get("score", 0)
                    all_scores.append(score)
                
                if len(set(all_scores)) > 1:  # Scores are varied, likely real analysis
                    self.log_test("Gemini Integration", True, f"Varied analysis scores: {all_scores}")
                else:
                    self.log_test("Gemini Integration", False, f"All scores identical (likely fallback): {all_scores}")
            else:
                self.log_test("Gemini Integration", False, f"Failed to get analysis response")
                
        except Exception as e:
            self.log_test("Gemini Integration", False, f"Exception: {str(e)}")

    def run_all_tests(self):
        """Run all API tests"""
        print("🧠 Starting Brain Mapper API Tests...")
        print(f"🔗 Testing endpoint: {self.api_url}")
        print("=" * 60)
        
        # Run tests in order
        self.test_health_check()
        self.test_text_analysis()
        self.test_image_analysis()
        self.test_audio_analysis()
        self.test_history_endpoint()
        self.test_gemini_integration()
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed! Backend API is working correctly.")
            return 0
        else:
            print("⚠️  Some tests failed. Check the details above.")
            print("\nFailed Tests:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  - {result['name']}: {result['details']}")
            return 1

def main():
    tester = BrainMapperAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())