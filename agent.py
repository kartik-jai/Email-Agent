import os
import json
import smtplib
from email.mime.text import MIMEText
from openai import OpenAI
from dotenv import load_dotenv

# 1. Load hidden credentials
load_dotenv()
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)
SENDER_EMAIL = os.getenv("EMAIL_ADDRESS")
SENDER_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")

def generate_email_content(conversation_history):
    """Passes the entire conversation history to the AI so it remembers your feedback."""
    try:
        response = client.chat.completions.create(
            model="stepfun-ai/step-3.7-flash", # <--- MAKE SURE THIS IS YOUR WORKING MODEL
            response_format={ "type": "json_object" }, 
            messages=conversation_history
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"Error generating email: {e}")
        return None

def send_email(to_address, subject, body):
    """Sends the email."""
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = SENDER_EMAIL
    msg['To'] = to_address

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        print(f"\nSuccess! Email sent to {to_address}.")
    except Exception as e:
        print(f"\nFailed to send email: {e}")

# --- Running the Agent ---
if __name__ == "__main__":
    target_email = input("Who are we sending this to? (e.g., name@example.com): ")
    user_prompt = input("What should the email say?: ")

    # 2. Set up the agent's memory
    chat_history = [
        {"role": "system", "content": "You are an expert executive assistant. Create a professional email. Respond ONLY in valid JSON with two keys: 'subject' and 'body'."},
        {"role": "user", "content": f"Initial request: {user_prompt}"}
    ]

    # 3. Create a loop that keeps running until you type 'y' or 'n'
    while True:
        print("\nDrafting...")
        email_data = generate_email_content(chat_history)

        if not email_data:
            print("Failed to generate draft. Exiting.")
            break

        print(f"\n--- DRAFT --- \nSubject: {email_data['subject']}\n\n{email_data['body']}\n-------------")
        
        print("\nOptions:")
        print("- Type 'y' to send it.")
        print("- Type 'n' to cancel and exit.")
        print("- Type anything else to give feedback (e.g., 'Make it shorter', 'Sound more formal').")
        
        user_input = input("\nYour choice: ")

        if user_input.lower() == 'y':
            print("\nSending email...")
            send_email(target_email, email_data['subject'], email_data['body'])
            break # Exits the loop
            
        elif user_input.lower() == 'n':
            print("Email canceled.")
            break # Exits the loop
            
        else:
            # 4. Save the AI's draft and your feedback to its memory!
            print("\nGot it! Revising the draft...")
            
            # We append the draft it just made so it knows what it wrote...
            chat_history.append({"role": "assistant", "content": json.dumps(email_data)})
            
            # ...and we append your specific instructions on how to fix it!
            chat_history.append({"role": "user", "content": f"Please revise the email based on this feedback: {user_input}"})