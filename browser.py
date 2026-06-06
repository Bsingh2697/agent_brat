from playwright.sync_api import sync_playwright

_pw       = None
_browser  = None
_page     = None


def _ensure():
    global _pw, _browser, _page
    if _browser is None:
        _pw      = sync_playwright().start()
        _browser = _pw.chromium.launch(headless=False, args=["--start-maximized"])
        _page    = _browser.new_page()


# ── Actions ───────────────────────────────────────────────────────────────────

def open_new_tab(url: str = "") -> str:
    global _page
    _ensure()
    _page = _browser.new_page()
    if url:
        if not url.startswith("http"):
            url = "https://" + url
        _page.goto(url, wait_until="domcontentloaded", timeout=15000)
        return f"Opened new tab at {url}"
    return "Opened new blank tab"


def navigate_to(url: str) -> str:
    _ensure()
    if not url.startswith("http"):
        url = "https://" + url
    _page.goto(url, wait_until="domcontentloaded", timeout=15000)
    return f"Navigated to {url}"


def click_element(text: str) -> str:
    _ensure()
    for attempt in [
        lambda: _page.get_by_text(text, exact=False).first.click(timeout=4000),
        lambda: _page.get_by_role("button", name=text).first.click(timeout=3000),
        lambda: _page.get_by_role("link", name=text).first.click(timeout=3000),
        lambda: _page.get_by_label(text).click(timeout=3000),
        lambda: _page.get_by_placeholder(text).click(timeout=3000),
    ]:
        try:
            attempt()
            return f"Clicked '{text}'"
        except Exception:
            continue
    return f"Could not find element '{text}' on the page"


def type_text(text: str) -> str:
    _ensure()
    _page.keyboard.type(text)
    return f"Typed: {text}"


def press_key(key: str) -> str:
    _ensure()
    _page.keyboard.press(key)
    return f"Pressed {key}"


def focus_next_input() -> str:
    _ensure()
    _page.keyboard.press("Tab")
    return "Moved focus to next input"


def scroll_page(direction: str = "down", amount: int = 400) -> str:
    _ensure()
    _page.mouse.wheel(0, amount if direction == "down" else -amount)
    return f"Scrolled {direction} by {amount}px"


def get_page_info() -> str:
    _ensure()
    title = _page.title()
    url   = _page.url
    try:
        content = _page.evaluate("() => document.body.innerText")
        content = content[:2000].strip()
    except Exception:
        content = "(could not read page content)"
    return f"Title: {title}\nURL: {url}\nContent:\n{content}"


def go_back() -> str:
    _ensure()
    _page.go_back(wait_until="domcontentloaded", timeout=10000)
    return "Went back"


def go_forward() -> str:
    _ensure()
    _page.go_forward(wait_until="domcontentloaded", timeout=10000)
    return "Went forward"


def close_tab() -> str:
    global _page
    _ensure()
    _page.close()
    pages = _browser.pages
    _page = pages[-1] if pages else _browser.new_page()
    return "Closed current tab"


def search_google(query: str) -> str:
    _ensure()
    _page.goto(f"https://www.google.com/search?q={query}", wait_until="domcontentloaded", timeout=15000)
    return f"Searched Google for '{query}'"


# ── Tool definitions for Ollama ───────────────────────────────────────────────

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "open_new_tab",
            "description": "Open a new browser tab, optionally at a URL",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Optional URL (e.g. 'https://google.com')"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "navigate_to",
            "description": "Navigate the browser to a website or URL",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "URL or domain, e.g. 'youtube.com'"}
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "click_element",
            "description": "Click a button, link, or any element by its visible text or label",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Visible text or label of the element"}
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "type_text",
            "description": "Type text into the currently focused field",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to type"}
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "press_key",
            "description": "Press a keyboard key such as Enter, Tab, Escape, ArrowDown",
            "parameters": {
                "type": "object",
                "properties": {
                    "key": {"type": "string", "description": "Key name e.g. 'Enter', 'Tab', 'Escape'"}
                },
                "required": ["key"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "focus_next_input",
            "description": "Move focus to the next input field on the page",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "scroll_page",
            "description": "Scroll the page up or down",
            "parameters": {
                "type": "object",
                "properties": {
                    "direction": {"type": "string", "enum": ["up", "down"]},
                    "amount": {"type": "integer", "description": "Pixels to scroll (default 400)"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_page_info",
            "description": "Read the current page title, URL and text — call this first if you need to understand what is on screen before acting",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "go_back",
            "description": "Go back to the previous page",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "go_forward",
            "description": "Go forward to the next page",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "close_tab",
            "description": "Close the current browser tab",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_google",
            "description": "Search Google for a query",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"}
                },
                "required": ["query"]
            }
        }
    },
]

TOOL_MAP = {
    "open_new_tab":    open_new_tab,
    "navigate_to":     navigate_to,
    "click_element":   click_element,
    "type_text":       type_text,
    "press_key":       press_key,
    "focus_next_input": focus_next_input,
    "scroll_page":     scroll_page,
    "get_page_info":   get_page_info,
    "go_back":         go_back,
    "go_forward":      go_forward,
    "close_tab":       close_tab,
    "search_google":   search_google,
}


def execute_tool(name: str, args: dict) -> str:
    fn = TOOL_MAP.get(name)
    if not fn:
        return f"Unknown tool: {name}"
    try:
        return fn(**args)
    except Exception as e:
        return f"Error in {name}: {e}"
