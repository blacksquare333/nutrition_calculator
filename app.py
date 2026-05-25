from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os
import requests

load_dotenv()

from supabase import create_client  

app = Flask(__name__)
CORS(app)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
SUPABASE_URL =os.getenv("SUPABASE_URL")
SUPABASE_KEY =os.getenv("SUPABASE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.route('/calculator', methods=['POST'])
def get_nutrition_info():
    data=request.get_json()      

    food=data['food']
    weight=data['weight']

    prompt=f"""
    计算内容:

    食物: {food}
    重量: {weight}克
    请注明该食物的营养成分，包括仅限于以下内容:蛋白质,脂肪,碳水化合物,热量卡路里。
"""
    response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json"
},

    json={
    "model":"anthropic/claude-3-haiku",
    "messages":[{"role":"user","content":prompt}]
}  
)
    result=response.json()
    print(result)

    nutrition_info=result['choices'][0]['message']['content']

    supabase.table("nutrition_logs").insert({
        "food": food,
        "weight": weight,
        "nutrition_info": nutrition_info
    }).execute()

    return jsonify({"nutrition_info":nutrition_info})

if __name__ == '__main__':
    app.run(host="0.0.0.0",port=5000,debug=False)
