# 1. Використовуємо Python 3.12.12
FROM python:3.12.12-slim-bookworm

# 2. Робоча папка всередині контейнера
WORKDIR /app

# 3. Налаштування Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 4. Створюємо окремого користувача
RUN groupadd --system appuser && \
    useradd --system --gid appuser appuser

# 5. Копіюємо список бібліотек
COPY requirements.txt .

# 6. Встановлюємо залежності
RUN pip install --no-cache-dir -r requirements.txt

# 7. Копіюємо код застосунку
COPY --chown=appuser:appuser app/ ./app/

# 8. Запускаємо процес не від root
USER appuser

# 9. Вказуємо порт застосунку
EXPOSE 8000

# 10. Запускаємо FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
