#!/bin/bash

# Whisper STT API test skripti

API_URL="http://localhost:8000"
AUDIO_FILE="audio.mp3"

echo "=================================="
echo "Whisper STT API Test"
echo "=================================="

# 1. Health Check
echo -e "\n1. Health Check:"
curl -X GET "$API_URL/health" | python3 -m json.tool

# 2. Oddiy transkripsiya
echo -e "\n\n2. Oddiy transkripsiya:"
curl -X POST "$API_URL/transcribe" \
  -F "file=@$AUDIO_FILE" | python3 -m json.tool

# 3. Til belgilab transkripsiya
echo -e "\n\n3. Til belgilab (uz) transkripsiya:"
curl -X POST "$API_URL/transcribe" \
  -F "file=@$AUDIO_FILE" \
  -F "language=uz" | python3 -m json.tool

# 4. Vaqt belgilari bilan
echo -e "\n\n4. Vaqt belgilari bilan:"
curl -X POST "$API_URL/transcribe/with-timestamps" \
  -F "file=@$AUDIO_FILE" | python3 -m json.tool

# 5. Tarjima
echo -e "\n\n5. Ingliz tiliga tarjima:"
curl -X POST "$API_URL/transcribe/translate" \
  -F "file=@$AUDIO_FILE" | python3 -m json.tool

echo -e "\n\n=================================="
echo "Testlar tugadi!"
echo "=================================="
