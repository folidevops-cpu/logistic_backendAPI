#!/bin/bash

# Script to create admin user via API
# Make sure your FastAPI backend is running first

API_URL="http://localhost:8000"

echo "🔐 Creating Admin User via API"
echo "==============================="

# Check if backend is running
if ! curl -s "$API_URL/docs" > /dev/null; then
    echo "❌ Backend is not running at $API_URL"
    echo "Start the backend first with: uvicorn app.main:app --reload"
    exit 1
fi

# Get admin details
read -p "Admin Email: " email
read -p "First Name: " first_name
read -p "Last Name: " last_name
read -p "Phone (optional): " phone_number
read -s -p "Password: " password
echo
read -s -p "Confirm Password: " confirm_password
echo

if [ "$password" != "$confirm_password" ]; then
    echo "❌ Passwords do not match!"
    exit 1
fi

# Create user via API
echo "Creating user..."

response=$(curl -s -X POST "$API_URL/auth/register" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"$email\",
    \"first_name\": \"$first_name\",
    \"last_name\": \"$last_name\",
    \"phone_number\": \"$phone_number\",
    \"password\": \"$password\"
  }")

echo "Response: $response"

# Note: The user will be created as 'customer' role by default
# You'll need to manually update the role to 'admin' in the database
# or modify the registration endpoint to accept role parameter

echo "⚠️  Note: User created with 'customer' role."
echo "   You'll need to manually update the role to 'admin' in the database"
echo "   or use the Python script instead."