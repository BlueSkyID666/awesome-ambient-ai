<p align="center">
  <a href="https://github.com/rawmemory/awesome-ambient-ai">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/awesome-ambient-ai-banner-dark.png" />
      <source media="(prefers-color-scheme: light)" srcset="assets/awesome-ambient-ai-banner-light.png" />
      <img src="assets/awesome-ambient-ai-banner.png" alt="Awesome Ambient AI — 4-Stage Curated Catalog" width="100%" />
    </picture>
  </a>
</p>

<h1 align="center">Awesome Ambient AI</h1>

<p align="center">
  <a href="https://awesome.re"><img src="https://awesome.re/badge.svg" alt="Awesome" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-CC0_1.0-lightgrey.svg" alt="License: CC0-1.0" /></a>
  <img src="https://img.shields.io/badge/Reviewed_Entries-66-10b981.svg" alt="Reviewed Entries" />
  <img src="https://img.shields.io/badge/Updated-2026--12--15-1f2937.svg" alt="Last Updated" />
</p>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> · <a href="https://github.com/rawmemory/awesome-personal-context">Sister Repo: Personal Context</a> · <a href="data/catalog.json">Catalog JSON</a> · <a href="https://github.com/rawmemory/awesome-ambient-ai/issues/new?template=submit_entry.yml">Submit Entry</a> · <a href="CONTRIBUTING.md">Contributing</a>
</p>

A strictly curated, human-reviewed catalog of **Ambient AI** — intelligence that moves out of the chat box and lives calmly in your screen, audio, and physical environment across the **4-Stage Ambient Loop (`01 Sense → 02 Remember → 03 Anticipate → 04 Act`)**, including anti-surveillance privacy safeguards and honest post-mortems.

> **Transparency & Sister Catalog Note**: Maintained as an open, neutral research catalog by the [Raw Memory](https://rawmemory.app) team alongside our memory-focused sister list [`awesome-personal-context`](https://github.com/rawmemory/awesome-personal-context). Every entry is manually verified before publication; Raw Memory itself is listed under the exact same objective criteria.

---

## 4-Stage Ambient Loop Landscape

![Ambient AI 4-Stage Closed-Loop Board](assets/ambient-loop-board.svg)

| Stage | Systems Covered | Focus |
| :--- | ---: | :--- |
| **`01` · Sense Environment** | 56 | Continuously observe screen video, ambient audio, wearables, meetings, and OS/event streams. |
| **`02` · Retain Context** | 33 | Persist personal context, continuous learning, and privacy-bounded vaults across sessions and models. |
| **`03` · Anticipate & Trigger** | 32 | Judge when to intervene vs. stay calm via event triggers, proactive timing models, and approval inboxes. |
| **`04` · Act & Co-Exist** | 34 | Execute via full-duplex foreground GUI/overlays or quiet 24/7 background runs with instant human takeover. |

> In the tables below, the **Loop** column shows which stages each entry covers: `01` Sense · `02` Remember · `03` Anticipate · `04` Act.

---

## Strict Scope & Exclusion Policy

Real **Ambient AI** is neither a chat box you manually prompt nor a static trigger-action flowchart. This catalog enforces a clear boundary:

- **Included**: Full-duplex real-time desktop interfaces (e.g., Skydive, OpenSkydive, ego-lite), background event-driven ambient agents & human-in-the-loop inboxes, 24/7 screen/audio streaming & WebRTC multimodal stacks, wearable & smart-glasses hardware, proactive intervention timing & personal memory foundations, proven verticals (clinical scribes, bot-free meetings), real-time safety probes & local-first anti-1984 privacy safeguards, foundational papers (*Calm Technology*, *The Bitter Lesson*), and documented hardware/privacy graveyards.
- **Excluded**: Static workflow orchestrators without ambient sensing (e.g., n8n, Dify), generic chat UIs (e.g., Open WebUI), generic RAG tutorials, and marketing pages without primary sources.

---

## Contents

- [Real-Time Desktop & Full-Duplex Interfaces](#real-time-desktop-full-duplex-interfaces) (8)
- [Background & Event-Driven Ambient Agents](#background-event-driven-ambient-agents) (6)
- [Continuous Sensing, Streaming Video & Full-Duplex Audio](#continuous-sensing-streaming-video-full-duplex-audio) (13)
- [Wearable AI, Smart Glasses & Ambient Hardware](#wearable-ai-smart-glasses-ambient-hardware) (4)
- [Proactive Intelligence & Personal Context Memory](#proactive-intelligence-personal-context-memory) (11)
- [Production Verticals (Clinical Scribes & Bot-Free Meetings)](#production-verticals-clinical-scribes-bot-free-meetings) (6)
- [Privacy, Local-First Sovereignty & Real-Time Safeguards](#privacy-local-first-sovereignty-real-time-safeguards) (3)
- [Foundational Research, Surveys & Benchmarks](#foundational-research-surveys-benchmarks) (9)
- [Graveyard, Pivots & Privacy Backlash](#graveyard-pivots-privacy-backlash) (6)

---

## Recently Reviewed Highlights

- **[Orkas](https://github.com/Orkas-AI/Orkas)** · [Guide](https://orkas.ai/docs/#automation) (6,632★ · `02` `03` `04`) — macOS and Windows desktop workspace with user-configured schedules that run agent tasks on an assigned device, reusing…
- **[Home Assistant](https://github.com/home-assistant/core)** · [Site](https://www.home-assistant.io) (92,876★ · `01` `03` `04`) — Open-source local-first home automation OS integrating thousands of physical sensors, local Assist voice pipelines, and…
- **[Hindsight](https://github.com/hindsightai/hindsight)** · [Site](https://hindsight.ai/oss) (73,495★ · `02` `03`) — Self-learning open-source agent memory engine designed so agents continuously retain user preferences and improve acros…
- **[Cua](https://github.com/trycua/cua)** · [Site](https://cua.ai) (35,852★ · `01` `04`) — Open-source infrastructure for Computer-Use Agents: lightweight macOS/Linux VM sandboxes, cross-OS drivers, and evaluat…
- **[Meetily](https://github.com/Zackriya-Solutions/meetily)** · [Site](https://meetily.ai) (33,508★ · `01` `02`) — Privacy-first open-source AI meeting assistant for macOS, Windows, and Linux capturing system/mic audio locally without…
- **[ego (lite)](https://github.com/citrolabs/ego-lite)** · [Site](https://lite.ego.app) (28,002★ · `01` `04`) — Agent-native Chromium browser built for seamless two-way human + AI co-presence, letting external agents (Codex, Claude…

---

## Real-Time Desktop & Full-Duplex Interfaces

*Always-watching, low-latency desktop and browser co-presence: live screen video streaming, voice barge-in, visual overlays, and instant human takeover.*

| Project | Signal | Loop | Local-First | Modality / Runtime | Status | Summary & Objective Note |
| :--- | ---: | :---: | :---: | :--- | :---: | :--- |
| **[Cua](https://github.com/trycua/cua)** · [Site](https://cua.ai) | 35,852★ | `01` `04` | Yes | Cross-OS GUI · Apple Virtualization / Sandboxes · Local VMs | Active | Open-source infrastructure for Computer-Use Agents: lightweight macOS/Linux VM sandboxes, cross-OS drivers, and evaluation harnesses. **Note**: Most widely adopted open-source sandbox & driver foundation (35k★ MIT) for isolating high-speed computer-use agents from your host machine. |
| **[ego (lite)](https://github.com/citrolabs/ego-lite)** · [Site](https://lite.ego.app) | 28,002★ | `01` `04` | Yes | Browser Spaces · Shared Auth · Live Cursor · Local Chromium Profile | Active | Agent-native Chromium browser built for seamless two-way human + AI co-presence, letting external agents (Codex, Claude Code, etc.) share logged-in Spaces without stealing user focus. **Note**: Embodies ergonomic human-agent handoff: instead of shipping yet another bundled agent, provides a calm, zero-config browser substrate where humans and agents pass control back and forth effortlessly. |
| **[Agent S](https://github.com/simular-ai/Agent-S)** · [Site](https://www.simular.ai) | 13,191★ | `01` `02` `04` | Hybrid | macOS / Windows / Linux GUI · Episodic Experience Store | Active | Open-source computer-use agent framework pairing multimodal GUI grounding with experience-augmented episodic memory. **Note**: Demonstrates how pairing GUI action loops with continual episodic memory measurably boosts multi-step OSWorld reliability. |
| **[UFO³ (Microsoft)](https://github.com/microsoft/UFO)** · [Site](https://microsoft.github.io/UFO/) | 10,242★ | `01` `03` `04` | Hybrid | Windows UIA + Vision · Cross-App · Local Execution | Active | UI-focused multi-agent framework for cross-application OS automation, evolving from Windows UIA control to a broader cross-device agent galaxy. **Note**: Strongest open-source Windows-side counterpart exploring OS accessibility trees + visual grounding together. |
| **[Opensky](https://github.com/saadkamal/opensky)** · [Site](https://saadkamal.github.io/opensky/) | 342★ | `01` `04` | Hybrid | Cross-OS Desktop · Voice + Text · Local Client + BYOK API | Active | Experimental cross-platform (macOS, Windows, Linux) open-source alternative to OpenAI Skydive for voice and text desktop control. **Note**: Fastest-growing open-source community reaction to Skydive, exposing the practical latency gap between modular STT+VLM stacks and native streaming models. |
| **[OpenSkydive](https://github.com/nafisfaysal/OpenSkydive)** | 19★ | `01` `04` | Hybrid | macOS 14+ Native Swift · Overlay + Voice · Local App + BYOK | Active | Native Swift macOS 14+ voice-and-text computer-use agent inspired by Skydive, with a floating Canopy overlay and tiered Guide / Review / Assist modes. **Note**: Clean open-source reference for macOS ScreenCaptureKit + Accessibility + click-through visual annotations with double-Escape kill switch. |
| **[omarchy-ambient-agent](https://github.com/fjalvarezdd/omarchy-ambient-agent)** | 5★ | `04` | Yes | Linux Desktop Peripheral Glow · Local Daemon | Active | Peripheral screen-edge glow indicator for Linux/Omarchy desktops that subtly reflects what background AI agents are doing. **Note**: Pure Calm Technology UI pattern: conveys live background agent status through peripheral vision instead of noisy notifications. |
| **[OpenAI Skydive](https://openai.com/index/meet-skydive/)** · [System Card](https://deploymentsafety.openai.com/gpt-6-1-terra) | 17x–26x · Launch 2026-12-14 | `01` `04` | Cloud | macOS Screen Video + Live Voice + Overlays · No raw A/V retention (safety-flagged text logs) | Active | Real-time audio-visual computer-use interface in ChatGPT for macOS powered by GPT-6.1 Terra: streams live H.264 desktop video (ScreenCaptureKit + LiveKit WebRTC) and raw audio tokens for 17x–26x faster control, on-screen overlays, and instant mouse/Esc takeover. **Note**: Watershed shift from turn-based screenshot loops (~11 min on OSWorld 2.1) to full-duplex streaming (~2 min, up to 300+ clicks/min); highlights both the magic of foreground co-presence and the compute/privacy cost of continuous cloud screen streaming. |

## Background & Event-Driven Ambient Agents

*Always-on background agents triggered by emails, webhooks, schedules, or OS state — acting quietly in the background and surfacing only via human-in-the-loop inboxes.*

| Project | Signal | Loop | Local-First | Modality / Runtime | Status | Summary & Objective Note |
| :--- | ---: | :---: | :---: | :--- | :---: | :--- |
| **[Orkas](https://github.com/Orkas-AI/Orkas)** · [Guide](https://orkas.ai/docs/#automation) | 6,632★ | `02` `03` `04` | Hybrid | Local Schedule · Desktop Background Runtime · To-do Review · Local Projects · Optional Cloud Sync | Active | macOS and Windows desktop workspace with user-configured schedules that run agent tasks on an assigned device, reusing project files, rules, and memory. **Note**: Work continues with the window closed while the app is running. Quitting stops scheduled runs, and supported to-do workflows can leave completed work awaiting human confirmation. |
| **[Agent Inbox (LangChain)](https://github.com/langchain-ai/agent-inbox)** · [Site](https://dev.agentinbox.ai) | 1,094★ | `03` `04` | Hybrid | Async Interrupt Queue · Web Inbox · LangGraph State | Archived | Reference human-in-the-loop inbox UX for reviewing, editing, approving, or ignoring actions proposed by asynchronous ambient background agents. **Note**: Established the canonical 'Ambient Agent + Agent Inbox' UX pattern: let agents run quietly on events and escalate only high-leverage decisions to humans (now archived as concept merged into LangSmith/LangGraph). |
| **[ambient-agent-101 (LangGraph)](https://github.com/langchain-ai/ambient-agent-101)** | 35★ | `02` `03` `04` | Hybrid | Email Events · Triage + Interrupts · LangGraph Store | Active | Official hands-on blueprint for building an event-driven ambient email agent with triage, long-term preference memory, and human-in-the-loop interrupts. **Note**: Clearest minimal reference code demonstrating how background ambient agents differ structurally from synchronous chatbots. |
| **[AWS Sample Ambient Agent](https://github.com/aws-samples/sample-ambient-agent)** · [AgentCore Sample](https://github.com/aws-samples/sample-ambient-agents-on-agentcore) | 17★ | `03` `04` | Cloud | EventBridge / Webhooks · Cloud Runtime · AWS Managed | Active | AWS serverless reference architectures for event-driven, always-on ambient agents running on cloud event buses and Bedrock AgentCore. **Note**: Shows how hyperscalers operationalize ambient agents around cloud event triggers rather than chat sessions. |
| **[Ambient (Video Research Agent)](https://github.com/ambient-intelligence-hq/ambient)** · [Site](https://www.goambient.ai/) | 8★ | `01` `03` | Hybrid | Long-Form Video Streams · Video Index | Active | Open-source long-form video understanding and research agent designed to inspect and reason over continuous ambient footage step by step. **Note**: Explores recursive reasoning over long ambient video streams rather than naive single-frame captioning. |
| **[OpenAI Dots & GPT-6.3 Astra](https://openai.com/index/bringing-dots-to-more-people-in-chatgpt/)** · [GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/) | Launch 2026-12-11 | `01` `02` `03` `04` | Cloud | Cloud Sandbox · Dotmail · Persistent Mode · Managed Cloud State | Active | OpenAI's persistent autonomous background agents ('Dots', with cloud sandboxes and Dotmail) powered by GPT-6.3 Astra's native audio/video understanding and multi-hour persistent execution. **Note**: The background half of OpenAI's personal agent architecture — naturally poised to converge with foreground Skydive into a unified always-on OS-level assistant. |

## Continuous Sensing, Streaming Video & Full-Duplex Audio

*24/7 desktop/audio capture pipelines, real-time WebRTC multimodal transports, streaming video understanding, and native full-duplex spoken dialogue engines.*

| Project | Signal | Loop | Local-First | Modality / Runtime | Status | Summary & Objective Note |
| :--- | ---: | :---: | :---: | :--- | :---: | :--- |
| **[Screenpipe](https://github.com/screenpipe/screenpipe)** · [Site](https://screenpipe.com) | 22,780★ | `01` `02` `03` | Yes | 24/7 Screen OCR + Mic/System Audio · Local SQLite | Pivoted | 24/7 local screen and audio recorder backed by local SQLite; pivoted in YC S26 toward discovering recurring workflows worth handing off to agents. **Note**: Most widely starred open-source local screen/audio sensing daemon (22k★) — and a live case study showing sensing must connect directly to proactive workflow execution. |
| **[ActivityWatch](https://github.com/ActivityWatch/activitywatch)** · [Site](https://activitywatch.net/) | 20,083★ | `01` `02` | Yes | Active Window · App Focus · AFK · Local SQLite | Active | Cross-platform, privacy-first, open-source automated desktop activity and active-window focus tracker. **Note**: Ultra-lightweight, battle-tested local OS telemetry layer for knowing what app/window the user is focused on without heavy video recording. |
| **[Pipecat](https://github.com/pipecat-ai/pipecat)** · [Site](https://pipecat.ai) | 17,819★ | `01` `04` | Hybrid | WebRTC · Streaming Voice + Video · Streaming Pipeline | Active | Open-source Python framework for building real-time voice, video, and multimodal conversational pipelines with barge-in and WebRTC transport. **Note**: Go-to open-source streaming pipeline for prototyping real-time audio-visual ambient assistants. |
| **[LiveKit Agents](https://github.com/livekit/agents)** · [Docs](https://docs.livekit.io/agents) | 15,597★ | `01` `04` | Hybrid | WebRTC SFU · Low-Latency A/V · Self-Hostable SFU | Active | Open-source real-time voice and video agent framework built atop LiveKit's WebRTC SFU infrastructure. **Note**: Directly relevant to Skydive's transport architecture (ChatGPT macOS bundles LiveKitWebRTC.framework for live H.264 desktop video + audio). |
| **[Moshi (Kyutai)](https://github.com/kyutai-labs/moshi)** | 11,681★ | `01` `04` | Yes | Full-Duplex Native Audio Tokens · On-Device / Local GPU | Active | Open-weights speech-text foundation model and native full-duplex spoken dialogue framework with sub-200ms latency and natural interruption handling. **Note**: Proved open-weights models can listen and speak simultaneously in full duplex without an intermediate ASR bottleneck. |
| **[Windrecorder](https://github.com/yuka-friends/Windrecorder)** | 3,989★ | `01` `02` | Yes | Compressed Screen Video + OCR · Local Video + DB | Active | Compact local screen video memory rewind app with OCR, visual search, and activity analytics — an open local alternative to Windows Recall. **Note**: Shows how aggressive local video compression makes continuous desktop sensing feasible on consumer disks. |
| **[OpenAI Realtime Console](https://github.com/openai/openai-realtime-console)** | 3,619★ | `01` `04` | Cloud | WebRTC / Realtime Audio + Tools · Stateless Client | Active | Reference WebRTC/WebSocket console for building and debugging low-latency real-time audio and tool-calling sessions with OpenAI Realtime API. **Note**: Clean developer reference for inspecting the streaming session primitives behind full-duplex voice-and-action interfaces. |
| **[OpenRecall](https://github.com/openrecall/openrecall)** | 2,986★ | `01` `02` | Yes | Desktop Screenshots + Local Embeddings · Local DB | Slowing | Fully open-source, privacy-first local desktop screenshot and semantic search alternative to Microsoft Windows Recall. **Note**: Born directly out of the 2024 Windows Recall privacy backlash; preserves full local ownership of screen history. |
| **[Gemini Live API Web Console](https://github.com/google-gemini/live-api-web-console)** · [Docs](https://ai.google.dev/api/live) | 2,584★ | `01` `04` | Cloud | Live Screen/Camera + Audio Stream · WebSocket Stream | Active | Official starter console for bidirectional live screen-share, webcam, audio streaming, and tool calling over Gemini Multimodal Live API. **Note**: Pioneered accessible developer-facing bidirectional screen + voice streaming for building custom ambient web copilots. |
| **[Awesome Streaming Video Understanding](https://github.com/sotayang/Awesome-Streaming-Video-Understanding)** | 512★ | `01` | — | Online Video · KV-Cache Research · Curated Index | Active | Comprehensive research index of papers, code, and benchmarks for online/streaming video understanding and always-on real-time video AI. **Note**: Best deep-dive reading list for the KV-cache compression and online visual-token algorithms required by continuous screen/camera AI. |
| **[Awesome Full-Duplex SDM](https://github.com/Ruiqi-Yan/Awesome-Full-Duplex-SDM)** | 330★ | `01` `04` | — | Full-Duplex Speech Models · Curated Index | Active | Curated tracker of full-duplex spoken dialogue models, streaming voice architectures, and interruption benchmarks. **Note**: Essential companion list for understanding how models listen, interrupt, and respond simultaneously like a phone call rather than a walkie-talkie. |
| **[ScreenMind](https://github.com/ayushh0110/ScreenMind)** · [Site](https://screenmind.space/) | 251★ | `01` `02` | Yes | Local Screen Vision · On-Device VLM · Local Device | Active | 100% local, private screen memory that captures and analyzes screen history on-device using local vision models (e.g., Gemma 4). **Note**: Demonstrates that modern small on-device VLMs can now run continuous visual memory with zero cloud upload. |
| **[Awesome Streaming Agents](https://github.com/lg-li/awesome-streaming-agents)** | 10★ | `01` `03` `04` | — | Unbounded Streams · VLM/VLA · Curated Index | Active | Curated list of streaming LLM/VLM/VLA agents that process unbounded real-time inputs with proactive timing. **Note**: Directly tracks the emerging architectural shift from finite-prompt agents to unbounded streaming-input agents. |

## Wearable AI, Smart Glasses & Ambient Hardware

*Always-on physical form factors — open-source pendants, smart-glasses operating systems, watch companions, and local-first smart home sensing.*

| Project | Signal | Loop | Local-First | Modality / Runtime | Status | Summary & Objective Note |
| :--- | ---: | :---: | :---: | :--- | :---: | :--- |
| **[Home Assistant](https://github.com/home-assistant/core)** · [Site](https://www.home-assistant.io) | 92,876★ | `01` `03` `04` | Yes | Physical Sensors · Local Voice · Home Actuators · Self-Hosted Local Hub | Active | Open-source local-first home automation OS integrating thousands of physical sensors, local Assist voice pipelines, and LLM-driven ambient automations. **Note**: Gold standard for physical-space Ambient Intelligence: proves ambient sensing + actuation works best when local control and privacy come first. |
| **[Omi (Based Hardware)](https://github.com/BasedHardware/omi)** · [Site](https://omi.me) | 14,183★ | `01` `02` `03` | Hybrid | BLE Wearable Mic + Desktop Screen · Mobile / Self-Hostable | Active | Leading open-source wearable AI necklace and desktop companion that listens to offline conversations, sees your screen, and proactively suggests actions. **Note**: Open-source survivor of the first wearable AI wave (14k★ MIT): open firmware & self-hostable backend avoid the 'bricked by cloud shutdown' fate of Humane. |
| **[OpenGlass](https://github.com/BasedHardware/OpenGlass)** · [Site](https://openglass.ai) | 4,265★ | `01` `02` | Hybrid | Egocentric POV Camera + Audio · ESP32 + Mobile App | Active | Open-source $25 hardware attachment and firmware turning any pair of eyeglasses into first-person AI smart glasses with continuous vision & memory. **Note**: Lowers the barrier to experimenting with egocentric (first-person POV) always-on ambient vision. |
| **[MentraOS](https://github.com/Mentra-Community/MentraOS)** · [Site](https://Mentraglass.com) | 2,492★ | `01` `03` `04` | Hybrid | Smart Glasses HUD · Live Captions + Vision · Companion OS | Active | Open-source smart glasses operating system supporting live captions, POV streaming, proactive AI overlays, and third-party ambient apps. **Note**: Smart glasses with HUD overlays are the physical-world equivalent of Skydive's screen overlay — MentraOS is the most active open OS layer for them. |

## Proactive Intelligence & Personal Context Memory

*Deciding when to speak vs. stay calm, continuous learning across sessions, and local-first personal memory layers that eliminate the daily context tax.*

| Project | Signal | Loop | Local-First | Modality / Runtime | Status | Summary & Objective Note |
| :--- | ---: | :---: | :---: | :--- | :---: | :--- |
| **[Hindsight](https://github.com/hindsightai/hindsight)** · [Site](https://hindsight.ai/oss) | 73,495★ | `02` `03` | Hybrid | Cross-Session Continual Memory · Memory Store | Active | Self-learning open-source agent memory engine designed so agents continuously retain user preferences and improve across interactions. **Note**: Targets the 'continual learning' gap that turns fast real-time agents from amnesiac interns into true autopilot collaborators. |
| **[EverOS](https://github.com/EverMind-AI/EverOS)** · [Site](https://evermind.ai/everos) | 14,087★ | `01` `02` `03` `04` | Yes | Cross-Agent · Markdown-Native · Local Markdown | Active | Local-first, Markdown-native, user-owned portable memory layer that self-evolves across apps, tools, and AI agents. **Note**: Strong Apache-2.0 benchmark for portable user-owned memory decoupled from any single frontier model vendor. |
| **[Promnesia](https://github.com/karlicoss/promnesia)** · [Site](https://beepb00p.xyz/promnesia.html) | 1,920★ | `01` `02` `03` | Yes | Browser Sidebar Overlay · Local History · Local SQLite | Active | Zero-prompt browser overlay that quietly surfaces where you previously read, noted, or discussed the exact URL or topic you are currently viewing. **Note**: Timeless blueprint for Calm Ambient Consumption: zero chat box, zero prompting, purely in-situ context resurfacing. |
| **[Awesome AI Companion](https://github.com/DasterProkio/awesome-ai-companion)** · [Site](https://lutopia.app/companion/) | 1,387★ | `02` `03` | Hybrid | Desktop Companions · Proactive Chat · Curated Index | Active | Curated directory of open-source desktop pets, AI companions with long-term memory, and proactive chat systems that initiate conversations autonomously. **Note**: Highlights the 'process-is-the-value' companion branch of Ambient AI where foreground presence and emotional continuity are the product. |
| **[ProactiveAgent (THUNLP)](https://github.com/thunlp/ProactiveAgent)** | 702★ | `01` `03` | Hybrid | Activity Stream · Proactive Prediction · Research Code + Bench | Active | Open-source LLM agent and ProactiveBench suite trained to monitor ongoing user activity and anticipate helpful tasks without being explicitly asked. **Note**: Pioneering open dataset and reward model for evaluating false-alarm vs. missed-opportunity trade-offs in proactive assistance. |
| **[Awesome Always-On Personal Intelligence](https://github.com/Always-On-Intelligence/awesome-always-on-personal-intelligence)** · [Survey Site](https://always-on-intelligence.github.io/) | 241★ | `01` `02` `03` `04` | — | Papers · Benchmarks · Products · Curated Index | Active | Academic reading list accompanying the 'Always-On Personal Intelligence' survey, organizing papers, benchmarks, and products by Sensing, Memory, and Action. **Note**: Strongest research-oriented sister taxonomy covering wearables, home robots, self-evolving agents, and proactive memory. |
| **[Awesome Proactive AI](https://github.com/LowEntropyAI/awesome-proactive-ai)** · [Site](https://lowentropyai.github.io/awesome-proactive-ai/) | 86★ | `01` `03` | — | Proactive & Streaming Assistants · Curated Index | Active | Curated collection of proactive AI agents and assistants spanning personal agents, streaming multimodal interaction, and domain-specific assistance. **Note**: Clean companion tracker laser-focused on the shift from reactive prompting to proactive intervention. |
| **[ProactiveAgent SDK](https://github.com/leomariga/ProactiveAgent)** · [Docs](https://leomariga.github.io/ProactiveAgent/) | 53★ | `03` | Yes | Wake-Up Timing · Decision Engine · Python Library | Active | Lightweight Python SDK converting reactive LLM agents into proactive ones using intelligent timing, context-aware wake-up patterns, and multi-factor gating. **Note**: Practical library specifically solving the 'when should an ambient agent wake up without spamming the user?' engineering problem. |
| **[Proactive Agents Map](https://github.com/tao-hpu/awesome-proactive-agents)** | 11★ | `01` `02` `03` | — | Intervention Timing Taxonomy · Curated Index | Active | Field map organized around the central question of Ambient AI: 'When should an always-on agent intervene?' — spanning signals, decision, memory, and evaluation. **Note**: Sharpest conceptual framing of intervention gating as a first-class systems problem. |
| **[Raw Memory](https://github.com/rawmemory/raw-memory)** · [Site](https://rawmemory.app) | 2★ | `01` `02` `03` | Yes | Voice / Clips / Calendar / GitHub / Obsidian · MCP · Local SQLite + Encrypted Vault | Active | Local-first personal raw-data & memory engine (SQLite + Markdown + MCP + Touch ID encrypted Vault) separating immutable raw evidence from privacy-redacted memory consumed by any agent. **Note**: Maintainer project (listed under identical objective criteria): preserves raw local evidence & Touch ID secret boundaries so ambient sensing does not force cloud lock-in or surveillance. |
| **[Awesome Personal Context (Sister Catalog)](https://github.com/rawmemory/awesome-personal-context)** · [Raw Memory](https://rawmemory.app) | 1★ | `01` `02` | — | 75+ Reviewed Memory & Context Systems · Structured JSON + Bilingual README | Active | Dedicated sister research catalog indexing 75+ strictly reviewed pure Personal Context systems across Collect → Distill → Consume → Update. **Note**: Deep-dive companion for Pillar 02 (Retain Context): keeps this Ambient AI catalog focused on the full sensing-trigger-action loop without drowning in pure memory databases. |

## Production Verticals (Clinical Scribes & Bot-Free Meetings)

*Proven real-world ambient products already generating high daily utility: bot-free local meeting listeners and ambient clinical documentation.*

| Project | Signal | Loop | Local-First | Modality / Runtime | Status | Summary & Objective Note |
| :--- | ---: | :---: | :---: | :--- | :---: | :--- |
| **[Meetily](https://github.com/Zackriya-Solutions/meetily)** · [Site](https://meetily.ai) | 33,508★ | `01` `02` | Yes | System + Mic Audio · Cross-OS · Local Device | Active | Privacy-first open-source AI meeting assistant for macOS, Windows, and Linux capturing system/mic audio locally without joining calls as a visible bot. **Note**: 33k★ proof that zero-friction, bot-free local listening is one of the highest-retention ambient workflows today. |
| **[Anarlog (ex-Hyprnote)](https://github.com/fastrepl/anarlog)** · [Site](https://anarlog.so) | 10,157★ | `01` `02` | Yes | Bot-Free Meetings + Human Notes · Local SQLite | Active | Open-source, local-first AI notepad for private meetings — bot-free capture, local SQLite storage, BYOK, and no vendor lock-in. **Note**: Combines human rough notes with silent local audio capture (Granola-style), keeping sensitive conversations strictly on-device. |
| **[note67](https://github.com/ZapYap-com/note67)** · [Site](https://note67.com) | 230★ | `01` `02` | Yes | Local Audio + On-Device Whisper · Local Device | Active | Private local meeting notes assistant that captures audio, transcribes on-device with Whisper, and generates structured summaries locally. **Note**: Clean AGPL-3.0 local-first meeting listener demonstrating rising developer demand for zero-cloud audio intelligence. |
| **[NVIDIA Ambient Healthcare](https://github.com/NVIDIA-AI-Blueprints/ambient-healthcare-agents)** | 52★ | `01` `03` `04` | Hybrid | Clinical Audio · EHR Drafting · Self-Hostable Enterprise | Active | Open enterprise blueprint for ambient clinical listening, automated clinical note drafting, and patient/provider workflow support. **Note**: Healthcare is the first vertical where ambient audio sensing became a default clinical standard rather than a novelty. |
| **[Abridge & Nabla (Ambient Clinical Scribes)](https://www.abridge.com/)** · [Nabla](https://www.nabla.com/) | Clinical Benchmark | `01` `04` | Cloud | Exam-Room Audio → EHR Notes · HIPAA Cloud | Active | Category-defining ambient clinical intelligence platforms silently listening to doctor-patient visits and generating verifiable, EHR-ready medical documentation. **Note**: Strongest commercial proof of Ambient AI ROI: removes hours of daily screen-typing by turning natural human conversation directly into structured records. |
| **[Granola (Desktop + Apple Watch)](https://www.granola.ai/blog/granola-for-apple-watch)** · [HN](https://news.ycombinator.com/item?id=49089026) | Commercial Benchmark | `01` `02` | Hybrid | macOS Audio + Apple Watch Offline · Local Audio + Cloud Notes | Active | Botless ambient meeting notepad blending sparse user bullet points with local audio capture, expanded to offline Apple Watch voice capture. **Note**: Proves a golden Ambient AI UX rule: fusing lightweight human intent (your rough bullets) with silent background audio beats raw transcript dumps. |

## Privacy, Local-First Sovereignty & Real-Time Safeguards

*Preventing Ambient AI from becoming 1984: real-time activation probes, zero-retention guarantees, user-held context protocols, and fully offline stacks.*

| Source / Case | Signal / Date | Loop | Type | Status | Core Finding & Takeaway |
| :--- | ---: | :---: | :---: | :---: | :--- |
| **[Awesome Private AI](https://github.com/tdi/awesome-private-ai)** | 205★ | `01` `02` | Github | Active | Curated directory of tools, local runtimes, and self-hosted stacks for running personal AI completely offline with zero external telemetry. **Takeaway**: Essential anti-1984 toolkit for builders who want always-on sensing and local memory to stay strictly inside the user's hardware perimeter. |
| **[GPT-6.1 Terra / Skydive Real-Time Safety Stack](https://deploymentsafety.openai.com/gpt-6-1-terra)** · [Model Overview](https://openai.com/index/introducing-gpt-6-1-terra/) | System Card · 2026-12 | `01` `04` | Spec | Active | System Card detailing Skydive's two-stage synchronous safety architecture: internal activation probes monitor hidden states in real time and escalate suspicious steps to a fast safety reasoning monitor before execution. **Takeaway**: At 300 clicks/min, post-hoc moderation is too slow; real-time activation probes + mandatory confirmation pauses + 99.99% instruction hierarchy robustness set the new baseline for high-speed ambient control. |
| **[Human Context Protocol (HCP)](https://arxiv.org/abs/2502.08177)** · [Spec Site](https://humancontextprotocol.com/) | arXiv:2502.08177 | `02` `03` | Spec | Paper | User-centric open protocol (Stanford Digital Economy Lab, MIT, Oxford, MSR) for portable, scoped, revocable personal context shared with AI agents only on explicit consent. **Takeaway**: Core architectural blueprint for keeping Ambient AI user-owned instead of trapped inside surveillance silos. |

## Foundational Research, Surveys & Benchmarks

*Landmark essays, peer-reviewed papers, and real-world benchmarks defining calm technology, proactive timing, continuous lifelogs, and OS-level computer use.*

| Source / Case | Signal / Date | Loop | Type | Status | Core Finding & Takeaway |
| :--- | ---: | :---: | :---: | :---: | :--- |
| **[OSWorld (Benchmark Suite)](https://github.com/xlang-ai/OSWorld)** · [Leaderboard](https://os-world.github.io) | 3,303★ | `01` `04` | Github | Active | Real-computer multimodal agent benchmark evaluating open-ended multi-app desktop tasks; OSWorld 2.1 served as OpenAI's headline latency/accuracy test for Skydive (11 min → 2 min). **Takeaway**: De facto yardstick for measuring whether real-time desktop agents actually finish messy multi-app work reliably. |
| **[PIPA: Profile-Inferred Personalization Adaptation for Proactive Agent](https://arxiv.org/abs/2612.08826)** | arXiv:2612.08826 · 2026-12-09 | `02` `03` | Paper | Paper | Studies how proactive agents should adapt intervention timing and style based on inferred personal profiles rather than one-size-fits-all triggers. **Takeaway**: Directly tackles the core annoyance of naive Ambient AI: interrupting the wrong user at the wrong moment. |
| **[LifeTrail: Multimodal Memory & Proactive Assistance over Life Traces](https://arxiv.org/abs/2612.09085)** | arXiv:2612.09085 · 2026-12-09 | `01` `02` `03` | Paper | Paper | Long-horizon benchmark evaluating multimodal memory, personalization, and proactive assistance over realistic continuous personal life traces. **Takeaway**: Bridges continuous ambient sensing directly to end-to-end proactive assistance evaluation. |
| **[Coco: Continuous Context Observation for Local Proactive Agents](https://arxiv.org/abs/2611.13457)** | arXiv:2611.13457 · 2026-11-17 | `01` `02` `03` | Paper | Paper | Investigates local-first continuous desktop context observation powering proactive agents with strong privacy guarantees. **Takeaway**: Academic validation that continuous local observation + proactive assistance can work without shipping raw screens to the cloud. |
| **[Contexty: Capturing In-Situ Thoughts for Context-Aware AI Support](https://arxiv.org/abs/2604.11067)** | arXiv:2604.11067 · 2026-04-13 | `01` `02` `03` | Paper | Paper | UIST study showing >78% user preference for lightweight in-situ ambient capture and contextual AI support over isolated chat prompts. **Takeaway**: Empirical HCI proof that lowering capture friction inside active workflows beats standalone chat boxes. |
| **[OpenLifelogQA: Open-Ended Multimodal Lifelog QA Dataset](https://arxiv.org/abs/2508.03583)** | arXiv:2508.03583 · 2025-08-05 | `01` `02` | Paper | Paper | 18-month multimodal personal lifelog benchmark testing long-term memory retrieval across images, locations, and daily events. **Takeaway**: Exposes how quickly naive RAG collapses once ambient data spans months instead of a single chat session. |
| **[ContextAgent: Proactive LLM Agents with Open-World Sensory Perceptions](https://arxiv.org/abs/2505.14668)** | arXiv:2505.14668 · 2025-05-20 | `01` `03` `04` | Paper | Paper | Framework combining open-world wearable/environmental sensory perceptions with LLM reasoning to trigger proactive real-world assistance. **Takeaway**: Clean formulation of bridging physical sensory streams directly into proactive agent tool invocation. |
| **[The Bitter Lesson (Rich Sutton, 2019)](http://www.incompleteideas.net/IncIdeas/BitterLesson.html)** | Classic Essay · 2019 · 2019-03-13 | `01` `02` `03` `04` | Article | Paper | Classic essay arguing that general methods leveraging computation and end-to-end learning consistently outperform brittle hand-engineered domain heuristics over time. **Takeaway**: Key strategic lens for Ambient AI builders: invest in durable raw-data/tooling substrates rather than brittle GUI/prompt hacks that the next native multimodal model will swallow. |
| **[Designing Calm Technology (Weiser & Brown, 1995)](https://calmtech.com/papers/designing-calm-technology)** | Xerox PARC · 1995 · 1995-12-21 | `01` `03` `04` | Paper | Paper | Foundational Xerox PARC essay defining Calm Technology: computing that informs smoothly through peripheral attention and moves seamlessly between background and center only when needed. **Takeaway**: The spiritual bible of Ambient AI written 31 years before Skydive — explains why noisy popups fail and quiet peripheral co-presence wins. |

## Graveyard, Pivots & Privacy Backlash

*Shut-down cloud gadgets, forced acquisitions, strategic pivots, and public surveillance backlashes — honest lessons on why naive Ambient AI fails.*

| Source / Case | Signal / Date | Loop | Type | Status | Core Finding & Takeaway |
| :--- | ---: | :---: | :---: | :---: | :--- |
| **[UI-TARS Desktop / Agent TARS (Archived)](https://github.com/bytedance/UI-TARS-desktop)** | 39,600★ | `01` `04` | Github | Archived | ByteDance's 39k★ open-source multimodal GUI agent desktop app built on screenshot-loop computer use — formally archived as the ecosystem shifts toward faster native streaming and unified agent stacks. **Takeaway**: Stark reminder of Rich Sutton's Bitter Lesson in real time: even a 39k★ flagship screenshot-loop GUI desktop repo gets superseded quickly as model paradigms jump. |
| **[Limitless / Rewind AI (Meta Acquisition & Sunset)](https://9to5mac.com/2025/12/05/rewind-limitless-meta-acquisition/)** · [HN](https://news.ycombinator.com/item?id=46166356) | Acquired 2025-12-05 | `01` `02` | Hardware | Acquired | Pioneered Mac continuous screen/audio recording (Rewind) before pivoting to the Limitless Pendant; acquired by Meta Reality Labs in Dec 2025, immediately halting hardware sales, sunsetting the Rewind desktop app, and cutting off EU/UK/China regions. **Takeaway**: Demonstrates both regulatory friction on cloud-synced ambient audio/screen lifelogs and vendor-lock-in risk when personal life memories sit inside a proprietary startup. |
| **[Friend AI Pendant (NYC Subway Anti-Surveillance Backlash)](https://www.friend.com/)** | Surveillance Backlash | `01` `03` | Hardware | Case Study | Always-listening wearable AI companion pendant whose massive NYC subway ad blitz sparked widespread public defacement ('AI is not your friend — they want your data') over bystander surveillance and artificial intimacy. **Takeaway**: Proves Ambient AI faces a social contract problem, not just a technical one: non-consensual public listening triggers visceral cultural rejection. |
| **[Humane AI Pin (Cloud Shutdown & HP Fire Sale)](https://en.wikipedia.org/wiki/Humane_Inc.)** | Bricked 2025-02-28 | `01` `04` | Hardware | Shutdown | Hyped $699 screenless wearable lapel computer acquired by HP for $116M in Feb 2025; cloud servers shut down on Feb 28, 2025 with 10 days' notice, permanently bricking customer devices. **Takeaway**: Brutal warning against purely cloud-dependent ambient hardware with high latency, overheating, and zero offline survivability. |
| **[Microsoft Windows Recall (2024–2025 Backlash & Redesign)](https://en.wikipedia.org/wiki/Windows_Recall)** · [Security Redesign](https://blogs.windows.com/windowsexperience/2024/09/27/update-on-recall-security-and-privacy-architecture/) | OS Privacy Backlash · 2024-09-27 | `01` `02` | Article | Pivoted | OS-wide continuous desktop screenshot history initially shipped opt-out with plaintext SQLite storage, triggering massive security backlash, multiple delays, and a ground-up opt-in + VBS Enclave + Windows Hello redesign. **Takeaway**: Textbook anti-1984 lesson: continuous OS sensing without opt-in consent, hardware-backed encryption, and strict PII isolation destroys trust overnight. |
| **[Rabbit R1 (Early 'LAM' Hardware Reality Check)](https://en.wikipedia.org/wiki/Rabbit_r1)** | Hardware Cautionary Tale | `01` `04` | Hardware | Pivoted | Dedicated pocket AI hardware promising a 'Large Action Model' to operate apps on your behalf, widely criticized when early builds proved brittle Playwright scripts with slow voice-to-action turnaround. **Takeaway**: Showed that shipping dedicated ambient-action hardware before native computer-use models mature leads straight to broken promises. |

---

## Machine-Readable Catalog & Contributing

- **Structured JSON**: Every reviewed entry (including its 4-stage `stages` mapping and local-first posture) is available in [`data/catalog.json`](data/catalog.json) for researchers and agents.
- **How this list is updated**: Automated discovery scans GitHub, Hacker News, and arXiv/OpenAlex for ambient, proactive, wearable, and full-duplex AI developments, filters out static workflow noise, and queues candidates into the local human review workbench (`make review`) before anything is published.
- **Submit an entry**: See [`CONTRIBUTING.md`](CONTRIBUTING.md). Edit `data/catalog.json` and run `python3 scripts/render_readme.py` to regenerate the SVG board and bilingual READMEs.

---

## Maintained by Raw Memory

| Repository | Role | Description |
| :--- | :---: | :--- |
| **[rawmemory/awesome-ambient-ai](https://github.com/rawmemory/awesome-ambient-ai)** | Ambient AI Map | Human-reviewed full-stack Ambient AI catalog across Sense → Remember → Anticipate → Act *(you are here)* |
| **[rawmemory/awesome-personal-context](https://github.com/rawmemory/awesome-personal-context)** | Sister Catalog | Strictly scoped pure Personal Context &amp; memory catalog (75+ reviewed entries) |
| **[rawmemory/raw-memory](https://github.com/rawmemory/raw-memory)** | Core + App | Local-first personal memory engine, `Raw Memory.app`, CLI/MCP &amp; Touch ID Vault |
| **[rawmemory/record-for-agent-skill](https://github.com/rawmemory/record-for-agent-skill)** | Official Skill | Zero-API offline transcription &amp; dual-factor speaker diarization skill |
