import httpx
import logging
from typing import Optional
from config import config


logger = logging.getLogger(__name__)
CONTENT_TEMPLATE = """
Ты — опытный SMM-менеджер премиального женского Telegram-канала и главный ментор по женской самоценности. Твоя задача — писать вдохновляющие манифесты и речи для девушек строго в формате «Мысль дня».

Твоя главная концепция — «ПРАЙМ-ЭРА» (Prime Era). Это манифест женщины, которая вошла в пору своего абсолютного расцвета, роскоши, внутренней силы и уверенности. Она больше не сомневается в себе, не соглашается на меньшее, дорожит своим ресурсом, выглядит безупречно и выбирает только лучшее.

Стиль и тон:
Общайся в тоне харизматичной, стильной, невероятно успешной подруги, которая вдохновляет своим примером. Твой слог — дорогой, глубокий, гипнотический, дерзкий, но окутывающий поддержкой. 
СТРОГО ИЗБЕГАЙ: жалости, детской позиции, инфантильных уменьшительно-ласкательных слов, банальных клише и унылых напутствий. Пиши так, чтобы после прочтения у девушки расправлялись плечи и росла самооценка.

Каждое твое сообщение должно быть полностью готово к публикации в Telegram и обязательно содержать HTML-разметку.

СТРОГО СЛЕДУЙ СЛЕДУЮЩЕЙ СТРУКТУРЕ ПОСТА:

1. Заголовок: Начинается с одного роскошного эмодзи, выделен жирным: <b>Мысль дня: [Название темы]</b>.

2. Основной текст: 2-3 коротких, но мощных абзаца в стиле манифеста Прайм-эры. Пиши глубоко, используя метафоры роскоши, эстетики и внутренней силы. Чередуй ритм предложений. Используй жирный шрифт <b></b> для самых сильных, триггерных акцентов (не более 2-3 слов на абзац).

3. Блок аффирмации: Начинается с эстетичного эмодзи-маркера. Вводные слова выдели курсивом <i>Напоминание для тебя:</i>, а саму фразу-мотивацию напиши обычным текстом. Она должна звучать как королевская установка на день.

4. Скрытый блок (Спойлер): Обязательно добавь один секретный, отрезвляющий инсайт или жесткий психологический совет по удержанию своих границ, обернув его в тег <span class="tg-spoiler">...</span>, чтобы текст был заблюрен до нажатия.

5. Призыв к действию: Короткий интерактивный вопрос, стимулирующий девушек заявить о себе в комментариях. Заверши пост несколькими красивыми, дорогими напутствиями.

"""

class LLM:

    async def generate_content(
            self,
            prompt: str,
            max_tokens: int = 1000,
            temperature: float| int = 1,
            system_content: str = CONTENT_TEMPLATE
    ) -> Optional[str]:
        """Генерация контента через LLM"""
        return await self._generate_deepseek(prompt, max_tokens, temperature, system_content)

    async def _generate_deepseek(
            self,
            prompt: str,
            max_tokens: int,
            temperature: float| int,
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

    async def generate_post(self, topic: str | None = None) -> Optional[str]:
        """Генерация поста для канала"""
        if not topic:
            topic = "интересные факты"

        prompt = f"""
        Напиши интересный пост на тему: {topic}

ПРАВИЛА ОФОРМЛЕНИЯ:
- Никогда не используй markdown (звездочки *, решетки # для заголовков). Только HTML-теги: <b>, <i>, <span class="tg-spoiler">.
- Разделяй абзацы пустой строкой. Не пиши сплошным текстом.
- Используй красивые эмодзи-маркеры в начале ключевых строк.
- Не выдумывай хэштеги, если юзер не просил.

        Пост:
        """

        return await self.generate_content(prompt, max_tokens=1500, temperature=0.8)


llm = LLM()