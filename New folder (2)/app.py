from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

# Yeh values environment variables se aayengi (Render pe set karenge)
WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")

@app.route("/")
def home():
    return "QS AquaPrime WhatsApp API is running!"

@app.route("/send", methods=["POST"])
def send_message():
    data = request.get_json()
    
    if not data:
        return jsonify({"success": False, "error": "No JSON data"}), 400

    phone = str(data.get("phone", "")).strip().replace("+", "").replace(" ", "").replace("-", "")
    message = data.get("message", "")

    if not phone or not message:
        return jsonify({"success": False, "error": "phone or message missing"}), 400

    # Pakistan numbers ke liye 92 lagana
    if phone.startswith("03"):
        phone = "92" + phone[1:]
    elif phone.startswith("3") and len(phone) == 10:
        phone = "92" + phone

    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "text",
        "text": {
            "body": message
        }
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        if response.status_code in [200, 201]:
            return jsonify({"success": True, "status": "sent"}), 200
        else:
            return jsonify({
                "success": False, 
                "error": response.text
            }), 400
            
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)