import requests

def send_message(token, chat_id, text):

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": text
    }

    try:
        requests.post(url, data=payload)
    except:
        pass