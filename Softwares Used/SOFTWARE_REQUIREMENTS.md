# Softwares Used — CyberBiasLens Pro

Versions below are the ones verified on the audit machine (Windows 11 Pro, 6–7 Dec 2026). The full dependency lists are copied alongside this file: `backend_requirements.txt` and `frontend_package.json`.

## Software

| Software | Verified version | Purpose | Install |
|---|---|---|---|
| Python | 3.10.0 (3.10+ required) | Backend, ML, NLP | https://www.python.org/downloads/ |
| Node.js + npm | 24.17.0 (18+ required) | Frontend build/dev server | https://nodejs.org/ |
| Git | any recent | Version control | https://git-scm.com/ |
| Visual Studio Code | any recent | IDE | https://code.visualstudio.com/ |
| Google Chrome / Edge | any recent | Running the web UI | — |
| MongoDB Atlas | optional | Persistent DB (app works without it using local JSON) | — |
| Docker Desktop | optional | `docker-compose.yml` deployment | — |

## Key Python packages (installed versions)

FastAPI 0.162.5 · Uvicorn · Pydantic 2 · scikit-learn 1.7.2 · SciPy 1.15.3 · NumPy 1.26.4 · pandas 2.3.3 · SHAP 0.49.1 · PyTorch 2.13.0 (CPU) · Transformers 5.15.1 · spaCy 3.8.18 (+ `xx_ent_wiki_sm`) · joblib · httpx · python-dotenv · pymongo/motor · pytest + pytest-asyncio

## Key frontend packages

React 18.3 · React DOM · Vite 6 · @vitejs/plugin-react · Tailwind CSS 3.4 · PostCSS · Autoprefixer · lucide-react · clsx · tailwind-merge

## AI models (open-source, CPU, cached in `.model_cache/huggingface`, ≈2.4 GB)

| Model | Use |
|---|---|
| `Qwen/Qwen2.5-0.5B-Instruct` | Cyber-relevance filter, summary, auxiliary attributes |
| `Babelscape/wikineural-multilingual-ner` | Multilingual location NER |
| `nlptown/bert-base-multilingual-uncased-sentiment` | Multilingual sentiment |
| spaCy `xx_ent_wiki_sm` | NER fallback |
| Project-trained (in `models/`) | TF-IDF + Multinomial LR (attack type, industry), TF-IDF + Ridge (significance) |

## Hardware

CPU: Intel Core i5 / quad-core or better · RAM: 8 GB minimum (16 GB recommended) · Disk: ~5 GB free · GPU: **not required**

## Installation (from `Codes/cyber-media-bias/`)

```powershell
pip install -r backend/requirements.txt
python -m spacy download xx_ent_wiki_sm
npm --prefix frontend install
$env:PYTHONPATH = "."
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
npm --prefix frontend run dev -- --port 5173 --host 127.0.0.1
```
