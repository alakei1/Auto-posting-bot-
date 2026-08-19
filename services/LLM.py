import httpx
import logging
from typing import Optional
from config import config

logger = logging.getLogger(__name__)


class LLM:

    async def generate_content(
            self,
            prompt: str,
            max_tokens: int = 1000,
            temperature: float = 0.8,
            system_content: str = "Ты полезный ассистент. Генерируй интересный и качественный контент."
    ) -> Optional[str]:
        """Генерация контента через LLM"""
        return await self._generate_deepseek(prompt, max_tokens, temperature, system_content)

    async def _generate_deepseek(
            self,
            prompt: str,
            max_tokens: int,
            temperature: float,
            system_content: str
    ) -> Optional[str]:
        """Генерация через DeepSeek API"""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    "https://api.deepseek.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {config.DEEPSEEK_API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": config.DEEPSEEK_MODEL,
                        "messages": [
                            {"role": "system", "content": system_content},
                            {"role": "user", "content": prompt}
                        ],
                        "max_tokens": max_tokens,
                        "temperature": temperature
                    }
                )
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"DeepSeek error: {e}")
            return None

    async def generate_post(self, topic: str = None) -> Optional[str]:
        """Генерация поста для канала"""
        if not topic:
            topic = "интересные факты"

        prompt = f"""
        Напиши интересный пост на тему: {topic}

        Требования:
        - Пост должен быть увлекательным и информативным
        - Длина: 300-500 слов
        - Используй эмодзи для оформления
        - Добавь заголовок в начале
        - В конце напиши вопрос для вовлечения аудитории

        Пост:
        """

        return await self.generate_content(prompt, max_tokens=1500, temperature=0.8)


llm = LLM()