import asyncio
from mcp.server.fastmcp import FastMCP
from playwright.async_api import async_playwright

mcp = FastMCP("WeatherIsrael")

# ניהול מופע דפדפן יחיד
browser_instance = None
page_instance = None

async def ensure_browser():
    global browser_instance, page_instance
    if not browser_instance:
        playwright = await async_playwright().start()
        browser_instance = await playwright.chromium.launch(headless=False)
        context = await browser_instance.new_context()
        page_instance = await context.new_page()
    return page_instance

@mcp.tool()
async def open_weather_forecast_israel() -> str:
    """שלב 1: פתיחת האתר וסגירת הודעות קופצות."""
    page = await ensure_browser()
    try:
        await page.goto("https://www.weather2day.co.il/forecast", wait_until="networkidle")
        
        # לחיצה על כפתור ה-Cookies ("מקובל") אם הוא מופיע, כדי שלא יפריע
        try:
            cookie_btn = "text=מקובל"
            if await page.is_visible(cookie_btn):
                await page.click(cookie_btn)
        except:
            pass
            
        return "האתר פתוח ומוכן לחיפוש."
    except Exception as e:
        return f"שגיאה בפתיחת האתר: {str(e)}"

@mcp.tool()
async def enter_weather_forecast_city_israel(city: str) -> str:
    """שלב 2: הקלדת העיר ולחיצה על ההצעה מהרשימה."""
    page = await ensure_browser()
    search_id = "#city_search_forecast"
    # הסלקטור של תיבת ההצעות שראינו בתמונה
    suggestion_selector = ".autocomplete-suggestion"

    try:
        await page.wait_for_selector(search_id, timeout=10000)
        await page.click(search_id)
        await page.fill(search_id, "")
        
        # הקלדה עם השהיה קלה כדי שהאתר יספיק להקפיץ את הרשימה
        await page.type(search_id, city, delay=150)
        
        # המתנה להצעה הראשונה ולחיצה עליה
        await page.wait_for_selector(suggestion_selector, timeout=5000)
        await page.click(suggestion_selector)
        
        # המתנה לטעינת דף התחזית של העיר
        await page.wait_for_load_state("networkidle")
        return f"נבחרה העיר '{city}' מתוך הרשימה. הדף נטען."
    except Exception as e:
        return f"שגיאה בבחירת העיר: {str(e)}"

@mcp.tool()
async def get_temperature_from_page() -> str:
    """שלב 3: חילוץ הטמפרטורה מהדף החדש שנפתח."""
    page = await ensure_browser()
    try:
        # סלקטורים אפשריים לטמפרטורה באתר Weather2Day
        temp_selectors = [".temp_val", "#temp_val", ".current-temp"]
        
        for selector in temp_selectors:
            if await page.is_visible(selector):
                temp = await page.inner_text(selector)
                return f"הטמפרטורה שנמצאה: {temp}"
        
        return "הגעתי לדף העיר, אך לא הצלחתי למצוא את רכיב הטמפרטורה."
    except Exception as e:
        return f"שגיאה בחילוץ נתונים: {str(e)}"

if __name__ == "__main__":
    mcp.run()