# Contributing to Awesome Ambient AI

Thank you for contributing! This list is maintained as an **objective, strictly scoped research catalog** of **Ambient AI** systems — spanning continuous sensing, personal memory, proactive triggering, real-time foreground/background execution, wearables, anti-surveillance privacy safeguards, and honest failure modes.

## Strict Inclusion Rules

A project, product, paper, or case study **belongs here** if its primary purpose advances the **4-Stage Ambient AI Loop**:
1. **Real-Time Desktop & Full-Duplex Interfaces** — continuous live screen/audio streaming, sub-second GUI control, visual overlays, and instant human-sovereignty handoff.
2. **Background & Event-Driven Ambient Agents** — asynchronous, always-on agents triggered by events, schedules, or environment state with human-in-the-loop inboxes.
3. **Continuous Sensing, Streaming Video & Full-Duplex Audio** — always-on desktop/audio observers, streaming video understanding, and real-time voice/WebRTC pipelines.
4. **Wearable AI, Smart Glasses & Ambient Hardware** — open-source pendants, smart-glass OSes, and local-first physical environment intelligence.
5. **Proactive Intelligence & Personal Context Memory** — intervention timing ("when to speak vs stay silent"), continuous learning, and local-first personal memory foundations.
6. **Production Verticals** — real-world ambient deployments (e.g., ambient clinical scribes, bot-free local meeting intelligence).
7. **Privacy, Local-First Sovereignty & Real-Time Safeguards** — real-time safety probes, user-owned protocols, local-only inference, and anti-surveillance ("anti-1984") architectures.
8. **Foundational Research, Benchmarks & Graveyard** — landmark papers (*Calm Technology*, *The Bitter Lesson*, *OSWorld*, proactive benchmarks) and honest post-mortems of hardware shutdowns, pivots, and privacy backlashes.

## Strict Exclusion Rules

Please **do not submit**:
- Static drag-and-drop workflow orchestrators without ambient sensing or proactive reasoning (e.g., n8n, Zapier clones, generic Dify pipelines).
- Generic chat-box LLM frontends, prompt wrapper collections, or generic RAG tutorials.
- Marketing landing pages without a working repository, paper, system card, or verifiable primary source.

## How to Submit

1. Edit `data/catalog.json` (do **not** hand-edit `README.md` or `README.zh-CN.md` directly).
2. Run `python3 scripts/render_readme.py` to regenerate bilingual READMEs and the 4-stage SVG board.
3. Run `python3 -m unittest discover -s tests -v` and `python3 scripts/render_readme.py --check`.
4. Open a Pull Request with one entry (or a focused group) and a direct primary source URL.

All entries are manually reviewed by a human maintainer for neutrality, factual accuracy, and scope fit before merging.
