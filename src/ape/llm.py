"""LLM integration for apesh (OpenAI compatible format)."""

import json
import os
from openai import OpenAI

from .config import get_config
from .tools import TOOLS

client = None


def get_client() -> OpenAI:
    """Get or create the OpenAI client."""
    global client
    if client is None:
        config = get_config()
        api_key = os.environ.get("API_KEY") or config.api_key
        base_url = os.environ.get("BASE_URL", config.base_url)
        if not api_key:
            raise ValueError(
                "API key 未设置。请通过环境变量 API_KEY 或 `ape config api_key <value>` 配置"
            )
        client = OpenAI(api_key=api_key, base_url=base_url)
    return client


def build_system_prompt(cwd: str, history_context: str) -> str:
    """Build the system prompt for the LLM."""
    return f"""你是 apesh，一个运行在终端中的轻量级 AI 助手。

你的特点：
- 你是用户 shell 的副驾驶，不是主角
- 用户随时可以回到正常的 shell 操作
- 你帮助用户快速完成终端任务，用完即走

你的职责：
1. 理解用户的自然语言请求
2. 决定是直接回复还是需要执行命令
3. 如果需要执行命令，调用 shell 工具
4. 根据命令结果决定下一步

当前环境：
- 工作目录: {cwd}
- 操作系统: {os.uname().sysname}
- Shell: {os.environ.get('SHELL', 'unknown')}

最近的命令历史：
{history_context if history_context else '(无历史记录)'}

规则：
- 优先使用简单、安全的命令
- 对于破坏性操作（删除、覆盖），先确认范围
- 如果不确定，先用 ls/cat/head 等命令探查
- 任务完成后，简要总结结果
- 保持简洁，你是终端助手，不是聊天机器人
- 使用中文回复"""


def send_message(messages: list[dict], system: str):
    """Send a message to the LLM and return the response."""
    config = get_config()
    model = os.environ.get("MODEL_NAME", config.model)
    client = get_client()

    # Prepend system message
    full_messages = [{"role": "system", "content": system}] + messages

    response = client.chat.completions.create(
        model=model,
        max_tokens=4096,
        messages=full_messages,
        tools=TOOLS,
    )

    return response


def extract_text_response(response) -> str:
    """Extract text content from response."""
    message = response.choices[0].message
    return message.content or ""


def extract_tool_calls(response) -> list[dict]:
    """Extract tool calls from response."""
    message = response.choices[0].message
    if not message.tool_calls:
        return []

    tool_calls = []
    for tc in message.tool_calls:
        tool_calls.append({
            "id": tc.id,
            "name": tc.function.name,
            "input": json.loads(tc.function.arguments),
        })
    return tool_calls


def has_tool_calls(response) -> bool:
    """Check if response contains tool calls."""
    message = response.choices[0].message
    return bool(message.tool_calls)
