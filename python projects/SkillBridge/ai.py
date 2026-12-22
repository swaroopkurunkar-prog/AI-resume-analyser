import json
import os

from google import genai


class Gemini:
    def __init__(self, api_key=None, model="gemini-3.5-flash-lite"):
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "Set the GEMINI_API_KEY environment variable before using Gemini."
            )

        self.client = genai.Client(api_key=api_key)
        self.model = model

    def generate_content(self, prompt):
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )
        return response.text

def analyse_resume(resume_text, user_goal):
    prompt = f"""You are a senior software engineer and hiring manager.
Evaluate the resume for this target role: {user_goal}

Resume:
{resume_text}

Return only a valid JSON object with this structure:
{{
  "skills": [],
  "missing_skills": [],
  "roadmap": [],
  "interview_questions": []
}}
Do not use Markdown or add text outside the JSON object.
"""

    try:
        result = Gemini().generate_content(prompt)
        if not result:
            return {"error": "The AI returned an empty response."}

        content = result.strip()
        start = content.find("{")
        end = content.rfind("}") + 1
        if start == -1 or end == 0:
            return {"error": "The AI returned an invalid response."}

        return json.loads(content[start:end])
    except json.JSONDecodeError:
        return {"error": "The AI returned an invalid JSON response."}
    except Exception as exc:
        return {"error": str(exc)}