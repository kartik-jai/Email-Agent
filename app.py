import os
import json
import smtplib
from email.mime.text import MIMEText
from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, template_folder='templates')

# Core Clients
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)
SENDER_EMAIL = os.getenv("EMAIL_ADDRESS")
SENDER_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")

@app.route('/')
def home():
    # Renders the static index.html portal
    return render_template('index.html')

@app.route('/api/draft', methods=['POST'])
def handle_draft():
    try:
        data = request.json
        history = data.get('history', [])
        
        response = client.chat.completions.create(
            model="stepfun-ai/step-3.7-flash", # <--- Swap if you use a different model
            response_format={ "type": "json_object" }, 
            messages=history
        )
        ai_message = json.loads(response.choices[0].message.content)
        return jsonify(ai_message)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/send', methods=['POST'])
def handle_send():
    try:
        data = request.json
        # Pull the new fields, defaulting to empty strings if left blank
        to_address = data.get('to', '')
        cc_address = data.get('cc', '')
        bcc_address = data.get('bcc', '')
        subject = data.get('subject', '')
        body = data.get('body', '')

        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = SENDER_EMAIL
        msg['To'] = to_address
        
        # Only add CC and BCC headers if the user actually typed something
        if cc_address:
            msg['Cc'] = cc_address
        if bcc_address:
            msg['Bcc'] = bcc_address

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            # send_message() magically reads the To, Cc, and Bcc headers, 
            # routes the emails, and safely deletes the Bcc header before sending!
            server.send_message(msg)
            
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    # Start the server locally
    app.run(debug=True, port=5000)