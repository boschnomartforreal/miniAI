import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
import numpy as np
import re
import urllib.request
import urllib.parse
import json
import threading
import time
import requests
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS

# ─────────────────────────────────────────────
# IDENTITY
# ─────────────────────────────────────────────
MODEL_NAME    = "miniAI"
MODEL_VERSION = "5.0-CoT"
MODEL_ID      = f"{MODEL_NAME} {MODEL_VERSION}"
BASE_DIR      = Path(__file__).resolve().parent
SERVER_PORT   = 5000

def print_banner():
    print("=" * 60)
    print(f"  {MODEL_ID} — Decoder-Only Transformer + Chain-of-Thought")
    print("=" * 60)

# ─────────────────────────────────────────────
# DEVICE
# ─────────────────────────────────────────────
device = "cuda" if torch.cuda.is_available() else "cpu"
print_banner()
print(f"  Device: {device}")
print()

# ─────────────────────────────────────────────
# 1. TOOL PLUGINS
# ─────────────────────────────────────────────

WEATHER_API_KEY    = ""

def run_google_search(query: str) -> str:
    print(f"  [Search Tool] Searching for: {query}")
    try:
        from googlesearch import search
        results = list(search(query, num_results=3, advanced=True))
        if results:
            snippets = []
            for r in results:
                desc = getattr(r, 'description', '')
                if desc:
                    snippets.append(desc)
            if snippets:
                combined = " ".join(snippets)
                return combined[:300]
    except Exception as e:
        print(f"  [Search Tool] Google search failed: {e}. Falling back to DuckDuckGo.")
    
    # Fallback to DDG HTML scraping
    try:
        encoded = urllib.parse.quote_plus(query)
        url = f"https://html.duckduckgo.com/html/?q={encoded}"
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        snippets = re.findall(
            r'class="result__snippet"[^>]*>(.*?)</a>', html, re.DOTALL
        )
        if snippets:
            text = re.sub(r"<[^>]+>", "", snippets[0]).strip()
            return text[:300]
        return "No results found."
    except Exception as exc:
        return f"Search unavailable: {exc}"


def run_weather_engine(location: str) -> str:
    loc = location.strip().lower()
    if WEATHER_API_KEY:
        try:
            encoded = urllib.parse.quote_plus(loc)
            url = (
                f"https://api.openweathermap.org/data/2.5/weather"
                f"?q={encoded}&appid={WEATHER_API_KEY}&units=metric"
            )
            req = urllib.request.Request(url, headers={"User-Agent": "miniAI/5.0"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read())
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"].capitalize()
            return f"{temp:.1f}C, {desc}"
        except Exception as exc:
            return f"Weather API error: {exc}"

    registry = {
        "bangkok":   "32C, Sunny",
        "london":    "14C, Rainy",
        "new york":  "22C, Partly Cloudy",
        "tokyo":     "19C, Breezy",
        "paris":     "17C, Overcast",
        "sydney":    "21C, Clear",
        "singapore": "30C, Humid",
        "dubai":     "38C, Hazy",
        "berlin":    "16C, Cloudy",
        "seoul":     "20C, Clear",
        "mumbai":    "33C, Humid",
    }
    return registry.get(loc, f"20C, Clear (simulated for {location})")


def run_math_engine(expression: str) -> str:
    clean = re.sub(r"[^0-9+\-*/().\s]", "", expression).strip()
    if not clean:
        return "Invalid expression."
    try:
        result = eval(clean, {"__builtins__": {}}, {})
        return str(result)
    except Exception:
        return "Calculation error."


def global_tool_router(command: str) -> str:
    if ":" not in command:
        return "Bad syntax — expected 'tool: argument'."
    tool, args = command.split(":", 1)
    tool = tool.strip().lower()
    args = args.strip()
    print(f"\n  [{MODEL_ID} ROUTER] tool={tool!r}  args={args!r}")
    dispatch = {
        "search":  run_google_search,
        "weather": run_weather_engine,
        "math":    run_math_engine,
    }
    fn = dispatch.get(tool)
    if fn:
        return fn(args)
    return f"Unknown tool '{tool}'."


# ─────────────────────────────────────────────
# 2. VOCABULARY & DATASET
# ─────────────────────────────────────────────

SPECIAL_TOKENS = [
    "<|user|>", "<|tool_call|>", "<|tool_response|>", 
    "<|pad|>", "<|assistant|>", "<|think|>", "<|end_think|>"
]

RAW_SAMPLES = [
    "<|user|> hi <|assistant|> <|think|> The user is greeting me. I should be polite. <|end_think|> hello! i am miniAI 5.0, how can i help you today?",
    "<|user|> what is your name <|assistant|> <|think|> The user is asking for my identity. I am version 5.0 with reasoning. <|end_think|> i am miniAI 5.0, an advanced language model.",
    "<|user|> who made you <|assistant|> <|think|> I am a decoder-only model designed for demonstration purposes. <|end_think|> i was built as miniAI 5.0, a decoder-only transformer with chain-of-thought.",
    "<|user|> tell me a fact <|assistant|> <|think|> The user wants a fact. I will tell them about the speed of Earth's orbit. <|end_think|> the earth orbits the sun at roughly 29.8 km per second.",
    "<|user|> what is the weather in london <|assistant|> <|think|> I need to check the weather in London. I will use the weather tool. <|end_think|> <|tool_call|> weather: london <|tool_response|> 14C, Rainy",
    "<|user|> check weather in bangkok <|assistant|> <|think|> Checking weather for Bangkok requires a tool call. <|end_think|> <|tool_call|> weather: bangkok <|tool_response|> 32C, Sunny",
    "<|user|> weather in tokyo <|assistant|> <|think|> Calling weather tool for Tokyo. <|end_think|> <|tool_call|> weather: tokyo <|tool_response|> 19C, Breezy",
    "<|user|> compute 150 times 3 <|assistant|> <|think|> This is a math calculation. I will delegate it to the math tool. <|end_think|> <|tool_call|> math: 150 * 3 <|tool_response|> 450",
    "<|user|> solve (40 + 60) * 5 <|assistant|> <|think|> This expression is complex, I must evaluate it with the math tool. <|end_think|> <|tool_call|> math: (40 + 60) * 5 <|tool_response|> 500",
    "<|user|> what is 7 to the power of 3 <|assistant|> <|think|> Using the math tool to calculate powers. <|end_think|> <|tool_call|> math: 7 ** 3 <|tool_response|> 343",
    "<|user|> search for space news <|assistant|> <|think|> I need current space news. I'll search Google. <|end_think|> <|tool_call|> search: space news <|tool_response|> rover uncovers ancient water pathways on mars.",
    "<|user|> find tech stock news <|assistant|> <|think|> Looking up tech stock indexes on the web. <|end_think|> <|tool_call|> search: tech stock indexes today <|tool_response|> tech indexes surge amid earnings releases.",
    "<|user|> what is the capital of france <|assistant|> <|think|> I know this fact. The capital is Paris. No search needed. <|end_think|> the capital of france is paris.",
]

_SPECIAL_PATTERN = "|".join(re.escape(t) for t in SPECIAL_TOKENS)
_TOKEN_RE = re.compile(rf"(?:{_SPECIAL_PATTERN})|\w+|[+\-*/():.?!,]")

def tokenize(text: str):
    return _TOKEN_RE.findall(text)

def build_vocab(samples):
    words = set()
    for s in samples:
        words.update(tokenize(s))
    vocab = sorted(words)
    if "<|pad|>" in vocab:
        vocab.remove("<|pad|>")
    vocab = ["<|pad|>"] + vocab
    t2i = {t: i for i, t in enumerate(vocab)}
    i2t = {i: t for t, i in t2i.items()}
    return t2i, i2t, len(vocab)

TOKEN_TO_IDX, IDX_TO_TOKEN, VOCAB_SIZE = build_vocab(RAW_SAMPLES)
PAD_ID = TOKEN_TO_IDX["<|pad|>"]

ENCODED_SAMPLES = [
    [TOKEN_TO_IDX[t] for t in tokenize(s) if t in TOKEN_TO_IDX]
    for s in RAW_SAMPLES
]

# ─────────────────────────────────────────────
# HYPERPARAMETERS
# ─────────────────────────────────────────────
BLOCK_SIZE    = 64
EMBED_SIZE    = 384
NUM_HEADS     = 6
NUM_LAYERS    = 6
DROPOUT       = 0.1
BATCH_SIZE    = 32
LEARNING_RATE = 3e-4
EPOCHS        = 4000


def make_batch(encoded, block_size, batch_size):
    xs, ys = [], []
    for _ in range(batch_size):
        seq = encoded[np.random.randint(len(encoded))].copy()
        needed = block_size + 1
        if len(seq) < needed:
            seq += [PAD_ID] * (needed - len(seq))
        start = np.random.randint(0, len(seq) - block_size)
        xs.append(seq[start : start + block_size])
        ys.append(seq[start + 1 : start + block_size + 1])
    x = torch.tensor(xs, dtype=torch.long, device=device)
    y = torch.tensor(ys, dtype=torch.long, device=device)
    return x, y


# ─────────────────────────────────────────────
# 3. TRANSFORMER ARCHITECTURE
# ─────────────────────────────────────────────

class CausalSelfAttention(nn.Module):
    def __init__(self, embed_size, heads, dropout=0.0):
        super().__init__()
        assert embed_size % heads == 0
        self.heads    = heads
        self.head_dim = embed_size // heads
        self.scale    = self.head_dim ** -0.5
        self.qkv_proj = nn.Linear(embed_size, embed_size * 3, bias=False)
        self.out_proj  = nn.Linear(embed_size, embed_size, bias=False)
        self.attn_drop = nn.Dropout(dropout)

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv_proj(x).chunk(3, dim=-1)
        def split_heads(t):
            return t.view(B, T, self.heads, self.head_dim).transpose(1, 2)
        q, k, v = split_heads(q), split_heads(k), split_heads(v)
        scores = (q @ k.transpose(-2, -1)) * self.scale
        mask   = torch.tril(torch.ones(T, T, device=x.device)).view(1, 1, T, T)
        scores = scores.masked_fill(mask == 0, float("-inf"))
        weights = self.attn_drop(F.softmax(scores, dim=-1))
        out = (weights @ v).transpose(1, 2).contiguous().view(B, T, C)
        return self.out_proj(out)


class FeedForward(nn.Module):
    def __init__(self, embed_size, dropout=0.0):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(embed_size, 4 * embed_size, bias=False),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(4 * embed_size, embed_size, bias=False),
        )

    def forward(self, x):
        return self.net(x)


class TransformerBlock(nn.Module):
    def __init__(self, embed_size, heads, dropout=0.0):
        super().__init__()
        self.ln1  = nn.LayerNorm(embed_size)
        self.attn = CausalSelfAttention(embed_size, heads, dropout)
        self.ln2  = nn.LayerNorm(embed_size)
        self.ffn  = FeedForward(embed_size, dropout)
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        x = x + self.drop(self.attn(self.ln1(x)))
        x = x + self.drop(self.ffn(self.ln2(x)))
        return x


class MiniAI(nn.Module):
    def __init__(self, vocab_size, embed_size, heads, layers, block_size, dropout=0.0):
        super().__init__()
        self.block_size = block_size
        self.name       = MODEL_ID
        self.token_emb  = nn.Embedding(vocab_size, embed_size, padding_idx=PAD_ID)
        self.pos_emb    = nn.Embedding(block_size, embed_size)
        self.drop       = nn.Dropout(dropout)
        self.blocks     = nn.Sequential(
            *[TransformerBlock(embed_size, heads, dropout) for _ in range(layers)]
        )
        self.ln_final = nn.LayerNorm(embed_size)
        self.head     = nn.Linear(embed_size, vocab_size, bias=False)
        self.head.weight = self.token_emb.weight
        self._init_weights()

    def _init_weights(self):
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.xavier_uniform_(m.weight)
            elif isinstance(m, nn.Embedding):
                nn.init.normal_(m.weight, std=0.02)

    def forward(self, idx, targets=None):
        B, T = idx.shape
        tok    = self.token_emb(idx)
        pos    = self.pos_emb(torch.arange(T, device=idx.device))
        x      = self.drop(tok + pos)
        x      = self.blocks(x)
        x      = self.ln_final(x)
        logits = self.head(x)
        loss   = None
        if targets is not None:
            loss = F.cross_entropy(
                logits.view(-1, logits.size(-1)),
                targets.view(-1),
                ignore_index=PAD_ID,
            )
        return logits, loss

    @torch.no_grad()
    def generate(self, prompt_ids, max_new_tokens=60, temperature=0.7, top_k=30):
        self.eval()
        ids = prompt_ids.clone()
        tool_call_id    = TOKEN_TO_IDX.get("<|tool_call|>", -1)
        tool_resp_id    = TOKEN_TO_IDX.get("<|tool_response|>", -1)
        generated_ids   = ids[0].tolist()
        collecting_tool = False
        tool_buffer     = []

        for _ in range(max_new_tokens):
            ctx = ids[:, -self.block_size:]
            logits, _ = self(ctx)
            logits = logits[:, -1, :] / max(temperature, 1e-6)
            if top_k > 0:
                top_vals, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                logits[logits < top_vals[:, -1:]] = float("-inf")
            probs      = F.softmax(logits, dim=-1)
            next_id    = torch.multinomial(probs, num_samples=1)
            next_token = next_id.item()

            if next_token == tool_call_id:
                collecting_tool = True
                tool_buffer     = []
                generated_ids.append(next_token)
                ids = torch.cat([ids, next_id], dim=1)
                continue

            if collecting_tool:
                if next_token == tool_resp_id:
                    tool_command = " ".join(
                        IDX_TO_TOKEN.get(i, "") for i in tool_buffer
                    ).strip()
                    tool_result = global_tool_router(tool_command)
                    result_ids  = [
                        TOKEN_TO_IDX[t]
                        for t in tokenize(tool_result)
                        if t in TOKEN_TO_IDX
                    ]
                    generated_ids.append(next_token)
                    generated_ids.extend(result_ids)
                    resp_tensor = torch.tensor([result_ids], dtype=torch.long, device=device)
                    ids = torch.cat([ids, next_id, resp_tensor], dim=1)
                    collecting_tool = False
                    tool_buffer     = []
                    continue
                else:
                    tool_buffer.append(next_token)

            generated_ids.append(next_token)
            ids = torch.cat([ids, next_id], dim=1)

        return generated_ids

    def identify(self):
        params = sum(p.numel() for p in self.parameters())
        return (
            f"{MODEL_ID} | params={params:,} | "
            f"layers={NUM_LAYERS} | heads={NUM_HEADS} | embed={EMBED_SIZE}"
        )


# ─────────────────────────────────────────────
# 4. TRAINING
# ─────────────────────────────────────────────

def train(model):
    optimizer = optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=0.01)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)
    model.train()
    print(f"\n[{MODEL_ID}] Training started — {EPOCHS} epochs\n")
    for epoch in range(1, EPOCHS + 1):
        x, y    = make_batch(ENCODED_SAMPLES, BLOCK_SIZE, BATCH_SIZE)
        _, loss = model(x, targets=y)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()
        scheduler.step()
        if epoch % 500 == 0 or epoch == 1:
            print(
                f"  epoch {epoch:>5}/{EPOCHS} | "
                f"loss={loss.item():.4f} | "
                f"lr={scheduler.get_last_lr()[0]:.2e}"
            )
    print(f"\n[{MODEL_ID}] Training complete.\n")
    return model


# ─────────────────────────────────────────────
# 5. INFERENCE
# ─────────────────────────────────────────────

def decode(ids):
    return " ".join(IDX_TO_TOKEN.get(i, "?") for i in ids)


def respond(model, user_input, max_tokens=100):
    prompt = f"<|user|> {user_input} <|assistant|>"
    ids    = [TOKEN_TO_IDX[t] for t in tokenize(prompt) if t in TOKEN_TO_IDX]
    if not ids:
        return "I could not understand that."
    prompt_tensor = torch.tensor([ids], dtype=torch.long, device=device)
    output_ids    = model.generate(prompt_tensor, max_new_tokens=max_tokens)
    reply_ids     = output_ids[len(ids):]
    return decode(reply_ids)


# ─────────────────────────────────────────────
# 6. FLASK API
# ─────────────────────────────────────────────

app = Flask(__name__)
CORS(app)

trained_model = None

@app.route("/")
def index():
    """Serve the main HTML page"""
    try:
        html_path = BASE_DIR / "index.html"
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read(), 200, {"Content-Type": "text/html"}
    except FileNotFoundError:
        return jsonify({"error": "index.html not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "Missing 'message' field"}), 400
    user_input = data["message"].strip()
    if not user_input:
        return jsonify({"error": "Empty message"}), 400
    
    try:
        reply = respond(trained_model, user_input, max_tokens=100)
        return jsonify({"reply": reply, "model": MODEL_ID})
    except Exception as e:
        return jsonify({"error": f"Error processing message: {str(e)}"}), 500

@app.route("/identify", methods=["GET"])
def identify():
    try:
        return jsonify({"identity": trained_model.identify()})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def wait_for_backend(port=SERVER_PORT, timeout=10.0):
    url = f"http://127.0.0.1:{port}/identify"
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            resp = requests.get(url, timeout=1.0)
            if resp.ok:
                return True
        except Exception:
            pass
        time.sleep(0.2)
    return False


def run_flask_server():
    app.run(host="127.0.0.1", port=SERVER_PORT, debug=False, use_reloader=False)


def launch_desktop_window():
    try:
        import webview
    except ImportError:
        raise RuntimeError(
            "pywebview is required for desktop mode. Install with: pip install pywebview"
        )

    server_thread = threading.Thread(target=run_flask_server, daemon=True)
    server_thread.start()
    if not wait_for_backend():
        print("WARNING: Backend did not become ready in time. The desktop window may load slowly.")

    webview.create_window("miniAI 5.0", f"http://127.0.0.1:{SERVER_PORT}", width=900, height=760)
    webview.start()


# ─────────────────────────────────────────────
# 7. MODEL PERSISTENCE
# ─────────────────────────────────────────────

import os

MODEL_PATH = "trained_model.pth"

def save_model(model, path=MODEL_PATH):
    """Save trained model to disk"""
    try:
        torch.save(model.state_dict(), path)
        print(f"  [✓] Model saved to {path}")
    except Exception as e:
        print(f"  [!] Failed to save model: {e}")

def load_model(model, path=MODEL_PATH):
    """Load trained model from disk"""
    if os.path.exists(path):
        try:
            model.load_state_dict(torch.load(path, map_location=device))
            print(f"  [✓] Model loaded from {path}")
            return True
        except Exception as e:
            print(f"  [!] Failed to load model: {e}")
            return False
    return False

# ─────────────────────────────────────────────
# 8. ENTRY POINT
# ─────────────────────────────────────────────

def main():
    global trained_model, SERVER_PORT

    import argparse

    parser = argparse.ArgumentParser(description="miniAI 5.0 desktop/web application")
    parser.add_argument("--desktop", action="store_true", help="Open the app in a native desktop window")
    parser.add_argument("--port", type=int, default=5000, help="Port for the local web server")
    args = parser.parse_args()

    SERVER_PORT = args.port
    
    trained_model = MiniAI(
        vocab_size=VOCAB_SIZE,
        embed_size=EMBED_SIZE,
        heads=NUM_HEADS,
        layers=NUM_LAYERS,
        block_size=BLOCK_SIZE,
        dropout=DROPOUT,
    ).to(device)

    print(f"  Model: {trained_model.identify()}\n")
    
    # Try to load existing model
    if not load_model(trained_model):
        print(f"\n[{MODEL_ID}] No saved model found. Training new model...\n")
        trained_model = train(trained_model)
        save_model(trained_model)
    else:
        print(f"[{MODEL_ID}] Using cached model.\n")

    print(f"[{MODEL_ID}] API starting on http://127.0.0.1:{SERVER_PORT}\n")
    print("=" * 60)
    if args.desktop:
        print("  Launching native desktop window...")
    else:
        print(f"  Open your browser: http://127.0.0.1:{SERVER_PORT}")
    print("=" * 60)
    print()

    if args.desktop:
        launch_desktop_window()
    else:
        run_flask_server()

if __name__ == "__main__":
    main()
