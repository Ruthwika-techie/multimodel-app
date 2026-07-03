# Load environment variables from .env
from dotenv import load_dotenv
load_dotenv()

import os
import time
import textwrap
from openai import OpenAI, APITimeoutError, APIStatusError

# Create a client pointed at OpenRouter instead of OpenAI
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

TIMEOUT = 30

QUESTION = "What is Retrieval Augmented Generation (RAG)?"

MODELS = [
    "deepseek/deepseek-chat-v3",
    "openai/gpt-4o-mini",
]

# Cost per million tokens in USD — update these if OpenRouter changes its rates
PRICES = {
    "deepseek/deepseek-chat-v3": {"input": 0.14, "output": 0.28},
    "openai/gpt-4o-mini":        {"input": 0.15, "output": 0.60},
}

# ── table layout ──────────────────────────────────────────────────────────────
COL_W   = 38   # visible characters of content per column
PAD     = 1    # space on each side of cell content
PREVIEW = 200  # max answer characters to show in the table


def ask(model: str, question: str) -> dict:
    """Call one model and return a result dict.

    Success keys: answer, latency, input_tokens, output_tokens, cost.
    Failure key:  error (string describing what went wrong).
    """
    try:
        start = time.time()
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": question}],
            timeout=TIMEOUT,
        )
        latency = time.time() - start

        answer        = response.choices[0].message.content
        input_tokens  = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens

        price = PRICES.get(model, {"input": 0.0, "output": 0.0})
        cost  = (input_tokens * price["input"] + output_tokens * price["output"]) / 1_000_000

        return {
            "answer":        answer,
            "latency":       latency,
            "input_tokens":  input_tokens,
            "output_tokens": output_tokens,
            "cost":          cost,
        }

    except APITimeoutError:
        return {"error": f"Timed out after {TIMEOUT}s"}

    except APIStatusError as e:
        return {"error": f"HTTP {e.status_code}: {e.message}"}

    except Exception as e:
        return {"error": str(e)}


# ── table helpers ─────────────────────────────────────────────────────────────

def _cell(text: str) -> str:
    """Pad content to COL_W with PAD spaces on each side."""
    return f"{' ' * PAD}{text:<{COL_W}}{' ' * PAD}"

def _rule(left: str, mid: str, right: str) -> str:
    bar = "─" * (COL_W + PAD * 2)
    return f"{left}{bar}{mid}{bar}{right}"

def _row(*cells: str) -> str:
    return "│" + "│".join(_cell(c) for c in cells) + "│"


def print_table(models: list[str], results: list[dict]) -> None:
    # ── header: model names ───────────────────────────────────────────────────
    print(_rule("┌", "┬", "┐"))
    print(_row(*[m.split("/")[-1] for m in models]))   # short name fits better
    print(_rule("├", "┼", "┤"))

    # ── stats: latency + cost, then token counts ──────────────────────────────
    stat_cells  = []
    token_cells = []

    for r in results:
        if "error" in r:
            stat_cells.append(f"ERROR: {r['error'][:COL_W - 7]}")
            token_cells.append("")
        else:
            stat_cells.append(
                f"Latency: {r['latency']:.2f}s    Cost: ${r['cost']:.6f}"
            )
            token_cells.append(
                f"Tokens:  {r['input_tokens']} in / {r['output_tokens']} out"
            )

    print(_row(*stat_cells))
    print(_row(*token_cells))

    # ── answer preview ────────────────────────────────────────────────────────
    print(_rule("├", "┼", "┤"))

    columns = []
    for r in results:
        if "error" in r:
            columns.append(["(no answer)"])
        else:
            snippet = r["answer"][:PREVIEW]
            if len(r["answer"]) > PREVIEW:
                snippet += "…"
            columns.append(textwrap.wrap(snippet, width=COL_W) or ["(empty)"])

    for i in range(max(len(col) for col in columns)):
        cells = [col[i] if i < len(col) else "" for col in columns]
        print(_row(*cells))

    print(_rule("└", "┴", "┘"))


# ── main ──────────────────────────────────────────────────────────────────────

print(f"Question: {QUESTION}\n")

results = [ask(model, QUESTION) for model in MODELS]

print_table(MODELS, results)
