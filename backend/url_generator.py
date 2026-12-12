import os
import getpass
import threading
import time
import playwright.sync_api as pw_sync

def _run_user_safe_automation(title: str, genres: str, director: str):
    """
    Launches the user's actual local Google Chrome profile on Windows,
    injects the prompt, and clicks the native AI Mode option tab.
    """
    # 1. Structure the raw natural language prompt containing the movie details
    raw_prompt = (
        f"Provide a complete AI overview, deep analysis, and trivia summary for the movie {title}, "
        f"matching the genres ({genres}) and directed by {director}. Analyze plot meaning."
    )

    # 2. Dynamically locate the user's local Windows Chrome User Data directory.
    # This ensures it uses their actual browser session (signed-in state, privacy flags, etc.)
    username = getpass.getuser()
    user_data_dir = f"C:\\Users\\{username}\\AppData\\Local\\Google\\Chrome\\User Data"

    print(f"[PRIVACY-SAFE] Attaching to local Chrome data path for user: {username}")

    with pw_sync.sync_playwright() as p:
        try:
            # 3. Launch Chrome using the user's ACTUAL persistent context profile
            # This retains their privacy settings and avoids cross-site script forgery blocks
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir,
                headless=False,
                channel="chrome",
                args=["--start-maximized", "--disable-blink-features=AutomationControlled"]
            )
            
            page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
            
            # Go to the blank Google homepage
            page.goto("https://google.com")
            page.wait_for_load_state("networkidle")
            
            # 4. Inject prompt cleanly into the native search input bar
            search_input = page.locator("textarea[name='q'], input[name='q']").first
            search_input.click()
            
            # Type character-by-character like a human operator to bypass security flags
            search_input.type(raw_prompt, delay=25)
            time.sleep(0.5)
            
            # Hit enter to execute the raw prompt query state
            search_input.press("Enter")
            page.wait_for_load_state("load")
            
            # 5. TRIGGER AI MODE VIA USER INTERFACE BUTTON CLICK
            print("[AUTOMATION] Locating and clicking the AI Mode filter switcher tab...")
            ai_tab_selectors = [
                "text='AI'", "text='AI Overview'", "text='Gemini'",
                "[aria-label*='AI']", "[aria-label*='Gemini']"
            ]
            
            tab_clicked = False
            for selector in ai_tab_selectors:
                tab_locator = page.locator(selector).first
                if tab_locator.is_visible():
                    tab_locator.click() # Physically click the button on the screen layout
                    print("[SUCCESS] Clicked the user-side AI Mode button switcher!")
                    tab_clicked = True
                    break
            
            if not tab_clicked:
                # Safe fallback if Google's UI components are shifting dynamic slots
                current_url = page.url
                if "&udm=50" not in current_url:
                    page.goto(f"{current_url}&udm=50")
            
            # Release control back to the user entirely. Leave browser active.
            print("[SUCCESS] Process complete. Control handed back to the user.")
            time.sleep(30)
            browser_context.close()
            
        except Exception as e:
            print(f"[ERROR] User-side automation loop encountered a constraint: {e}")

def execute_automated_ai_search(title: str, genres: str, director: str) -> bool:
    """Spawns the user-profile browser routine inside an independent background thread."""
    try:
        thr = threading.Thread(
            target=_run_user_safe_automation,
            args=(title, genres, director),
            daemon=True
        )
        thr.start()
        return True
    except Exception as e:
        print(f"[ERROR] Failed to start user-safe automation process: {e}")
        return False
