from flask import Flask, request, jsonify
import os
from dotenv import load_dotenv
import google.generativeai as genai
import json

# Mock servis fonksiyonlarını import et
from mock_main_app import get_user_by_github_username, get_tasks_for_user, update_task_status

load_dotenv() # .env dosyasındaki değişkenleri yükle

app = Flask(__name__)

# LLM Konfigürasyonu
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('models/gemini-flash-latest')

def get_code_changes_from_github(compare_url):
    # Bu fonksiyon normalde GitHub API'sine istek atar.
    # Şimdilik sahte bir diff döndürelim.
    print(f"GitHub'dan kod değişiklikleri çekiliyor: {compare_url}")
    return """
    --- a/auth.py
    +++ b/auth.py
    + import jwt
    + from flask import Flask, request, jsonify
    + 
    + def login():
    +     # ... login logic ...
    +     token = jwt.encode({'user': 'test'}, 'secret')
    +     return jsonify({'token': token})
    """

def find_best_task_match(tasks, code_changes):
    if not tasks:
        return None, 0.0

    prompt = f"""
    Sen, kod değişikliklerini analiz ederek hangi yazılım görevine ait olduğunu tespit eden uzman bir proje yönetimi asistanısın.

    Bağlam: Bir geliştirici aşağıdaki kod değişikliklerini yaptı. Bu değişikliklerin, listelenen görevlerden hangisine ait olduğunu belirlemen gerekiyor.

    Görev Listesi:
    {json.dumps(tasks, indent=2)}

    Kod Değişiklikleri (git diff):
    {code_changes}

    Görevin: Yukarıdaki kod değişikliklerini analiz et. Bu değişikliklerin hangi 'task_id'ye ait olduğunu en yüksek olasılıkla belirle. Cevabını sadece `{{"matched_task_id": "...", "confidence_score": ...}}` formatında, 0 ile 1 arasında bir güven skoruyla birlikte ver.
    """
    
    try:
        response = model.generate_content(prompt)
        # LLM'in cevabındaki JSON'ı temizleyip parse et
        cleaned_response = response.text.strip().replace('```json', '').replace('```', '')
        result = json.loads(cleaned_response)
        return result.get("matched_task_id"), result.get("confidence_score")
    except Exception as e:
        print(f"LLM hatası: {e}")
        return None, 0.0

@app.route('/github-webhook', methods=['POST'])
def github_webhook_handler():
    payload = request.json
    # Gerçek senaryoda payload içinden alınacak
    github_user = "aliveli-dev"
    compare_url = payload.get("compare")
    
    # 1. Kullanıcıyı bul
    user = get_user_by_github_username(github_user)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    # 2. Kullanıcının aktif görevlerini al
    tasks = get_tasks_for_user(user['internal_id'])
    if not tasks:
        return jsonify({"message": "No active tasks for user"}), 200

    # 3. Kod değişikliklerini al (şimdilik sahte)
    code_changes = get_code_changes_from_github(compare_url)

    # 4. LLM ile en uygun görevi bul
    matched_task, score = find_best_task_match(tasks, code_changes)

    # 5. Karar ver ve aksiyon al
    CONFIDENCE_THRESHOLD = 0.85
    if matched_task and score >= CONFIDENCE_THRESHOLD:
        print(f"Yüksek güvenilirlikle eşleşme bulundu: Görev {matched_task} (Skor: {score})")
        update_task_status(matched_task, "In Review")
        return jsonify({"status": "OK", "action": f"Task {matched_task} moved to In Review"}), 200
    else:
        print(f"Düşük güvenilirlikli eşleşme veya hata: Görev {matched_task} (Skor: {score})")
        # Düşük güvende bir yorum ekleme vs. yapılabilir
        return jsonify({"status": "NO_ACTION", "reason": "Low confidence score"}), 200

if __name__ == "__main__":
    app.run(port=5001, debug=True)