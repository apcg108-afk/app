#!/usr/bin/env python3
"""
Backend API Testing for FNSI Congreso 56 Photo Sharing Application
Tests all core API endpoints with realistic data
"""

import requests
import json
import os
import tempfile
from PIL import Image
import io
import time
from pathlib import Path

# Get backend URL from environment
BACKEND_URL = "https://snap-share-qr.preview.emergentagent.com"
API_BASE = f"{BACKEND_URL}/api"

class PhotoSharingAPITester:
    def __init__(self):
        self.session = requests.Session()
        self.uploaded_photos = []
        
    def create_test_image(self, filename="test_photo.jpg", size=(800, 600)):
        """Create a test image file for upload testing"""
        # Create a simple test image
        img = Image.new('RGB', size, color='lightblue')
        
        # Add some content to make it look realistic
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(img)
        
        # Draw some shapes to make it look like a photo
        draw.rectangle([50, 50, size[0]-50, size[1]-50], outline='darkblue', width=3)
        draw.ellipse([100, 100, size[0]-100, size[1]-100], fill='lightgreen', outline='darkgreen', width=2)
        
        try:
            # Try to add text (font may not be available)
            draw.text((size[0]//2-100, size[1]//2), "FNSI Congreso 56", fill='black')
        except:
            pass
        
        # Save to bytes
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG', quality=85)
        img_bytes.seek(0)
        
        return img_bytes.getvalue(), filename

    def test_root_endpoint(self):
        """Test the root endpoint - in production, frontend serves root"""
        print("\n=== Testing Root Endpoint ===")
        try:
            response = self.session.get(f"{BACKEND_URL}/")
            print(f"Status Code: {response.status_code}")
            
            # In production, root serves frontend HTML, which is expected
            if response.status_code == 200:
                if 'html' in response.text.lower():
                    print("✅ Root endpoint serves frontend (expected in production)")
                    return True
                else:
                    print(f"Response: {response.json()}")
                    return True
            else:
                print(f"❌ Root endpoint failed with status {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Root endpoint test failed: {e}")
            return False

    def test_photo_upload(self):
        """Test photo upload API with realistic data"""
        print("\n=== Testing Photo Upload API ===")
        
        # Create test image
        img_data, filename = self.create_test_image("congreso_beach_photo.jpg")
        
        # Prepare realistic form data
        files = {
            'file': (filename, img_data, 'image/jpeg')
        }
        data = {
            'uploader_name': 'María González',
            'description': 'Hermosa vista de la playa durante el FNSI Congreso 56. El atardecer fue espectacular.'
        }
        
        try:
            print(f"Uploading to: {API_BASE}/photos/upload")
            response = self.session.post(f"{API_BASE}/photos/upload", files=files, data=data)
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Upload successful!")
                print(f"Photo ID: {result['id']}")
                print(f"Filename: {result['filename']}")
                print(f"Original Name: {result['original_name']}")
                print(f"Uploader: {result['uploader_name']}")
                print(f"Description: {result['description']}")
                print(f"File Size: {result['file_size']} bytes")
                print(f"Download URL: {result['download_url']}")
                
                # Store for later tests
                self.uploaded_photos.append(result)
                return True
            else:
                print(f"❌ Upload failed with status {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Upload test failed: {e}")
            return False

    def test_invalid_file_upload(self):
        """Test upload with invalid file type"""
        print("\n=== Testing Invalid File Upload ===")
        
        # Create a text file instead of image
        text_content = "This is not an image file"
        files = {
            'file': ('test.txt', text_content, 'text/plain')
        }
        data = {
            'uploader_name': 'Test User',
            'description': 'This should fail'
        }
        
        try:
            response = self.session.post(f"{API_BASE}/photos/upload", files=files, data=data)
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 400:
                print("✅ Correctly rejected non-image file")
                print(f"Error message: {response.json()['detail']}")
                return True
            else:
                print(f"❌ Should have rejected non-image file but got status {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Invalid file test failed: {e}")
            return False

    def test_photo_gallery(self):
        """Test photo gallery API"""
        print("\n=== Testing Photo Gallery API ===")
        
        try:
            response = self.session.get(f"{API_BASE}/photos")
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                photos = response.json()
                print(f"✅ Gallery retrieved successfully!")
                print(f"Number of photos: {len(photos)}")
                
                if photos:
                    print("\nFirst photo details:")
                    first_photo = photos[0]
                    print(f"  ID: {first_photo['id']}")
                    print(f"  Filename: {first_photo['filename']}")
                    print(f"  Original Name: {first_photo['original_name']}")
                    print(f"  Uploader: {first_photo['uploader_name']}")
                    print(f"  Description: {first_photo['description'][:50]}...")
                    print(f"  Upload Date: {first_photo['upload_date']}")
                    print(f"  File Size: {first_photo['file_size']} bytes")
                    
                    # Verify sorting (newest first)
                    if len(photos) > 1:
                        first_date = first_photo['upload_date']
                        second_date = photos[1]['upload_date']
                        if first_date >= second_date:
                            print("✅ Photos correctly sorted by date (newest first)")
                        else:
                            print("❌ Photos not properly sorted by date")
                
                return True
            else:
                print(f"❌ Gallery retrieval failed with status {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Gallery test failed: {e}")
            return False

    def test_photo_download(self):
        """Test photo download API"""
        print("\n=== Testing Photo Download API ===")
        
        if not self.uploaded_photos:
            print("❌ No uploaded photos to test download")
            return False
        
        photo = self.uploaded_photos[0]
        filename = photo['filename']
        
        try:
            response = self.session.get(f"{API_BASE}/photos/download/{filename}")
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ Photo download successful!")
                print(f"Content-Type: {response.headers.get('content-type')}")
                print(f"Content-Length: {len(response.content)} bytes")
                
                # Check if it's actually image data
                if response.content.startswith(b'\xff\xd8\xff'):  # JPEG magic bytes
                    print("✅ Downloaded content is valid JPEG")
                else:
                    print("❌ Downloaded content doesn't appear to be JPEG")
                
                # Check filename in response headers
                content_disposition = response.headers.get('content-disposition', '')
                if photo['original_name'] in content_disposition:
                    print(f"✅ Original filename preserved: {photo['original_name']}")
                else:
                    print(f"❌ Original filename not found in headers")
                
                return True
            else:
                print(f"❌ Download failed with status {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Download test failed: {e}")
            return False

    def test_photo_view(self):
        """Test photo view API"""
        print("\n=== Testing Photo View API ===")
        
        if not self.uploaded_photos:
            print("❌ No uploaded photos to test view")
            return False
        
        photo = self.uploaded_photos[0]
        filename = photo['filename']
        
        try:
            response = self.session.get(f"{API_BASE}/photos/view/{filename}")
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ Photo view successful!")
                content_type = response.headers.get('content-type')
                print(f"Content-Type: {content_type}")
                print(f"Content-Length: {len(response.content)} bytes")
                
                # Check if content-type is appropriate for images
                if content_type and content_type.startswith('image/'):
                    print("✅ Correct image content-type")
                else:
                    print(f"❌ Unexpected content-type: {content_type}")
                
                return True
            else:
                print(f"❌ View failed with status {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ View test failed: {e}")
            return False

    def test_nonexistent_photo(self):
        """Test downloading non-existent photo"""
        print("\n=== Testing Non-existent Photo Download ===")
        
        fake_filename = "nonexistent-photo.jpg"
        
        try:
            response = self.session.get(f"{API_BASE}/photos/download/{fake_filename}")
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 404:
                print("✅ Correctly returned 404 for non-existent photo")
                print(f"Error message: {response.json()['detail']}")
                return True
            else:
                print(f"❌ Should have returned 404 but got {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Non-existent photo test failed: {e}")
            return False

    def test_multiple_uploads(self):
        """Test uploading multiple photos"""
        print("\n=== Testing Multiple Photo Uploads ===")
        
        success_count = 0
        test_photos = [
            ("playa_congreso1.jpg", "Carlos Rodríguez", "Participantes disfrutando de la playa durante el congreso"),
            ("sunset_fnsi.jpg", "Ana López", "Atardecer increíble en la playa del FNSI Congreso 56"),
            ("grupo_congreso.jpg", "Pedro Martínez", "Foto grupal de los asistentes al congreso")
        ]
        
        for filename, uploader, description in test_photos:
            img_data, _ = self.create_test_image(filename)
            
            files = {'file': (filename, img_data, 'image/jpeg')}
            data = {'uploader_name': uploader, 'description': description}
            
            try:
                response = self.session.post(f"{API_BASE}/photos/upload", files=files, data=data)
                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ Uploaded {filename} by {uploader}")
                    self.uploaded_photos.append(result)
                    success_count += 1
                else:
                    print(f"❌ Failed to upload {filename}: {response.status_code}")
            except Exception as e:
                print(f"❌ Error uploading {filename}: {e}")
        
        print(f"Successfully uploaded {success_count}/{len(test_photos)} photos")
        return success_count == len(test_photos)

    def run_all_tests(self):
        """Run all backend API tests"""
        print("🚀 Starting FNSI Congreso 56 Photo Sharing API Tests")
        print(f"Backend URL: {BACKEND_URL}")
        print(f"API Base: {API_BASE}")
        
        test_results = {}
        
        # Test sequence
        tests = [
            ("Root Endpoint", self.test_root_endpoint),
            ("Photo Upload", self.test_photo_upload),
            ("Invalid File Upload", self.test_invalid_file_upload),
            ("Photo Gallery", self.test_photo_gallery),
            ("Photo Download", self.test_photo_download),
            ("Photo View", self.test_photo_view),
            ("Non-existent Photo", self.test_nonexistent_photo),
            ("Multiple Uploads", self.test_multiple_uploads),
        ]
        
        for test_name, test_func in tests:
            print(f"\n{'='*60}")
            try:
                result = test_func()
                test_results[test_name] = result
                if result:
                    print(f"✅ {test_name}: PASSED")
                else:
                    print(f"❌ {test_name}: FAILED")
            except Exception as e:
                print(f"❌ {test_name}: ERROR - {e}")
                test_results[test_name] = False
            
            # Small delay between tests
            time.sleep(1)
        
        # Final summary
        print(f"\n{'='*60}")
        print("🏁 TEST SUMMARY")
        print(f"{'='*60}")
        
        passed = sum(1 for result in test_results.values() if result)
        total = len(test_results)
        
        for test_name, result in test_results.items():
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"{test_name:.<40} {status}")
        
        print(f"\nOverall: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed! Backend API is working correctly.")
        else:
            print(f"⚠️  {total - passed} test(s) failed. Please check the issues above.")
        
        return test_results

if __name__ == "__main__":
    tester = PhotoSharingAPITester()
    results = tester.run_all_tests()