# 🤖 Autonomous Physical AI & Robotics Research Agent

An autonomous AI agent built from first principles in Python that researches daily breakthroughs in **Physical AI, Embodied AI, and Humanoid Robotics**, curates high-signal takeaways, archives Markdown briefings to GitHub, and delivers a mobile-friendly HTML newsletter straight to Gmail every morning at **8:00 AM IST**—for **\$0**.

## 🧠 Architecture (Think → Act → Observe)

```text
[GitHub Actions (8:00 AM IST)]
        │
        ▼
┌─────────────────────────────────────────┐
│     Autonomous Decision Loop (Groq)     │
│  Invents queries -> Calls tools -> Loops│
└───────┬─────────────────────────┬───────┘
        │                         │
        ▼                         ▼
 [DuckDuckGo News]         [arXiv cs.RO API]
  (Industry News)         (Robotics Papers)
        │                         │
        └────────────┬────────────┘
                     ▼
        [HTML Newsletter Formatter]
         ├──► Saves digests/*.md to GitHub
         └──► Sends HTML email via Gmail SMTP
