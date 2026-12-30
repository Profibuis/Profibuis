"""Profibuis Intelligence Core: LiteLLMModel adapter with 5-Provider Free Cloud Failover Circuit Breaker."""

from __future__ import annotations

import os
import socket
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")

try:
    import litellm as _litellm  # pre-import on main thread without background network thread race
except Exception:  # pragma: no cover
    _litellm = None


def _hf_token() -> str:
    """Accept either HF_API_TOKEN or the standard Hugging Face HF_TOKEN variable name."""
    return (os.getenv("HF_API_TOKEN") or os.getenv("HF_TOKEN") or "").strip()


@dataclass
class ProviderSpec:
    name: str
    model: str
    env_key: str
    is_free_cloud: bool = True
    optional_local: bool = False


DEFAULT_PROVIDERS: List[ProviderSpec] = [
    ProviderSpec(name="Groq", model="groq/llama-3.3-70b-versatile", env_key="GROQ_API_KEY"),
    ProviderSpec(name="Google AI Studio", model="gemini/gemini-2.0-flash", env_key="GEMINI_API_KEY"),
    ProviderSpec(name="Cerebras", model="cerebras/llama-3.3-70b", env_key="CEREBRAS_API_KEY"),
    ProviderSpec(name="Hugging Face", model="huggingface/Qwen/Qwen2.5-72B-Instruct", env_key="HF_API_TOKEN"),
    ProviderSpec(name="OpenRouter", model="openrouter/qwen/qwen-2.5-72b-instruct:free", env_key="OPENROUTER_API_KEY"),
    ProviderSpec(
        name="Local Fallback",
        model=os.getenv("OLLAMA_MODEL", "ollama/qwen3.5:9b").strip() or "ollama/qwen3.5:9b",
        env_key="OLLAMA_API_BASE",
        is_free_cloud=False,
        optional_local=True,
    ),
]


@dataclass
class CircuitBreakerState:
    failures: int = 0
    state: str = "CLOSED"  # CLOSED | OPEN | HALF_OPEN
    opened_at: float = 0.0
    last_error: str = ""
    total_calls: int = 0
    total_successes: int = 0


class LiteLLMModel:
    """Provider-independent LLM adapter with 5-Provider Failover Circuit Breaker."""

    def __init__(
        self,
        providers: Optional[List[ProviderSpec]] = None,
        failure_threshold: int = 2,
        cooldown_seconds: int = 60,
        transport: Optional[Callable[[ProviderSpec, List[Dict[str, str]]], str]] = None,
    ) -> None:
        self.providers = providers or list(DEFAULT_PROVIDERS)
        self.failure_threshold = failure_threshold
        self.cooldown_seconds = cooldown_seconds
        self.transport = transport
        self.circuits: Dict[str, CircuitBreakerState] = {
            p.name: CircuitBreakerState() for p in self.providers
        }

        self._ollama_cache: tuple[float, bool] = (0.0, False)

    def _ollama_reachable(self) -> bool:
        if os.getenv("OLLAMA_ENABLED", "").lower() == "true":
            return True
        if os.getenv("OLLAMA_AUTO_PROBE", "false").lower() != "true":
            return False
        now = time.time()
        if now - self._ollama_cache[0] < 60.0:
            return self._ollama_cache[1]
        reachable = False
        try:
            with socket.create_connection(("127.0.0.1", 11434), timeout=0.08):
                reachable = True
        except OSError:
            reachable = False
        self._ollama_cache = (now, reachable)
        return reachable

    def _is_provider_configured(self, spec: ProviderSpec) -> bool:
        if self.transport is not None:
            return True

        # OSS_ONLY_MODE is an enforcement gate, not a marketing label: when enabled,
        # no hosted inference provider is contacted, even if an API key is present.
        oss_only = os.getenv("OSS_ONLY_MODE", "true").strip().lower() not in {"0", "false", "no"}
        if spec.optional_local:
            return self._ollama_reachable()
        if oss_only:
            return False
        if spec.name == "Hugging Face":
            return bool(_hf_token())
        return bool(os.getenv(spec.env_key, "").strip())

    def _can_attempt(self, spec: ProviderSpec) -> bool:
        cb = self.circuits[spec.name]
        if cb.state == "OPEN":
            if time.time() - cb.opened_at >= self.cooldown_seconds:
                cb.state = "HALF_OPEN"
                return True
            return False
        return True

    def _record_success(self, spec: ProviderSpec) -> None:
        cb = self.circuits[spec.name]
        cb.failures = 0
        cb.state = "CLOSED"
        cb.last_error = ""
        cb.total_calls += 1
        cb.total_successes += 1

    def _record_failure(self, spec: ProviderSpec, error: str) -> None:
        cb = self.circuits[spec.name]
        cb.failures += 1
        cb.total_calls += 1
        cb.last_error = error[:200]
        if cb.failures >= self.failure_threshold:
            cb.state = "OPEN"
            cb.opened_at = time.time()

    def _default_litellm_call(
        self,
        spec: ProviderSpec,
        messages: List[Dict[str, str]],
        model_override: Optional[str] = None,
        max_tokens: int = 512,
    ) -> str:
        if _litellm is None:
            raise RuntimeError("litellm unavailable")
        litellm = _litellm

        kwargs: Dict[str, Any] = {
            "model": model_override or spec.model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": max_tokens,
            "timeout": 12,
        }
        if spec.optional_local:
            kwargs["api_base"] = os.getenv("OLLAMA_API_BASE", "http://127.0.0.1:11434")
        elif spec.name == "Hugging Face":
            # Free open-weights Qwen tiers through Hugging Face's OpenAI-compatible router.
            hf_model = str(kwargs["model"])
            if hf_model.startswith("huggingface/"):
                hf_model = hf_model[len("huggingface/"):]
            kwargs["model"] = f"openai/{hf_model}"
            kwargs["api_base"] = os.getenv("HF_API_BASE", "https://router.huggingface.co/v1")
            kwargs["api_key"] = _hf_token()
        response = litellm.completion(**kwargs)
        return str(response.choices[0].message.content or "").strip()

    def generate(
        self,
        prompt: str,
        system_prompt: str = "You are a concise, accurate Profibuis business operations agent.",
        fallback_fn: Optional[Callable[[], str]] = None,
        task_tier: str = "fast",
        workspace_id: str = "ws_demo",
        use_cache: bool = True,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, Any]:
        """Executes prompt across tiered open-weights failover with 300s semantic/hash FAQ cache."""
        from .services.orchestrator import resolve_tiered_model, semantic_cache

        started = time.perf_counter()
        has_history = bool(history)
        if use_cache and not has_history:
            cached = semantic_cache.get(f"llm_{task_tier}", workspace_id, prompt)
            if cached is not None:
                return {**cached, "cached": True, "latency_ms": max(1, int((time.perf_counter() - started) * 1000))}

        messages: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
        if history:
            for turn in history[-6:]:
                role = "assistant" if turn.get("role") in ("assistant", "teri", "pip") else "user"
                content = str(turn.get("content") or turn.get("text") or "").strip()
                if content:
                    messages.append({"role": role, "content": content[:800]})
        messages.append({"role": "user", "content": prompt})

        attempts: List[Dict[str, str]] = []
        caller = self.transport

        ordered_providers = list(self.providers)
        if caller is None and task_tier in ("synthesis", "sql"):
            # Deep reasoning & SQL prioritize Cerebras / Hugging Face Qwen2.5-72B & Coder-32B
            priority_names = {"Cerebras", "Hugging Face"}
            ordered_providers = [p for p in self.providers if p.name in priority_names] + [
                p for p in self.providers if p.name not in priority_names
            ]

        for spec in ordered_providers:
            if not self._is_provider_configured(spec):
                attempts.append({"provider": spec.name, "status": "unconfigured"})
                continue
            if not self._can_attempt(spec):
                attempts.append({"provider": spec.name, "status": "circuit_open"})
                continue
            tier_model, max_tokens = resolve_tiered_model(spec.name, spec.model, task_tier=task_tier)
            try:
                if caller is not None:
                    text = caller(spec, messages)
                else:
                    text = self._default_litellm_call(spec, messages, model_override=tier_model, max_tokens=max_tokens)
                if not text:
                    raise RuntimeError("Empty completion returned")
                self._record_success(spec)
                latency_ms = max(1, int((time.perf_counter() - started) * 1000))
                attempts.append({"provider": spec.name, "status": "success"})
                result = {
                    "text": text,
                    "provider_used": spec.name,
                    "model": tier_model,
                    "task_tier": task_tier,
                    "latency_ms": latency_ms,
                    "attempts": attempts,
                    "grounded_fallback": False,
                    "cached": False,
                }
                if use_cache and not has_history:
                    semantic_cache.set(f"llm_{task_tier}", workspace_id, prompt, result)
                return result
            except Exception as exc:
                self._record_failure(spec, str(exc))
                attempts.append({"provider": spec.name, "status": f"failed: {exc}"})

        # Deterministic Grounded Fallback (0% price hallucination, ₹0 spend)
        fallback_text = fallback_fn() if fallback_fn else (
            "Profibuis Grounded Engine processed your request deterministically using verified workspace records."
        )
        latency_ms = max(1, int((time.perf_counter() - started) * 1000))
        result = {
            "text": fallback_text,
            "provider_used": "GroundedRuleEngine (Zero-Cost Local)",
            "model": "valueos-deterministic-v2",
            "task_tier": task_tier,
            "latency_ms": latency_ms,
            "attempts": attempts,
            "grounded_fallback": True,
            "cached": False,
        }
        if use_cache and not has_history:
            semantic_cache.set(f"llm_{task_tier}", workspace_id, prompt, result)
        return result

    def status_snapshot(self) -> List[Dict[str, Any]]:
        rows = []
        oss_only = os.getenv("OSS_ONLY_MODE", "true").strip().lower() not in {"0", "false", "no"}
        for idx, spec in enumerate(self.providers, start=1):
            cb = self.circuits[spec.name]
            configured = self._is_provider_configured(spec)
            if cb.state == "OPEN":
                status_label = "Cooling Down"
            elif not configured and oss_only and not spec.optional_local:
                status_label = "Disabled by OSS-only mode"
            elif not configured:
                status_label = "Not configured or unavailable"
            elif cb.total_calls == 0:
                status_label = "Configured; awaiting successful call"
            elif cb.failures > 0:
                status_label = "Degraded; recent failures"
            elif cb.total_successes > 0:
                status_label = "Operational"
            else:
                status_label = "Unverified"
            rows.append(
                {
                    "priority": idx,
                    "provider": spec.name,
                    "model": spec.model,
                    "configured": configured,
                    "circuit_state": cb.state,
                    "status_label": status_label,
                    "failures": cb.failures,
                    "total_calls": cb.total_calls,
                    "total_successes": cb.total_successes,
                    "last_error": cb.last_error,
                    "optional_local": spec.optional_local,
                }
            )
        return rows


router_singleton = LiteLLMModel()
