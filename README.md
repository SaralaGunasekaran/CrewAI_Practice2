# 📰 Two-Agent Tech Newsletter Crew

A sequential multi-agent pipeline built with **CrewAI** that autonomously discovers today's top 3 technology news stories via live web search and distills them into a crisp, numbered 5-line daily newsletter.

---

## 🏗️ Architecture & Workflow

This project demonstrates **role-based agent orchestration** using `Process.sequential` and explicit task context handoff (`context=[research_task]`):

```text
[Researcher Agent] ──(SerperDevTool Web Search)──▶ Top 3 Structured Briefs
                                                           │
                                               context=[research_task]
                                                           ▼
[Writer Agent (No Tools)] ──────────────────────▶ 5-Line Numbered Newsletter
