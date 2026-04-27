# ⚡ graphify-auto

> **One file. One command. Your entire codebase — mapped.**

No setup. No config. No headaches. Just drop `graphify_auto.py` into any project and watch your code transform into an interactive knowledge graph.

```bash
# Quick check (CI/CD)
python graphify_auto.py --depth quick
 
# Daily development (default)
python graphify_auto.py
 
# Code review
python graphify_auto.py --depth deep
 
# Architecture audit - COMPLETE ANALYSIS
python graphify_auto.py --depth full
 
# Help
python graphify_auto.py --help
```

That's it. Seriously.

---

## 🧠 What Is This?

[Graphify](https://pypi.org/project/graphifyy/) is a powerful knowledge graph engine — but getting it running takes steps most developers don't want to deal with.

**graphify-auto** removes all of that. It's a single Python file that:

- Installs graphify automatically if it's missing
- Runs the entire analysis pipeline for you
- Spits out a beautiful interactive visualization
- Cleans up after itself

Built by a developer, for developers who just want answers fast.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔄 **Auto-install** | Installs graphify if not present — no manual pip needed |
| 🗂️ **Smart detection** | Finds code, docs, and images automatically |
| 🧩 **AST extraction** | Parses functions, classes, imports, and relationships |
| 🌐 **Interactive graph** | Opens a zoomable, clickable HTML visualization |
| 🏘️ **Community detection** | Groups related components into clusters |
| 🎯 **God node analysis** | Surfaces your most critical, highly-coupled components |
| 🔗 **Surprising connections** | Finds non-obvious cross-component relationships |
| 🧹 **Auto-cleanup** | Removes temp files — only results remain |

---

## 🚀 Quickstart

### 1. Download the script

```bash
curl -O https://raw.githubusercontent.com/Suprabhat2810/graphify-auto/main/graphify_auto.py
```

Or just copy `graphify_auto.py` into your project root.

### 2. Run it

```bash
python graphify_auto.py
```

### 3. Explore

Your browser opens automatically with an interactive graph. Results are saved in `graphify-out/`.

---

## 📊 Example Output

```
======================================================================
🚀 GRAPHIFY AUTO - Knowledge Graph Generator
======================================================================

[1/7] Checking graphify installation...   ✓ graphify is already installed
[2/7] Detecting project files...          ✓ Found 87 files (~78,838 words)
[3/7] Extracting code structure (AST)...  ✓ Extracted 207 nodes, 515 edges
[4/7] Building knowledge graph...         ✓ Graph built: 207 nodes, 187 edges
[5/7] Detecting communities...            ✓ Found 59 communities
[6/7] Analyzing graph structure...        ✓ Analysis complete
[7/7] Generating outputs...               ✓ graph.html, GRAPH_REPORT.md, graph.json

======================================================================
📊 KEY FINDINGS
======================================================================

🎯 God Nodes (Most Connected):
  1. RedisClient        (22 connections)
  2. GraphifyAuto       (16 connections)
  3. Error()            ( 5 connections)

🔗 Surprising Connections:
  • errorHandler()  ↔  Error()
  • loadEventData() ↔  Error()
  • authenticate()  ↔  createError()

💡 Suggested Questions:
  • Why does RedisClient bridge GraphifyAuto to AttendanceForm.tsx?
  • Why does generateFingerprint() sit between two unrelated communities?
```

---

## 📁 Output Files

Everything lands in `graphify-out/`:

```
graphify-out/
├── graph.html          ← Interactive visualization (open in browser)
├── GRAPH_REPORT.md     ← Full analysis with insights & questions
└── graph.json          ← Raw graph data for custom use
```

### `graph.html`
Zoomable, clickable force-directed graph. See communities in color, hover nodes for details, trace connections visually.

### `GRAPH_REPORT.md`
Written analysis covering architecture, bottlenecks, surprising links, and auto-generated questions to guide refactoring or onboarding.

### `graph.json`
Raw data — use it with the graphify CLI or your own tooling.

---

## 🔍 What Gets Analyzed

**Code files** — `.py` `.ts` `.tsx` `.js` `.jsx` `.java` `.go` `.rs` and more  
**Documentation** — `.md` `.txt` `.html`  
**Images** — `.png` `.jpg` `.svg` (for structural context)

**Automatically ignored** — `node_modules/`, `.git/`, `dist/`, `build/`, and anything in `.gitignore` or `.graphifyignore`

---

## 💡 Advanced: Query Your Graph

After generation, you can ask questions about your codebase:

```bash
# Ask anything about your code
python -m graphify query "How does authentication work?"

# Trace a path between two components
python -m graphify path "RedisClient" "QRService"

# Deep-dive a specific function
python -m graphify explain "generateFingerprint"
```

---

## 🛠️ Troubleshooting

**`graphify installation failed`**
```bash
pip install graphifyy
```

**`No files found`**  
Make sure you're running from the project root directory.

**`Graph is empty`**  
Your code files might all be gitignored, or the project may not have supported file types.

**Browser doesn't open**  
Manually open `graphify-out/graph.html` in any browser.

---

## 📋 Requirements

- Python 3.8+
- Internet connection (first run only, to install graphify)

---

## 🌟 Why graphify-auto?

Graphify is powerful. But its setup assumes you already know what you're doing.

This script was built out of frustration — I wanted to drop one file into a project, run one command, and get answers. No reading docs. No figuring out which pipeline step to call first.

Now you can do the same.

---

## 🤝 Contributing

PRs welcome. Keep it simple — the whole point is one file, zero friction.

1. Fork the repo
2. Make your changes to `graphify_auto.py`
3. Test on at least one real project
4. Open a PR with what you changed and why

---

## 📄 License

MIT — use it, share it, build on it.

---

<div align="center">

**Made with ❤️ by [Suprabhat2810](https://github.com/Suprabhat2810)**

*If this saved you time, drop a ⭐ — it helps others find it.*

</div>
