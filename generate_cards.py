import json
import uuid
import os

FILENAME = "cards.json"
CARD_COUNT = 20  # 生成20个卡密
USES_PER_CARD = 5 # 每个卡密可用5次

def generate_cards():
    cards = {}
    if os.path.exists(FILENAME):
        with open(FILENAME, 'r', encoding='utf-8') as f:
            cards = json.load(f)
            
    print(f"正在生成 {CARD_COUNT} 张新卡密...")
    
    for _ in range(CARD_COUNT):
        code = f"MADNESS-{uuid.uuid4().hex[:4].upper()}-{uuid.uuid4().hex[:4].upper()}"
        cards[code] = {"remaining_uses": USES_PER_CARD}
    
    with open(FILENAME, 'w', encoding='utf-8') as f:
        json.dump(cards, f, indent=4)
        
    print(f"生成完毕！库存总量：{len(cards)}")

if __name__ == "__main__":
    generate_cards()
