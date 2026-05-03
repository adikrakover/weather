import asyncio
import os
from dotenv import load_dotenv # טעינת הקובץ הנסתר
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# טוען את המשתנים מתוך קובץ ה-.env שבתיקייה
load_dotenv()

# שליפת המפתח מתוך ה-ENV
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("שגיאה: לא נמצא מפתח GOOGLE_API_KEY בקובץ ה-.env שלך!")

client = genai.Client(api_key=api_key)

async def run_weather_bot():
    # התאמה לשם הקובץ שקיים אצלך בתיקייה (weather_israel.py)
    server_params = StdioServerParameters(
        command="python",
        args=["weather_israel.py"], 
        env={**os.environ, "PYTHONUNBUFFERED": "1"}
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # שליפת רשימת הכלים מהשרת שלך
            tools = await session.list_tools()
            
            # יצירת שיחה עם המודל
            chat = client.chats.create(
                model="gemini-1.5-flash"
            )

            print("--- המערכת מוכנה! אפשר לשאול על מזג אוויר בירושלים ---")
            
            while True:
                user_input = input("User: ")
                if user_input.lower() in ["exit", "quit", "ביי"]:
                    break

                # שליחת ההודעה למודל עם הכלים
                response = client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=user_input,
                    config=types.GenerateContentConfig(
                        tools=[{
                            "function_declarations": [
                                {
                                    "name": t.name,
                                    "description": t.description,
                                    "parameters": t.inputSchema
                                } for t in tools.tools
                            ]
                        }]
                    )
                )

                # לולאת טיפול בקריאות לפונקציות (Tools)
                for part in response.candidates[0].content.parts:
                    if part.function_call:
                        call = part.function_call
                        print(f"[*] מפעיל את השלב: {call.name}...")
                        
                        # הרצת הכלי בשרת ה-MCP (weather_israel.py)
                        tool_result = await session.call_tool(call.name, arguments=call.args)
                        
                        # שליחת התוצאה חזרה לג'מיני שימשיך לשלב הבא
                        response = client.models.generate_content(
                            model="gemini-2.0-flash",
                            contents=[
                                types.Content(role="user", parts=[types.Part.from_text(user_input)]),
                                response.candidates[0].content,
                                types.Content(role="user", parts=[
                                    types.Part.from_function_response(
                                        name=call.name,
                                        response={"result": tool_result.content}
                                    )
                                ])
                            ]
                        )
                
                if response.text:
                    print(f"Gemini: {response.text}")

if __name__ == "__main__":
    asyncio.run(run_weather_bot())