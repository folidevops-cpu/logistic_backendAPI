#!/bin/bash

# Test script to verify backend authentication works
echo "🧪 Testing Backend Authentication"
echo "================================="

API_URL="http://localhost:8000/api/v1"

# Test login with admin credentials
echo "Testing login..."
response=$(curl -s -X POST "$API_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@logistics.com",
    "password": "admin123"
  }')

echo "Login response:"
echo "$response" | python3 -m json.tool 2>/dev/null || echo "$response"

# Extract token from response (if successful)
token=$(echo "$response" | python3 -c "
import json
import sys
try:
    data = json.load(sys.stdin)
    print(data.get('access_token', ''))
except:
    pass
" 2>/dev/null)

if [ -n "$token" ]; then
    echo ""
    echo "✅ Login successful! Token: ${token:0:20}..."
    
    # Test /users/me endpoint with token
    echo ""
    echo "Testing /users/me endpoint..."
    user_response=$(curl -s -X GET "$API_URL/users/me" \
      -H "Authorization: Bearer $token")
    
    echo "User response:"
    echo "$user_response" | python3 -m json.tool 2>/dev/null || echo "$user_response"
else
    echo "❌ Login failed or no token received"
fi