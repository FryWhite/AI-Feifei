from __future__ import annotations

from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI


class ChatError(RuntimeError):
    def __init__(self, kind: str, message: str):
        super().__init__(message)
        self.kind = kind


ERROR_MESSAGES = {
    "missing_key": "还没有设置 DeepSeek API Key，请先在设置中填写。",
    "auth": "API Key 无效，请检查后重试。",
    "timeout": "请求超时了，请稍后再试。",
    "network": "网络连接失败，请检查网络。",
    "rate_limit": "请求太频繁，请稍后再试。",
    "balance": "DeepSeek 账户余额不足，请充值后重试。",
    "unknown": "菲菲暂时无法连接到 AI，请稍后再试。",
}


class DeepSeekClient:
    def __init__(self, api_key: str, base_url: str, model: str, sdk=None):
        self.api_key = api_key.strip()
        self.model = model
        self.sdk = sdk or (
            OpenAI(api_key=self.api_key, base_url=base_url, timeout=30.0, max_retries=1)
            if self.api_key
            else None
        )

    def chat(self, messages: list[dict[str, str]]) -> str:
        if not self.api_key:
            raise ChatError("missing_key", ERROR_MESSAGES["missing_key"])
        try:
            response = self.sdk.chat.completions.create(
                model=self.model, messages=messages, temperature=0.8, max_tokens=800
            )
            content = response.choices[0].message.content
            if not content:
                raise ChatError("unknown", ERROR_MESSAGES["unknown"])
            return content.strip()
        except ChatError:
            raise
        except APITimeoutError as exc:
            raise ChatError("timeout", ERROR_MESSAGES["timeout"]) from exc
        except APIConnectionError as exc:
            raise ChatError("network", ERROR_MESSAGES["network"]) from exc
        except APIStatusError as exc:
            kind = "unknown"
            if exc.status_code in (401, 403):
                kind = "auth"
            elif exc.status_code == 429:
                kind = "rate_limit"
            elif exc.status_code == 402:
                kind = "balance"
            raise ChatError(kind, ERROR_MESSAGES[kind]) from exc
        except Exception as exc:
            raise ChatError("unknown", ERROR_MESSAGES["unknown"]) from exc

    def chat_stream(self, messages: list[dict[str, str]], cancelled):
        if not self.api_key:
            raise ChatError("missing_key", ERROR_MESSAGES["missing_key"])
        stream = None
        try:
            stream = self.sdk.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.8,
                max_tokens=800,
                stream=True,
            )
            for chunk in stream:
                if cancelled.is_set():
                    break
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                reasoning = getattr(delta, "reasoning_content", None)
                content = getattr(delta, "content", None)
                if reasoning:
                    yield "reasoning", reasoning
                if content:
                    yield "content", content
        except APITimeoutError as exc:
            raise ChatError("timeout", ERROR_MESSAGES["timeout"]) from exc
        except APIConnectionError as exc:
            raise ChatError("network", ERROR_MESSAGES["network"]) from exc
        except APIStatusError as exc:
            kind = "unknown"
            if exc.status_code in (401, 403):
                kind = "auth"
            elif exc.status_code == 429:
                kind = "rate_limit"
            elif exc.status_code == 402:
                kind = "balance"
            raise ChatError(kind, ERROR_MESSAGES[kind]) from exc
        except ChatError:
            raise
        except Exception as exc:
            raise ChatError("unknown", ERROR_MESSAGES["unknown"]) from exc
        finally:
            if cancelled.is_set() and stream is not None:
                stream.close()
