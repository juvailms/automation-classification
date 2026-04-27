import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def classify_lead(lead_input):
    prompt = f"""
You are a lead classification assistant.

Classify the lead into HOT, WARM, or COLD.

Rules:
HOT = clear intent, urgency, budget or strong requirement
WARM = partial info, moderate intent
COLD = unclear or missing details

Return ONLY JSON like:
{{"classification": "HOT/WARM/COLD"}}

Lead:
{lead_input}
"""

    response = client.chat.completions.create(
        model = "llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    return json.loads(response.choices[0].message.content)

def generate_response(lead_input, classification):
    prompt = f"""
You are a helpful AI assistant for KeaBuilder.

Write a natural, friendly, human-like response.

Rules:
- Be conversational
- Ask follow-up question if needed
- Do not sound robotic

Lead:
{lead_input}

Classification:
{classification}
"""

    response = client.chat.completions.create(
        model = "llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content

def process_lead(lead_input):
    classification_result = classify_lead(lead_input)
    lead_type = classification_result["classification"]

    response_text = generate_response(lead_input, lead_type)

    return {
        "input": lead_input,
        "classification": lead_type,
        "response": response_text
    }

if __name__ == "__main__":
    lead = "I want to build an AI chatbot for my business urgently with automation features"

    result = process_lead(lead)

    print(json.dumps(result, indent=4))