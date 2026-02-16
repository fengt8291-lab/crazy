import streamlit as st
import json
import os
import io
import random
from openai import OpenAI
from zhipuai import ZhipuAI
from PIL import Image, ImageDraw, ImageFont
import config

# ================= 视觉风格配置 (高级的丑) =================

# 注入 CSS，让网页 UI 变得“扎眼”
def inject_css():
    st.markdown("""
    <style>
        /* 整体背景：高饱和度的柠檬黄，非常扎眼 */
        .stApp {
            background-color: #F7FF00;
            background-image: url("data:image/svg+xml,%3Csvg width='100' height='100' viewBox='0 0 100 100' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M11 18c3.866 0 7-3.134 7-7s-3.134-7-7-7-7 3.134-7 7 3.134 7 7 7zm48 25c3.866 0 7-3.134 7-7s-3.134-7-7-7-7 3.134-7 7 3.134 7 7 7zm-43-7c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zm63 31c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zM34 90c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zm56-76c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zM12 86c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm28-65c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm23-11c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zm-6 60c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm29 22c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zM32 63c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zm57-13c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zm-9-21c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2zM60 91c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2zM35 41c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2zM12 60c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2z' fill='%23000000' fill-opacity='0.1' fill-rule='evenodd'/%3E%3C/svg%3E");
        }
        
        /* 标题：巨大的黑字，带点阴影 */
        h1, h2, h3 {
            color: #000000 !important;
            text-shadow: 2px 2px 0px #FFFFFF;
            font-family: "Microsoft YaHei", sans-serif;
        }

        /* 按钮：红底白字，像报警按钮 */
        .stButton>button {
            background-color: #FF0000;
            color: white;
            border: 3px solid black;
            border-radius: 12px;
            font-weight: bold;
            font-size: 1.2em;
            box-shadow: 4px 4px 0px black;
            transition: all 0.1s;
        }
        .stButton>button:hover {
            transform: translate(2px, 2px);
            box-shadow: 2px 2px 0px black;
        }

        /* 输入框：丑萌丑萌的 */
        .stTextInput>div>div>input {
            border: 3px solid black;
            background-color: #FFFFFF;
        }

        /* 进度条：醒目的斑马纹 */
        .stProgress > div > div {
            background-color: #000;
        }
    </style>
    """, unsafe_allow_html=True)

# ================= 数据加载 =================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.join(BASE_DIR, "projects", config.CURRENT_PROJECT)

def load_json_file(filename):
    filepath = os.path.join(PROJECT_DIR, filename)
    if not os.path.exists(filepath):
        return {}
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

# 加载项目资源
SETTINGS = load_json_file("settings.json")
QUESTIONS = load_json_file("questions.json")
SLANG_LIB = load_json_file("slang_library.json") # 加载语料库


# ================= AI 引擎 (随机注入梗) =================

def get_ai_comment(score, level_name):
    # 1. 从语料库随机抽取梗
    hell_joke = random.choice(SLANG_LIB.get("hell_jokes", [""]))
    action = random.choice(SLANG_LIB.get("abstract_actions", [""]))
    pop_ref = random.choice(SLANG_LIB.get("pop_culture", [""]))
    
    # 2. 构造 Prompt，强制 AI 使用这些梗
    system_prompt = SETTINGS["ai_prompt_config"]["system_prompt"]
    
    # 在用户提示词里强制注入
    user_content = f"""
    用户分数：{score}，等级：{level_name}。
    
    【强制要求】：
    1. 你必须在回复中自然地融入以下至少两个梗：
       - 地狱梗："{hell_joke}"
       - 行为梗："{action}"
       - 流行梗："{pop_ref}"
    2. 保持你疯癫的人设，不要穿帮。
    3. 输出格式遵循原本的要求。
    """
    
    try:
        if config.CURRENT_MODEL == "GLM":
            client = ZhipuAI(api_key=config.GLM_API_KEY)
            response = client.chat.completions.create(
                model=config.GLM_MODEL_NAME,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ]
            )
            return response.choices[0].message.content

        elif config.CURRENT_MODEL == "DeepSeek":
            client = OpenAI(api_key=config.DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")
            response = client.chat.completions.create(
                model=config.DEEPSEEK_MODEL_NAME,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ]
            )
            return response.choices[0].message.content
        else:
            return "模型配置错误"
    except Exception as e:
        return f"AI 罢工了: {str(e)}"

# ================= 数据库操作 (保持不变) =================

CARD_FILE = os.path.join(BASE_DIR, "cards.json")

def load_cards():
    if not os.path.exists(CARD_FILE): return {}
    with open(CARD_FILE, 'r', encoding='utf-8') as f: return json.load(f)

def save_cards(cards):
    with open(CARD_FILE, 'w', encoding='utf-8') as f: json.dump(cards, f, indent=4)

def verify_and_use_card(code):
    cards = load_cards()
    if code not in cards: return False, 0, "无效的兑换码！"
    if cards[code]["remaining_uses"] <= 0: return False, 0, "次数用光了！"
    cards[code]["remaining_uses"] -= 1
    save_cards(cards)
    return True, cards[code]["remaining_uses"], "OK"

def calculate_level(score):
    for rule in SETTINGS["level_rules"]:
        if rule["min_score"] <= score <= rule["max_score"]:
            return rule["name"]
    return "未知"

# ================= 页面主逻辑 =================

inject_css() # 注入丑萌 UI

st.set_page_config(page_title=SETTINGS["project_name"], page_icon=SETTINGS["page_icon"])

# Session State 初始化
if "verified" not in st.session_state: st.session_state.verified = False
if "current_q" not in st.session_state: st.session_state.current_q = 0
if "scores" not in st.session_state: st.session_state.scores = 0
if "remaining" not in st.session_state: st.session_state.remaining = 0

# --- 登录页 ---
if not st.session_state.verified:
    st.title(f"{SETTINGS['page_icon']} {SETTINGS['project_name']}")
    st.markdown(f"### ⚠️ 警告：本测试含精神污染 ⚠️")
    st.write(SETTINGS["intro_text"])
    
    code = st.text_input("请出示你的入场券", placeholder="MADNESS-XXXX")
    if st.button("🚪 强行闯入"):
        ok, rem, msg = verify_and_use_card(code)
        if ok:
            st.session_state.verified = True
            st.session_state.remaining = rem
            st.rerun()
        else:
            st.error(msg)

# --- 答题/结果页 ---
else:
    st.caption(f"🎫 剩余次数: {st.session_state.remaining}")
    q_idx = st.session_state.current_q

    # === 结果页 ===
    if q_idx >= len(QUESTIONS):
        total = st.session_state.scores
        level = calculate_level(total)
        
        # 获取 AI 评论
        with st.spinner("AI 正在通过脑电波分析你的精神构造..."):
            ai_text = get_ai_comment(total, level)
        
        # 显示网页结果页面（替代图片生成）
        st.markdown("---")
        st.header("🧠 精神状态鉴定报告")
        
        # 分数显示（大字体）
        st.markdown(f"""
        <div style="text-align: center; font-size: 48px; font-weight: bold; margin: 20px 0;">
            {total}分
        </div>
        """, unsafe_allow_html=True)
        
        # 等级显示（红色框）
        st.markdown(f"""
        <div style="text-align: center; margin: 20px 0;">
            <div style="display: inline-block; padding: 10px 30px; background-color: #ff0000; color: white; font-size: 24px; font-weight: bold; border-radius: 5px;">
                {level}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # AI评语（保留换行）
        st.markdown("### 📝 AI评语")
        st.markdown(ai_text.replace('\n', '<br>') , unsafe_allow_html=True)
        
        # 底部操作按钮
        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            st.info("💡 提示：长按屏幕截图保存报告")
        with col2:
            if st.button("🔄 重新发疯"):
                st.session_state.verified = False
                st.session_state.current_q = 0
                st.session_state.scores = 0
                st.rerun()



    # === 答题页 ===
    else:
        st.progress((q_idx + 1) / len(QUESTIONS))
        q = QUESTIONS[q_idx]
        st.markdown(f"### 第 {q_idx + 1} 题")
        st.write(q["question"])
        
        for i, opt in enumerate(q["options"]):
            if st.button(opt["text"], key=f"btn_{q_idx}_{i}"):
                st.session_state.scores += opt["score"]
                st.session_state.current_q += 1
                st.rerun()
