"""AI analysis service with multiple provider support"""
from typing import Dict, Any, List, Optional
from openai import OpenAI

from backend.config import config, AIModelConfig


class AIService:
    """Service for AI text analysis supporting multiple providers"""

    def __init__(self):
        self.clients: Dict[str, OpenAI] = {}

    def _get_client(self, model_name: str = None) -> tuple[OpenAI, AIModelConfig]:
        """Get or create OpenAI client for specified model"""
        if model_name is None:
            model_name = config.default_ai_model

        # Get configuration
        model_config = config.get_ai_model_config(model_name)

        # Create client if not exists
        if model_name not in self.clients:
            self.clients[model_name] = OpenAI(
                api_key=model_config.api_key,
                base_url=model_config.base_url,
            )

        return self.clients[model_name], model_config

    def analyze_text(
        self,
        text: str,
        features: Dict[str, bool] = None,
        model_name: str = None,
    ) -> Dict[str, Any]:
        """
        Analyze transcribed text with AI

        Args:
            text: The transcribed text to analyze
            features: Dict of features to enable (summary, key_points, action_items, meeting_minutes)
            model_name: Name of AI model to use (defaults to config default)

        Returns:
            Dictionary with analysis results
        """
        if features is None:
            features = config.processing.features

        print(f"Analyzing text with AI model: {model_name or config.default_ai_model}")

        try:
            results = {}

            # Summary
            if features.get("summary", False):
                results["summary"] = self._generate_summary(text, model_name)

            # Key points
            if features.get("key_points", False):
                results["key_points"] = self._extract_key_points(text, model_name)

            # Action items
            if features.get("action_items", False):
                results["action_items"] = self._extract_action_items(text, model_name)

            # Meeting minutes
            if features.get("meeting_minutes", False):
                results["meeting_minutes"] = self._generate_meeting_minutes(text, model_name)

            print("✓ AI analysis completed")
            return results

        except Exception as e:
            print(f"✗ AI analysis failed: {e}")
            raise

    def _generate_summary(self, text: str, model_name: str = None) -> str:
        """Generate a concise summary"""
        client, model_config = self._get_client(model_name)

        prompt = f"""请对以下文本内容进行简洁的摘要总结，突出主要内容和核心观点。

文本内容：
{text}

请用2-3段话进行总结。"""

        response = client.chat.completions.create(
            model=model_config.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=model_config.temperature,
            max_tokens=model_config.max_tokens,
        )

        return response.choices[0].message.content.strip()

    def _extract_key_points(self, text: str, model_name: str = None) -> List[str]:
        """Extract key points from text"""
        client, model_config = self._get_client(model_name)

        prompt = f"""请从以下文本中提取5-8个关键要点。每个要点用一句话概括。

文本内容：
{text}

请以以下格式输出：
1. 第一个关键点
2. 第二个关键点
...
"""

        response = client.chat.completions.create(
            model=model_config.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=model_config.temperature,
            max_tokens=model_config.max_tokens,
        )

        # Parse numbered list
        content = response.choices[0].message.content.strip()
        points = []
        for line in content.split("\n"):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith("-") or line.startswith("•")):
                # Remove numbering and bullets
                point = line.lstrip("0123456789.-•) ").strip()
                if point:
                    points.append(point)

        return points

    def _extract_action_items(self, text: str, model_name: str = None) -> List[Dict[str, str]]:
        """Extract action items and TODO tasks"""
        client, model_config = self._get_client(model_name)

        prompt = f"""请从以下文本中识别并提取所有的待办事项、行动项和任务。

文本内容：
{text}

对于每个待办事项，请按以下格式输出：
1. [任务描述] - 负责人：xxx（如果提到）

如果没有明确的待办事项，请回复"无待办事项"。
"""

        response = client.chat.completions.create(
            model=model_config.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=model_config.temperature,
            max_tokens=model_config.max_tokens,
        )

        content = response.choices[0].message.content.strip()

        if "无待办事项" in content or "没有待办事项" in content:
            return []

        # Parse action items
        items = []
        for line in content.split("\n"):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith("-") or line.startswith("•")):
                # Remove numbering
                item_text = line.lstrip("0123456789.-•) ").strip()
                if item_text:
                    # Try to parse assignee
                    assignee = None
                    if "负责人：" in item_text or "责任人：" in item_text:
                        parts = item_text.split("-")
                        if len(parts) > 1:
                            item_text = parts[0].strip()
                            assignee = parts[1].replace("负责人：", "").replace("责任人：", "").strip()

                    items.append({
                        "task": item_text,
                        "assignee": assignee,
                    })

        return items

    def _generate_meeting_minutes(self, text: str, model_name: str = None) -> str:
        """Generate formatted meeting minutes"""
        client, model_config = self._get_client(model_name)

        prompt = f"""请将以下内容整理成正式的会议纪要格式。

文本内容：
{text}

请按以下结构整理：
## 会议纪要

### 会议时间
[如果文本中提到，否则省略]

### 参与人员
[如果文本中提到，否则省略]

### 会议主题
[总结会议主要讨论的主题]

### 讨论内容
[分点总结主要讨论的内容]

### 决议事项
[列出达成的共识和决定]

### 待办事项
[列出需要跟进的任务]

请用正式、简洁的语言。如果某些部分在原文中没有提到，可以省略该部分。
"""

        response = client.chat.completions.create(
            model=model_config.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=model_config.temperature,
            max_tokens=model_config.max_tokens,
        )

        return response.choices[0].message.content.strip()

    def get_available_models(self) -> List[str]:
        """Get list of available AI models"""
        return config.get_available_ai_models()


# Global instance
ai_service = AIService()
