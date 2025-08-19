#!/usr/bin/env python3

"""
RSLand Firebase Integration Test
Comprehensive testing for both Firebase Emulator and Production
"""

import os
import sys
import requests
import json
from typing import Dict, Any

# Colors for terminal output
class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    PURPLE = '\033[0;35m'
    CYAN = '\033[0;36m'
    WHITE = '\033[1;37m'
    NC = '\033[0m'  # No Color

def print_header(text: str):
    print(f"\n{Colors.BLUE}{'='*60}{Colors.NC}")
    print(f"{Colors.WHITE}{text}{Colors.NC}")
    print(f"{Colors.BLUE}{'='*60}{Colors.NC}")

def print_step(text: str):
    print(f"{Colors.CYAN}📋 {text}{Colors.NC}")

def print_success(text: str):
    print(f"{Colors.GREEN}✅ {text}{Colors.NC}")

def print_warning(text: str):
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.NC}")

def print_error(text: str):
    print(f"{Colors.RED}❌ {text}{Colors.NC}")

def test_backend_health(base_url: str) -> Dict[str, Any]:
    """Test backend health endpoint"""
    try:
        response = requests.get(f"{base_url}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return {"success": True, "data": data}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def test_firebase_connection(base_url: str) -> Dict[str, Any]:
    """Test Firebase-specific endpoints"""
    try:
        response = requests.get(f"{base_url}/api/firebase/status", timeout=10)
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def test_properties_endpoint(base_url: str) -> Dict[str, Any]:
    """Test properties API endpoint"""
    try:
        response = requests.get(f"{base_url}/api/properties", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True, 
                "count": len(data),
                "sample": data[0] if data else None
            }
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def test_agents_endpoint(base_url: str) -> Dict[str, Any]:
    """Test agents API endpoint"""
    try:
        response = requests.get(f"{base_url}/api/agents", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "count": len(data),
                "sample": data[0] if data else None
            }
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def test_user_registration(base_url: str) -> Dict[str, Any]:
    """Test user registration"""
    try:
        import random
        import string
        
        # Generate random user data
        random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
        user_data = {
            "email": f"test_{random_suffix}@example.com",
            "password": "testpassword123",
            "name": f"Test User {random_suffix}",
            "phone": "+1234567890"
        }
        
        response = requests.post(f"{base_url}/api/auth/register", json=user_data, timeout=10)
        if response.status_code in [200, 201]:
            return {"success": True, "user": user_data["name"]}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def check_firebase_emulator() -> Dict[str, Any]:
    """Check if Firebase Emulator is running"""
    try:
        # Check Firestore Emulator
        response = requests.get("http://localhost:8081", timeout=5)
        firestore_status = response.status_code == 200
        
        # Check Auth Emulator
        try:
            auth_response = requests.get("http://localhost:9099", timeout=5)
            auth_status = auth_response.status_code == 200
        except:
            auth_status = False
        
        # Check Firebase UI
        try:
            ui_response = requests.get("http://localhost:4000", timeout=5)
            ui_status = ui_response.status_code == 200
        except:
            ui_status = False
        
        return {
            "success": True,
            "firestore": firestore_status,
            "auth": auth_status,
            "ui": ui_status
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def test_firebase_backend():
    """Test Firebase backend integration"""
    print_header("🔥 RSLand Firebase Integration Test")
    
    # Configuration
    backend_url = "http://localhost:5001"
    
    # Check if emulator is running
    print_step("Checking Firebase Emulator status...")
    emulator_status = check_firebase_emulator()
    
    if emulator_status["success"]:
        print_success("Firebase Emulator Suite detected")
        if emulator_status["firestore"]:
            print_success("  • Firestore Emulator: Running (port 8081)")
        else:
            print_warning("  • Firestore Emulator: Not accessible")
        
        if emulator_status["auth"]:
            print_success("  • Auth Emulator: Running (port 9099)")
        else:
            print_warning("  • Auth Emulator: Not accessible")
        
        if emulator_status["ui"]:
            print_success("  • Firebase UI: Running (port 4000)")
            print(f"    🌐 Access at: http://localhost:4000")
        else:
            print_warning("  • Firebase UI: Not accessible")
    else:
        print_warning("Firebase Emulator not detected - testing production Firebase")
    
    print("\n" + "="*50)
    print("🔥 Testing Firebase Backend Integration")
    print("="*50)
    
    # Test 1: Backend Health
    print_step("1. Testing backend health...")
    health_result = test_backend_health(backend_url)
    if health_result["success"]:
        print_success("Backend health check passed")
        print(f"   📊 Status: {health_result['data'].get('status', 'unknown')}")
        print(f"   💾 Database: {health_result['data'].get('database', 'unknown')}")
    else:
        print_error(f"Backend health check failed: {health_result['error']}")
        return False
    
    # Test 2: Firebase Connection
    print_step("2. Testing Firebase connection...")
    firebase_result = test_firebase_connection(backend_url)
    if firebase_result["success"]:
        print_success("Firebase connection established")
        firebase_info = firebase_result["data"]
        print(f"   🏗️  Project: {firebase_info.get('project_id', 'unknown')}")
        print(f"   🔌 Connection: {firebase_info.get('status', 'unknown')}")
        if firebase_info.get('emulator'):
            print(f"   🧪 Emulator Mode: Active")
    else:
        print_warning(f"Firebase status endpoint not available: {firebase_result['error']}")
    
    # Test 3: Properties
    print_step("3. Testing properties endpoint...")
    properties_result = test_properties_endpoint(backend_url)
    if properties_result["success"]:
        print_success(f"Properties loaded: {properties_result['count']} properties")
        if properties_result["sample"]:
            print(f"   🏠 Sample property: {properties_result['sample'].get('title', 'Unknown')}")
    else:
        print_error(f"Properties test failed: {properties_result['error']}")
    
    # Test 4: Agents
    print_step("4. Testing agents endpoint...")
    agents_result = test_agents_endpoint(backend_url)
    if agents_result["success"]:
        print_success(f"Agents loaded: {agents_result['count']} agents")
        if agents_result["sample"]:
            print(f"   👤 Sample agent: {agents_result['sample'].get('name', 'Unknown')}")
    else:
        print_error(f"Agents test failed: {agents_result['error']}")
    
    # Test 5: User Registration
    print_step("5. Testing user registration...")
    registration_result = test_user_registration(backend_url)
    if registration_result["success"]:
        print_success("User registration successful")
        print(f"   👤 Created user: {registration_result['user']}")
    else:
        print_warning(f"User registration test: {registration_result['error']}")
    
    # Summary
    print("\n" + "="*50)
    print("📋 Test Summary")
    print("="*50)
    
    tests = [
        ("Backend Health", health_result["success"]),
        ("Firebase Connection", firebase_result.get("success", False)),
        ("Properties API", properties_result["success"]),
        ("Agents API", agents_result["success"]),
        ("User Registration", registration_result["success"])
    ]
    
    passed = sum(1 for _, success in tests if success)
    total = len(tests)
    
    for test_name, success in tests:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {test_name}: {status}")
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print_success("🎉 All Firebase tests completed successfully!")
    elif passed >= total * 0.8:
        print_warning("⚠️  Most tests passed - some features may need attention")
    else:
        print_error("❌ Multiple test failures - please check configuration")
    
    # Recommendations
    print("\n🎯 Recommendations:")
    if emulator_status["success"]:
        print("   • Firebase Emulator is running - great for development")
        print("   • Use 'firebase emulators:export' to save data")
        print("   • Check Firebase UI at http://localhost:4000")
    else:
        print("   • Consider using Firebase Emulator for local development")
        print("   • Run: ./deploy-firebase-local.sh emulator")
    
    print("   • Monitor logs: docker-compose -f docker-compose.firebase-local.yml logs -f")
    print("   • Reset data: firebase emulators:exec --project rsland-properties 'echo Resetting...'")
    
    return passed >= total * 0.8

if __name__ == "__main__":
    success = test_firebase_backend()
    sys.exit(0 if success else 1)
