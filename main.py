import flet as ft
from duckduckgo_search import DDGS
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def main(page: ft.Page):
    page.title = "AKHIM AI AGENT"
    page.theme_mode = "dark"
    page.scroll = "adaptive"

    chat = ft.ListView(expand=1, spacing=10, auto_scroll=True)
    input_box = ft.TextField(label="Ask me anything...", expand=True, on_submit=lambda e: search_and_answer(e))

    def search_and_answer(e):
        query = input_box.value.strip()
        if not query: return

        chat.controls.append(ft.Container(
            content=ft.Text(f"You: {query}"),
            bgcolor=ft.colors.BLUE_GREY_800,
            padding=10, border_radius=10
        ))

        loading = ft.Text("Agent: Searching and thinking... 🤔")
        chat.controls.append(loading)
        page.update()
        input_box.value = ""

        try:
            with DDGS() as ddgs:
                results = [r['body'] + "\nSource: " + r['href'] for r in ddgs.text(query, max_results=3)]
            context = "\n\n".join(results)

            prompt = f"You are a helpful AI Agent. Answer in Assamese language using the info below. Be point-wise. Add Source links at end.\n\nInfo:\n{context}\n\nQuestion: {query}"

            completion = client.chat.completions.create(
                model="llama-3.1-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            answer = completion.choices[0].message.content

            chat.controls.pop()
            chat.controls.append(ft.Container(
                content=ft.Text(f"Agent: {answer}"),
                bgcolor=ft.colors.GREEN_900,
                padding=10, border_radius=10
            ))

        except Exception as ex:
            chat.controls.pop()
            chat.controls.append(ft.Text(f"Error: {ex}", color="red"))

        page.update()

    page.add(
        ft.AppBar(title=ft.Text("AKHIM AI AGENT"), center_title=True),
        chat,
        ft.Row([input_box, ft.ElevatedButton("Ask", on_click=search_and_answer)])
    )

ft.app(target=main)