import os
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise EnvironmentError("GEMINI_API_KEY not found. Please set it in your .env file.")

# Initialize Gemini Client (NEW SDK)
client = genai.Client(api_key=GEMINI_API_KEY)

DOCUMENT_PROMPTS = {
    "employment_contract": """You are a professional legal document drafter. Generate a comprehensive Employment Contract based on the following details:

Employer Name: {employer_name}
Employer Address: {employer_address}
Employee Name: {employee_name}
Employee Address: {employee_address}
Job Title: {job_title}
Start Date: {start_date}
Salary: {salary}
Work Hours: {work_hours}
Additional Terms: {additional_terms}

Draft a complete, professional Employment Contract with all standard clauses including but not limited to: parties, position and duties, compensation, benefits, confidentiality, termination, governing law, and signatures. Use formal legal language. Format with clear section headings.""",

    "nda": """You are a professional legal document drafter. Generate a comprehensive Non-Disclosure Agreement (NDA) based on the following details:

Disclosing Party: {disclosing_party}
Disclosing Party Address: {disclosing_party_address}
Receiving Party: {receiving_party}
Receiving Party Address: {receiving_party_address}
Purpose of Disclosure: {purpose}
Effective Date: {effective_date}
Duration: {duration}
Additional Terms: {additional_terms}

Draft a complete, professional NDA with all standard clauses including: definition of confidential information, obligations of receiving party, exclusions, term, remedies, and governing law. Use formal legal language. Format with clear section headings.""",

    "lease_agreement": """You are a professional legal document drafter. Generate a comprehensive Residential Lease Agreement based on the following details:

Landlord Name: {landlord_name}
Landlord Address: {landlord_address}
Tenant Name: {tenant_name}
Tenant Address: {tenant_address}
Property Address: {property_address}
Monthly Rent: {monthly_rent}
Security Deposit: {security_deposit}
Lease Start Date: {lease_start_date}
Lease End Date: {lease_end_date}
Additional Terms: {additional_terms}

Draft a complete, professional Lease Agreement with all standard clauses including: parties, property description, rent payment, security deposit, maintenance responsibilities, pet policy, termination, and governing law. Use formal legal language. Format with clear section headings.""",

    "service_agreement": """You are a professional legal document drafter. Generate a comprehensive Service Agreement based on the following details:

Service Provider Name: {provider_name}
Service Provider Address: {provider_address}
Client Name: {client_name}
Client Address: {client_address}
Services to be Provided: {services}
Payment Amount: {payment}
Payment Terms: {payment_terms}
Start Date: {start_date}
End Date: {end_date}
Additional Terms: {additional_terms}

Draft a complete, professional Service Agreement with all standard clauses including: scope of services, compensation, intellectual property, confidentiality, termination, liability limitation, and governing law. Use formal legal language. Format with clear section headings."""
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No data provided."}), 400

        doc_type = data.get("doc_type")
        if not doc_type or doc_type not in DOCUMENT_PROMPTS:
            return jsonify({"success": False, "error": "Invalid or missing document type."}), 400

        prompt_template = DOCUMENT_PROMPTS[doc_type]

        try:
            prompt = prompt_template.format(**{k: v or "N/A" for k, v in data.items()})
        except KeyError as e:
            return jsonify({"success": False, "error": f"Missing field: {e}"}), 400

        # NEW SDK generation
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

        generated_text = response.text

        return jsonify({"success": True, "document": generated_text})

    except Exception as e:
        return jsonify({"success": False, "error": f"Generation failed: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True)
