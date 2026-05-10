
import os
import json
import logging
import asyncio
from dotenv import load_dotenv
from groq import Groq
from db_utils import validate_input, store_lead

# ENV Configure
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# LEAD CLASSIFICATION 
async def classify_lead(lead_input):

    prompt = f"""
You are an AI Lead Qualification Assistant.

Classify the lead into:
- HOT
- WARM
- COLD

Rules:
HOT:
- Strong buying intent
- Clear urgency
- Budget/business requirement mentioned
- Ready to move quickly

WARM:
- Interested but lacks full clarity
- Exploring solutions
- Moderate intent

COLD:
- Very vague
- No urgency
- No clear requirement
- Random inquiry

Return ONLY valid JSON:
{{
    "classification": "HOT/WARM/COLD",
    "reason": "short reason"
}}

Lead:
{lead_input}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are a strict lead classification assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        content = response.choices[0].message.content
        return json.loads(content)

    except Exception as e:
        logging.error(f"Classification Error: {e}")

        return {
            "classification": "WARM",
            "reason": "Fallback classification due to model/API issue"
        }

# RESPONSE GENERATION 
async def generate_response(lead_input, classification):

    prompt = f"""
You are an AI Sales Assistant for VARYNT.

Generate a personalized, natural, conversational response.

Rules:
- Do NOT sound robotic
- Keep response human-like
- Keep response concise
- Ask follow-up questions if needed
- Mention urgency for HOT leads
- Encourage conversation
- Do NOT hallucinate features/services
- Stay context-aware based on lead input

Lead Input:
{lead_input}

Lead Classification:
{classification}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional AI sales response assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        logging.error(f"Response Generation Error: {e}")

        return (
            "Thank you for reaching out. "
            "Our team will review your request and get back to you shortly."
        )


# MAIN 
async def process_lead(lead_input):

    is_valid, error = validate_input(lead_input)

    if not is_valid:
        return {
            "status": "FAILED",
            "error": error
        }

    try:
        classification_result = await classify_lead(lead_input)

        lead_type = classification_result.get("classification", "WARM")

        ai_response = await generate_response(
            lead_input,
            lead_type
        )

        store_lead(
            lead_input,
            lead_type,
            ai_response
        )

        return {
            "status": "SUCCESS",
            "lead_input": lead_input,
            "classification": lead_type,
            "reason": classification_result.get("reason"),
            "response": ai_response
        }

    except Exception as e:

        logging.error(f"Pipeline Error: {e}")

        store_lead(
            lead_input,
            "UNKNOWN",
            "Fallback response",
            status="FAILED"
        )

        return {
            "status": "FAILED",
            "error": str(e)
        }

if __name__ == "__main__":
    lead = (
        "Hey, How are you, Any updates about the application"
    )

    result = asyncio.run(process_lead(lead))
    print(json.dumps(result, indent=4))