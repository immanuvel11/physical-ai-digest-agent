import os
import json
import socket
import smtplib
from email.message import EmailMessage
from datetime import date
from dotenv import load_dotenv
from groq import Groq

from tools import search_news, search_arxiv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# 1. THE MENU: Describe our Python functions to the AI Brain
tools_menu = [
    {
        "type": "function",
        "function": {
            "name": "search_news",
            "description": "Search live tech news for recent robotics, humanoid hardware, or Physical AI developments.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Specific search keywords, e.g., 'humanoid robots' or 'NVIDIA Physical AI'"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_arxiv",
            "description": "Search the latest scientific robotics papers on arXiv (cs.RO).",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "2 to 3 clean scientific keywords ONLY (do NOT include years or 'cs.RO'), e.g., 'Vision-Language-Action' or 'humanoid locomotion'"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

available_functions = {
    "search_news": search_news,
    "search_arxiv": search_arxiv
}

def format_as_html_newsletter(markdown_text: str, today: str) -> str:
    """Uses Groq to turn the raw briefing into a sleek, mobile-friendly HTML newsletter."""
    html_prompt = f"""
    Convert the following Physical AI & Robotics briefing into clean, modern, mobile-friendly HTML for an email newsletter.

    Design Rules:
    - Return ONLY raw HTML (no ```html code fences, no explanations).
    - Do NOT use <table> tags for content (tables break on mobile phones). Use clean stacked <div> cards instead.
    - Keep text super punchy, scannable, and engaging—use bold hooks and short 1-sentence bullet points.
    - Style guidelines (inline CSS):
      * Outer wrapper: font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 600px; margin: 0 auto; background-color: #f8fafc; padding: 20px; color: #1e293b;
      * Header banner: background: linear-gradient(135deg, #0f172a, #1e3a8a); color: #ffffff; padding: 24px; border-radius: 12px; margin-bottom: 20px;
      * Story cards: background: #ffffff; border-left: 4px solid #2563eb; padding: 16px; border-radius: 8px; margin-bottom: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.08);
      * Research cards: background: #ffffff; border-left: 4px solid #7c3aed; padding: 16px; border-radius: 8px; margin-bottom: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.08);
      * Links: Style links as clean pill buttons or bold colored links (e.g., color: #2563eb; font-weight: 600; text-decoration: none;).

    BRIEFING CONTENT TO CONVERT:
    {markdown_text}
    """
    resp = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": html_prompt}]
    )
    html = resp.choices[0].message.content.strip()
    # Strip markdown fences if the model included any
    if html.startswith("```html"):
        html = html[7:]
    if html.startswith("```"):
        html = html[3:]
    if html.endswith("```"):
        html = html[:-3]
    return html.strip()

def send_email_briefing(subject: str, plain_body: str, html_body: str):
    sender_email = os.getenv("EMAIL_ADDRESS")
    app_password = os.getenv("EMAIL_APP_PASSWORD")
    
    if not sender_email or not app_password:
        print("⚠️ Email credentials missing in .env—skipping email delivery.")
        return

    print("📨 Connecting to Gmail SMTP server...")
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = sender_email
    
    # Set plain text fallback + rich HTML version
    msg.set_content(plain_body)
    msg.add_alternative(html_body, subtype="html")

    smtp_host = ".".join(["smtp", "gmail", "com"])

    try:
        orig_getaddrinfo = socket.getaddrinfo
        def ipv4_only_getaddrinfo(*args, **kwargs):
            responses = orig_getaddrinfo(*args, **kwargs)
            return [res for res in responses if res[0] == socket.AF_INET]
        socket.getaddrinfo = ipv4_only_getaddrinfo

        with smtplib.SMTP(smtp_host, 587, timeout=15) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.login(sender_email, app_password)
            smtp.send_message(msg)
        print("📧 Sleek HTML newsletter sent straight to your Gmail inbox!")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
    finally:
        socket.getaddrinfo = orig_getaddrinfo

def run_autonomous_agent():
    today = date.today().strftime("%Y-%m-%d")
    print(f"\n🚀 Waking up Autonomous Physical AI Agent ({today})...\n")

    messages = [
        {
            "role": "system",
            "content": f"""You are the editor of an elite daily tech newsletter on Physical AI & Robotics (similar to TLDR AI). Today is {today}.
            Your goal is to find the top 3 industry news stories and top 3 arXiv robotics papers, then write a punchy, exciting, easy-to-read briefing.
            
            Rules:
            - Use `search_news` once or twice, and `search_arxiv` once or twice.
            - NEVER use Markdown tables (|---|). Use clean bullet points instead.
            - Keep each item short and high-energy:
              * **Catchy Headline**
              * **The Scoop:** 1 crisp sentence explaining what happened.
              * **Why It Matters:** 1 crisp sentence on the real-world robotics/Physical AI impact.
              * **Link:** Clickable source URL."""
        },
        {
            "role": "user",
            "content": "Research today's top Physical AI industry news and cutting-edge robotics papers, then compile my briefing."
        }
    ]

    max_steps = 5
    step = 0
    final_report = None

    while step < max_steps:
        step += 1
        print(f"🧠 [Step {step}] Agent is thinking...")

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            tools=tools_menu,
            tool_choice="auto"
        )

        ai_message = response.choices[0].message
        messages.append(ai_message)

        if ai_message.tool_calls:
            for tool_call in ai_message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)

                tool_result = available_functions[func_name](**func_args)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": func_name,
                    "content": tool_result
                })
        else:
            print("\n✨ Agent decided research is complete! Generating final briefing...")
            final_report = ai_message.content
            break

    if not final_report:
        print("\n⏳ Step limit reached—compiling final briefing now...")
        messages.append({
            "role": "user",
            "content": "Stop searching. Using the research above, write the punchy Markdown briefing now (NO tables, use short bullet points)."
        })
        final_response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages
        )
        final_report = final_response.choices[0].message.content

    # Save Markdown archive for GitHub
    os.makedirs("digests", exist_ok=True)
    filename = f"digests/autonomous_digest_{today}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(final_report)
    print(f"✅ Saved Markdown archive to: {filename}")

    # Convert to sleek mobile-friendly HTML newsletter and send!
    print("🎨 Designing mobile-friendly HTML newsletter...")
    html_newsletter = format_as_html_newsletter(final_report, today)
    send_email_briefing(f"🤖 Physical AI Pulse — {today}", final_report, html_newsletter)

if __name__ == "__main__":
    run_autonomous_agent()
