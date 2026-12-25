import http.server
import os
import socketserver
import threading
from playwright.sync_api import sync_playwright

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

def main():
    os.makedirs("assets", exist_ok=True)
    httpd = socketserver.TCPServer(("127.0.0.1", 8123), QuietHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    with sync_playwright() as p:
        browser = p.chromium.launch()
        # 820px fits MAL's profile column cleanly without getting shrunk
        page = browser.new_page(viewport={"width": 820, "height": 1000}, device_scale_factor=1)
        page.goto("http://127.0.0.1:8123/index.html", wait_until="networkidle")
        page.wait_for_timeout(3000)  # Give MAL cover images time to finish rendering
        page.screenshot(path="assets/mal-profile.png", full_page=True)
        browser.close()

    httpd.shutdown()
    print("Saved assets/mal-profile.png")

if __name__ == "__main__":
    main()
