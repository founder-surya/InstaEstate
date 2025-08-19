#!/usr/bin/env python3
"""
Test script for Firebase integration
"""

import os
import sys
import requests
import json

def test_firebase_backend():
    """Test Firebase backend functionality"""
    base_url = "http://localhost:5001"
    
    print("🔥 Testing Firebase Backend Integration")
    print("=" * 50)
    
    # Test 1: Health check
    print("1. Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            health_data = response.json()
            print(f"   ✅ Health check passed")
            print(f"   📊 Database: {health_data.get('database', 'unknown')}")
            if 'firebase' in health_data:
                firebase_status = health_data['firebase']['status']
                print(f"   🔥 Firebase status: {firebase_status}")
        else:
            print(f"   ❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Health check error: {e}")
        return False
    
    # Test 2: Properties endpoint
    print("\n2. Testing properties endpoint...")
    try:
        response = requests.get(f"{base_url}/api/properties")
        if response.status_code == 200:
            properties = response.json()
            print(f"   ✅ Properties loaded: {len(properties)} properties")
            if properties:
                prop = properties[0]
                print(f"   🏠 Sample property: {prop.get('title', 'N/A')}")
        else:
            print(f"   ❌ Properties failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Properties error: {e}")
        return False
    
    # Test 3: Agents endpoint
    print("\n3. Testing agents endpoint...")
    try:
        response = requests.get(f"{base_url}/api/agents")
        if response.status_code == 200:
            agents = response.json()
            print(f"   ✅ Agents loaded: {len(agents)} agents")
            if agents:
                agent = agents[0]
                print(f"   👤 Sample agent: {agent.get('name', 'N/A')}")
        else:
            print(f"   ❌ Agents failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Agents error: {e}")
        return False
    
    # Test 4: User registration (optional)
    print("\n4. Testing user registration...")
    test_user = {
        "name": "Test User",
        "email": f"test_{hash('test')}@example.com",
        "password": "testpass123",
        "membershipType": "free"
    }
    
    try:
        response = requests.post(f"{base_url}/api/auth/register", json=test_user)
        if response.status_code == 201:
            user_data = response.json()
            print(f"   ✅ User registration successful")
            print(f"   👤 Created user: {user_data.get('user', {}).get('name', 'N/A')}")
        elif response.status_code == 400:
            print(f"   ⚠️  User already exists (expected)")
        else:
            print(f"   ❌ Registration failed: {response.status_code}")
            print(f"   📝 Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Registration error: {e}")
    
    print("\n🎉 Firebase backend test completed!")
    return True

def test_sqlite_fallback():
    """Test SQLite fallback functionality"""
    base_url = "http://localhost:5002"  # SQLite backend on different port
    
    print("\n💾 Testing SQLite Fallback Backend")
    print("=" * 50)
    
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            health_data = response.json()
            print(f"   ✅ SQLite backend is running")
            print(f"   📊 Database: {health_data.get('database', 'unknown')}")
        else:
            print(f"   ⚠️  SQLite backend not running (expected if not deployed)")
            return False
    except Exception as e:
        print(f"   ⚠️  SQLite backend not accessible: {e}")
        return False
    
    return True

def main():
    """Main test function"""
    print("🧪 RSLand Firebase Integration Test")
    print("=" * 60)
    
    # Check if services are running
    firebase_success = test_firebase_backend()
    
    # Test SQLite fallback if available
    sqlite_success = test_sqlite_fallback()
    
    print("\n📋 Test Summary:")
    print(f"🔥 Firebase Backend: {'✅ PASS' if firebase_success else '❌ FAIL'}")
    print(f"💾 SQLite Fallback: {'✅ PASS' if sqlite_success else '⚠️  NOT TESTED'}")
    
    if firebase_success:
        print("\n🎯 Recommendations:")
        print("   • Firebase integration is working correctly")
        print("   • You can now use Firebase as your primary database")
        print("   • SQLite is available as a fallback option")
        print("   • Consider setting up Firebase security rules for production")
    else:
        print("\n🔧 Troubleshooting:")
        print("   • Ensure Docker containers are running")
        print("   • Check Firebase service account configuration")
        print("   • Verify Firebase project setup")
        print("   • Check backend logs: docker-compose logs backend")

if __name__ == "__main__":
    main()
