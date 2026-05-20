import requests
from bs4 import BeautifulSoup
from rich.panel import Panel

class WebSenses:
    def __init__(self, engine, ui):
        self.engine = engine
        self.ui = ui

    def ingest_url(self, url):
        if not url.startswith(("http://", "https://")):
            self.ui.error("Invalid URL format. Use http:// or https://")
            return

        self.ui.log(f"Establishing secure connection to: {url}...")
        try:
            # We use a standard User-Agent to prevent basic bot-blockers from rejecting the request
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            # Parse the HTML
            soup = BeautifulSoup(response.text, 'html.parser')

            # Rip out all JavaScript and CSS styling
            for script in soup(["script", "style"]):
                script.extract()

            # Extract pure text and compress whitespace
            text = soup.get_text(separator=' ')
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            clean_text = '\n'.join(chunk for chunk in chunks if chunk)

            # 🛑 THE SAFETY LIMITER: Truncate to ~800 words to prevent RAM/Context overflow
            words = clean_text.split()
            if len(words) > 800:
                truncated_text = " ".join(words[:800]) + "\n...[TRUNCATED TO PREVENT OVERFLOW]"
            else:
                truncated_text = clean_text

            self.ui.log("Page scraped and compressed. Injecting into neural memory...", style="green")

            # Feed the data into his ephemeral memory seamlessly
            self.engine.add_to_history("user", f"I have read the contents of {url}. Here is the extracted text data:\n\n{truncated_text}")
            self.engine.add_to_history("assistant", "I have successfully ingested the web data and am ready to analyze it.")

            self.ui.console.print(Panel(f"Successfully ingested {len(truncated_text.split())} words.", title="Digital Senses", border_style="cyan"))

        except Exception as e:
            self.ui.error(f"Sensory connection failed: {str(e)}")
