#!/bin/bash

BASE_URL="http://localhost:8080"

echo "=== 1. Получаем все посты ==="
curl -s $BASE_URL/posts | jq
echo -e "\n"

echo "=== 2. Поиск постов по тегу 'python' ==="
curl -s "$BASE_URL/posts?tag=python" | jq
echo -e "\n"

echo "=== 3. Создаем новый пост ==="
NEW_POST_RESPONSE=$(curl -s -X POST "$BASE_URL/posts" \
  -H "Content-Type: application/json" \
  -d '{"author":"Eve","text":"New post for testing","tags":["python","news"]}')
echo $NEW_POST_RESPONSE | jq
echo -e "\n"

# Достаем ID созданного поста
POST_ID=$(echo $NEW_POST_RESPONSE | jq -r '.id')

echo "=== 4. Получаем пост по ID ==="
curl -s "$BASE_URL/posts/$POST_ID" | jq
echo -e "\n"

echo "=== 5. Снова получаем все посты (должно быть +1) ==="
curl -s $BASE_URL/posts | jq
echo -e "\n"

