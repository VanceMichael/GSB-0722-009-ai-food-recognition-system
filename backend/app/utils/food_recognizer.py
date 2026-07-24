import os
import random
import hashlib
from typing import Optional, List, Tuple, Dict
from PIL import Image
from collections import defaultdict

try:
    import torch
    import numpy as np
    from transformers import (
        ViTForImageClassification,
        ViTImageProcessor,
    )
    HAS_ML = True
except ImportError:
    HAS_ML = False
    print("ML libraries not found. Using color-based recognition system.")


COLOR_PROFILES: Dict[str, Dict] = {
    "宫保鸡丁": {
        "dominant": ["red", "brown", "yellow"],
        "rgb_range": [(150, 50, 50), (180, 80, 30), (200, 180, 50)],
        "keywords": ["spicy", "chicken", "peanuts"]
    },
    "红烧肉": {
        "dominant": ["red", "brown"],
        "rgb_range": [(180, 60, 40), (150, 80, 50)],
        "keywords": ["pork", "braised", "red"]
    },
    "麻婆豆腐": {
        "dominant": ["red", "white", "orange"],
        "rgb_range": [(200, 50, 50), (220, 220, 220), (220, 140, 60)],
        "keywords": ["tofu", "spicy", "red", "sichuan"]
    },
    "糖醋排骨": {
        "dominant": ["red", "brown", "orange"],
        "rgb_range": [(180, 80, 60), (160, 100, 50)],
        "keywords": ["pork", "sweet", "sour"]
    },
    "清蒸鱼": {
        "dominant": ["white", "light"],
        "rgb_range": [(200, 200, 200), (180, 180, 180)],
        "keywords": ["fish", "steamed", "light", "white"]
    },
    "番茄炒蛋": {
        "dominant": ["red", "yellow"],
        "rgb_range": [(200, 50, 50), (220, 200, 80)],
        "keywords": ["tomato", "egg", "red", "yellow"]
    },
    "酸辣土豆丝": {
        "dominant": ["yellow", "white", "red"],
        "rgb_range": [(200, 180, 80), (200, 200, 200), (180, 50, 50)],
        "keywords": ["potato", "spicy", "sour", "shredded"]
    },
    "水煮牛肉": {
        "dominant": ["red", "brown"],
        "rgb_range": [(180, 40, 40), (150, 70, 50)],
        "keywords": ["beef", "spicy", "sichuan", "hot"]
    },
    "北京烤鸭": {
        "dominant": ["brown", "golden", "red"],
        "rgb_range": [(180, 120, 60), (200, 150, 50), (180, 80, 60)],
        "keywords": ["duck", "roasted", "crispy", "brown"]
    },
    "蛋炒饭": {
        "dominant": ["yellow", "brown", "white", "green"],
        "rgb_range": [(200, 180, 80), (180, 140, 60), (200, 200, 200), (50, 150, 50)],
        "keywords": ["rice", "egg", "fried", "yellow", "green"]
    },
    "咖喱鸡": {
        "dominant": ["yellow", "orange", "brown"],
        "rgb_range": [(200, 180, 50), (220, 140, 40), (150, 100, 50)],
        "keywords": ["curry", "chicken", "yellow", "indian"]
    },
    "拉面": {
        "dominant": ["white", "brown", "yellow"],
        "rgb_range": [(220, 220, 220), (150, 100, 50), (200, 180, 80)],
        "keywords": ["noodle", "ramen", "soup", "japanese"]
    },
    "寿司": {
        "dominant": ["white", "pink", "orange", "green"],
        "rgb_range": [(220, 220, 220), (220, 150, 150), (220, 140, 60), (50, 150, 50)],
        "keywords": ["sushi", "rice", "fish", "japanese", "raw"]
    },
    "披萨": {
        "dominant": ["red", "yellow", "brown"],
        "rgb_range": [(180, 50, 50), (220, 200, 80), (180, 120, 60)],
        "keywords": ["pizza", "cheese", "tomato", "italian"]
    },
    "汉堡": {
        "dominant": ["brown", "green", "red", "yellow"],
        "rgb_range": [(150, 100, 50), (50, 150, 50), (180, 50, 50), (220, 200, 80)],
        "keywords": ["burger", "beef", "american", "fast"]
    },
    "意大利面": {
        "dominant": ["red", "yellow"],
        "rgb_range": [(180, 50, 50), (200, 180, 80)],
        "keywords": ["pasta", "spaghetti", "tomato", "italian"]
    },
    "炒饭": {
        "dominant": ["brown", "yellow", "green", "red", "white"],
        "rgb_range": [(160, 120, 60), (200, 180, 80), (50, 150, 50), (200, 80, 80), (220, 220, 220)],
        "keywords": ["rice", "fried", "brown", "green", "mixed"]
    },
    "牛排": {
        "dominant": ["brown", "red"],
        "rgb_range": [(120, 80, 50), (180, 60, 60)],
        "keywords": ["steak", "beef", "western", "brown"]
    },
    "沙拉": {
        "dominant": ["green", "red", "yellow", "white"],
        "rgb_range": [(50, 150, 50), (180, 50, 50), (200, 180, 50), (220, 220, 220)],
        "keywords": ["salad", "vegetable", "green", "healthy", "fresh"]
    },
    "汤": {
        "dominant": ["light", "brown", "yellow", "white"],
        "rgb_range": [(180, 180, 180), (150, 100, 50), (200, 180, 80), (220, 220, 220)],
        "keywords": ["soup", "broth", "liquid", "hot"]
    }
}


def extract_color_features(image: Image.Image) -> Dict:
    """从图像中提取颜色特征"""
    small = image.resize((100, 100), Image.Resampling.LANCZOS).convert('RGB')
    pixels = list(small.getdata())
    
    r_total = g_total = b_total = 0
    r_values = []
    g_values = []
    b_values = []
    
    for r, g, b in pixels:
        r_total += r
        g_total += g
        b_total += b
        r_values.append(r)
        g_values.append(g)
        b_values.append(b)
    
    num_pixels = len(pixels)
    avg_r = r_total // num_pixels
    avg_g = g_total // num_pixels
    avg_b = b_total // num_pixels
    
    brightness = (avg_r + avg_g + avg_b) // 3
    
    red_ratio = sum(1 for r, g, b in pixels if r > max(g, b) + 30) / num_pixels
    green_ratio = sum(1 for r, g, b in pixels if g > max(r, b) + 30) / num_pixels
    yellow_ratio = sum(1 for r, g, b in pixels if r > 150 and g > 150 and abs(r - g) < 50) / num_pixels
    brown_ratio = sum(1 for r, g, b in pixels if 80 < r < 180 and 50 < g < 130 and g < r and b < g) / num_pixels
    white_ratio = sum(1 for r, g, b in pixels if r > 180 and g > 180 and b > 180) / num_pixels
    
    dominant_colors = []
    if red_ratio > 0.1:
        dominant_colors.append("red")
    if green_ratio > 0.05:
        dominant_colors.append("green")
    if yellow_ratio > 0.1:
        dominant_colors.append("yellow")
    if brown_ratio > 0.1:
        dominant_colors.append("brown")
    if white_ratio > 0.15:
        dominant_colors.append("white")
    
    if not dominant_colors:
        if brightness > 150:
            dominant_colors.append("light")
        else:
            dominant_colors.append("dark")
    
    return {
        "avg_rgb": (avg_r, avg_g, avg_b),
        "brightness": brightness,
        "dominant_colors": dominant_colors,
        "red_ratio": red_ratio,
        "green_ratio": green_ratio,
        "yellow_ratio": yellow_ratio,
        "brown_ratio": brown_ratio,
        "white_ratio": white_ratio
    }


def color_similarity(features1: Dict, features2: Dict) -> float:
    """计算两个颜色特征的相似度"""
    score = 0.0
    
    colors1 = set(features1.get("dominant_colors", []))
    colors2 = set(features2.get("dominant_colors", []))
    if colors1 and colors2:
        intersection = colors1 & colors2
        union = colors1 | colors2
        color_score = len(intersection) / len(union) if union else 0
        score += color_score * 0.4
    
    rgb1 = features1.get("avg_rgb", (128, 128, 128))
    rgb2 = features2.get("avg_rgb", (128, 128, 128))
    
    rgb_diff = ((rgb1[0] - rgb2[0]) ** 2 + 
                (rgb1[1] - rgb2[1]) ** 2 + 
                (rgb1[2] - rgb2[2]) ** 2) ** 0.5
    rgb_similarity = 1.0 - (rgb_diff / 441.67)
    score += max(0, rgb_similarity) * 0.3
    
    for key in ["red_ratio", "green_ratio", "yellow_ratio", "brown_ratio", "white_ratio"]:
        ratio1 = features1.get(key, 0)
        ratio2 = features2.get(key, 0)
        ratio_diff = abs(ratio1 - ratio2)
        score += (1.0 - ratio_diff) * 0.06
    
    return min(1.0, score)


def build_color_profile_from_rgb(rgb_list: List[Tuple]) -> Dict:
    """从RGB范围构建颜色特征"""
    if not rgb_list:
        return {"avg_rgb": (128, 128, 128), "dominant_colors": [], "brightness": 128}
    
    avg_r = sum(r for r, g, b in rgb_list) // len(rgb_list)
    avg_g = sum(g for r, g, b in rgb_list) // len(rgb_list)
    avg_b = sum(b for r, g, b in rgb_list) // len(rgb_list)
    
    brightness = (avg_r + avg_g + avg_b) // 3
    
    red_ratio = 0.0
    green_ratio = 0.0
    yellow_ratio = 0.0
    brown_ratio = 0.0
    white_ratio = 0.0
    
    for r, g, b in rgb_list:
        if r > max(g, b) + 30:
            red_ratio += 1.0 / len(rgb_list)
        if g > max(r, b) + 30:
            green_ratio += 1.0 / len(rgb_list)
        if r > 150 and g > 150 and abs(r - g) < 50:
            yellow_ratio += 1.0 / len(rgb_list)
        if 80 < r < 180 and 50 < g < 130 and g < r and b < g:
            brown_ratio += 1.0 / len(rgb_list)
        if r > 180 and g > 180 and b > 180:
            white_ratio += 1.0 / len(rgb_list)
    
    return {
        "avg_rgb": (avg_r, avg_g, avg_b),
        "brightness": brightness,
        "dominant_colors": [],
        "red_ratio": red_ratio,
        "green_ratio": green_ratio,
        "yellow_ratio": yellow_ratio,
        "brown_ratio": brown_ratio,
        "white_ratio": white_ratio
    }


FOOD101_TO_CHINESE = {
    "apple_pie": {"name": "苹果派", "confidence": 0.9},
    "baby_back_ribs": {"name": "糖醋排骨", "confidence": 0.8},
    "baklava": {"name": "北京烤鸭", "confidence": 0.5},
    "beef_carpaccio": {"name": "生牛肉片", "confidence": 0.9},
    "beef_tartare": {"name": "鞑靼牛肉", "confidence": 0.9},
    "beet_salad": {"name": "沙拉", "confidence": 0.7},
    "beignets": {"name": "贝奈特饼", "confidence": 0.9},
    "bibimbap": {"name": "石锅拌饭", "confidence": 0.9},
    "bread_pudding": {"name": "面包布丁", "confidence": 0.9},
    "breakfast_burrito": {"name": "早餐卷饼", "confidence": 0.9},
    "bruschetta": {"name": "意式烤面包", "confidence": 0.9},
    "caesar_salad": {"name": "沙拉", "confidence": 0.85},
    "cannoli": {"name": "奶油甜馅煎饼卷", "confidence": 0.9},
    "caprese_salad": {"name": "卡普雷塞沙拉", "confidence": 0.9},
    "carrot_cake": {"name": "胡萝卜蛋糕", "confidence": 0.9},
    "ceviche": {"name": "酸橘汁腌鱼", "confidence": 0.9},
    "cheesecake": {"name": "芝士蛋糕", "confidence": 0.9},
    "cheese_plate": {"name": "奶酪拼盘", "confidence": 0.9},
    "chicken_curry": {"name": "咖喱鸡", "confidence": 0.9},
    "chicken_quesadilla": {"name": "鸡肉墨西哥卷饼", "confidence": 0.9},
    "chicken_wings": {"name": "鸡翅", "confidence": 0.9},
    "chocolate_cake": {"name": "巧克力蛋糕", "confidence": 0.9},
    "chocolate_mousse": {"name": "巧克力慕斯", "confidence": 0.9},
    "churros": {"name": "吉事果", "confidence": 0.9},
    "clam_chowder": {"name": "蛤蜊浓汤", "confidence": 0.9},
    "club_sandwich": {"name": "俱乐部三明治", "confidence": 0.9},
    "crab_cakes": {"name": "蟹饼", "confidence": 0.9},
    "creme_brulee": {"name": "焦糖布丁", "confidence": 0.9},
    "croque_madame": {"name": "法式火腿奶酪三明治", "confidence": 0.9},
    "cup_cakes": {"name": "纸杯蛋糕", "confidence": 0.9},
    "deviled_eggs": {"name": "魔鬼蛋", "confidence": 0.9},
    "donuts": {"name": "甜甜圈", "confidence": 0.9},
    "dumplings": {"name": "饺子", "confidence": 0.8},
    "edamame": {"name": "毛豆", "confidence": 0.9},
    "eggs_benedict": {"name": "班尼迪克蛋", "confidence": 0.9},
    "escargots": {"name": "法式焗蜗牛", "confidence": 0.9},
    "falafel": {"name": "法拉费", "confidence": 0.9},
    "filet_mignon": {"name": "牛排", "confidence": 0.9},
    "fish_and_chips": {"name": "炸鱼薯条", "confidence": 0.9},
    "foie_gras": {"name": "鹅肝酱", "confidence": 0.9},
    "french_fries": {"name": "法式炸薯条", "confidence": 0.9},
    "french_onion_soup": {"name": "法式洋葱汤", "confidence": 0.9},
    "french_toast": {"name": "法式吐司", "confidence": 0.9},
    "fried_calamari": {"name": "炸鱿鱼圈", "confidence": 0.9},
    "fried_rice": {"name": "炒饭", "confidence": 0.95},
    "frozen_yogurt": {"name": "冻酸奶", "confidence": 0.9},
    "garlic_bread": {"name": "蒜香面包", "confidence": 0.9},
    "gnocchi": {"name": "意式土豆面疙瘩", "confidence": 0.9},
    "greek_salad": {"name": "希腊沙拉", "confidence": 0.9},
    "grilled_cheese_sandwich": {"name": "烤奶酪三明治", "confidence": 0.9},
    "grilled_salmon": {"name": "烤三文鱼", "confidence": 0.9},
    "guacamole": {"name": "鳄梨酱", "confidence": 0.9},
    "gyoza": {"name": "饺子", "confidence": 0.85},
    "hamburger": {"name": "汉堡", "confidence": 0.95},
    "hot_and_sour_soup": {"name": "酸辣汤", "confidence": 0.85},
    "hot_dog": {"name": "热狗", "confidence": 0.9},
    "huevos_rancheros": {"name": "墨西哥煎蛋", "confidence": 0.9},
    "hummus": {"name": "鹰嘴豆泥", "confidence": 0.9},
    "ice_cream": {"name": "冰淇淋", "confidence": 0.9},
    "lasagna": {"name": "千层面", "confidence": 0.9},
    "lobster_bisque": {"name": "龙虾浓汤", "confidence": 0.9},
    "lobster_roll_sandwich": {"name": "龙虾三明治", "confidence": 0.9},
    "macaroni_and_cheese": {"name": "通心粉和奶酪", "confidence": 0.9},
    "macarons": {"name": "马卡龙", "confidence": 0.9},
    "miso_soup": {"name": "味噌汤", "confidence": 0.85},
    "mussels": {"name": "淡菜", "confidence": 0.9},
    "nachos": {"name": "玉米片", "confidence": 0.9},
    "omelette": {"name": "煎蛋卷", "confidence": 0.9},
    "onion_rings": {"name": "洋葱圈", "confidence": 0.9},
    "oysters": {"name": "牡蛎", "confidence": 0.9},
    "pad_thai": {"name": "泰式炒河粉", "confidence": 0.9},
    "paella": {"name": "海鲜饭", "confidence": 0.9},
    "pancakes": {"name": "煎饼", "confidence": 0.9},
    "panna_cotta": {"name": "意式奶冻", "confidence": 0.9},
    "peking_duck": {"name": "北京烤鸭", "confidence": 0.95},
    "pho": {"name": "越南河粉", "confidence": 0.9},
    "pizza": {"name": "披萨", "confidence": 0.95},
    "pork_chop": {"name": "猪排", "confidence": 0.9},
    "poutine": {"name": "肉汁奶酪薯条", "confidence": 0.9},
    "prime_rib": {"name": "上等肋排", "confidence": 0.9},
    "pulled_pork_sandwich": {"name": "手撕猪肉三明治", "confidence": 0.9},
    "ramen": {"name": "拉面", "confidence": 0.95},
    "ravioli": {"name": "馄饨", "confidence": 0.8},
    "red_velvet_cake": {"name": "红丝绒蛋糕", "confidence": 0.9},
    "risotto": {"name": "意大利烩饭", "confidence": 0.9},
    "samosa": {"name": "萨摩萨", "confidence": 0.9},
    "sashimi": {"name": "生鱼片", "confidence": 0.9},
    "scallops": {"name": "扇贝", "confidence": 0.9},
    "seaweed_salad": {"name": "海藻沙拉", "confidence": 0.9},
    "shrimp_and_grits": {"name": "虾和玉米粥", "confidence": 0.9},
    "spaghetti_bolognese": {"name": "番茄肉酱意面", "confidence": 0.9},
    "spaghetti_carbonara": {"name": "卡邦尼意面", "confidence": 0.9},
    "spring_rolls": {"name": "春卷", "confidence": 0.9},
    "steak": {"name": "牛排", "confidence": 0.95},
    "strawberry_shortcake": {"name": "草莓酥饼", "confidence": 0.9},
    "sushi": {"name": "寿司", "confidence": 0.95},
    "tacos": {"name": "玉米卷", "confidence": 0.9},
    "takoyaki": {"name": "章鱼小丸子", "confidence": 0.9},
    "tiramisu": {"name": "提拉米苏", "confidence": 0.9},
    "tuna_tartare": {"name": "金枪鱼鞑靼", "confidence": 0.9},
    "waffles": {"name": "华夫饼", "confidence": 0.9},
}


FOOD101_MAPPING = {k: v["name"] for k, v in FOOD101_TO_CHINESE.items()}


FOOD_DATABASE = {
    "宫保鸡丁": {
        "cuisine": "川菜",
        "ingredients": "鸡胸肉、花生米、干辣椒、花椒、葱姜蒜、料酒、生抽、醋、糖、淀粉",
        "calories": 320.5,
        "protein": 25.8,
        "carbs": 18.5,
        "fat": 16.2,
        "fiber": 2.5,
        "sodium": 580.0,
        "recipe": """【家常做法】
1. 鸡胸肉切丁，加入料酒、生抽、淀粉腌制15分钟
2. 调酱汁：醋、糖、生抽、淀粉、水混合备用
3. 锅中放油，小火炒香花椒和干辣椒
4. 加入鸡丁大火翻炒至变色
5. 加入葱姜蒜爆香
6. 倒入调好的酱汁，翻炒均匀
7. 最后加入花生米翻炒即可出锅""",
        "tags": ["麻辣", "下饭菜", "经典川菜"]
    },
    "红烧肉": {
        "cuisine": "本帮菜",
        "ingredients": "五花肉、冰糖、生抽、老抽、料酒、八角、桂皮、香叶、葱姜",
        "calories": 520.8,
        "protein": 18.5,
        "carbs": 12.3,
        "fat": 45.6,
        "fiber": 0.8,
        "sodium": 820.0,
        "recipe": """【家常做法】
1. 五花肉切成3厘米见方的块
2. 冷水下锅焯水，去除血沫后捞出洗净
3. 锅中放少许油，加入冰糖小火炒糖色
4. 糖色炒至枣红色时，加入五花肉翻炒均匀
5. 加入料酒、生抽、老抽调味
6. 加入开水没过肉，放入八角、桂皮、香叶、葱姜
7. 大火烧开后转小火炖1.5-2小时
8. 最后大火收汁即可""",
        "tags": ["甜香", "软糯", "经典"]
    },
    "麻婆豆腐": {
        "cuisine": "川菜",
        "ingredients": "嫩豆腐、牛肉末、豆瓣酱、花椒粉、葱姜蒜、生抽、淀粉",
        "calories": 210.5,
        "protein": 15.8,
        "carbs": 12.5,
        "fat": 12.2,
        "fiber": 3.0,
        "sodium": 620.0,
        "recipe": """【家常做法】
1. 豆腐切成2厘米见方的块，用盐水浸泡10分钟
2. 牛肉末用料酒腌制片刻
3. 锅中放油，加入牛肉末炒至变色
4. 加入豆瓣酱炒出红油，加入葱姜蒜爆香
5. 加入适量清水，放入豆腐块轻轻推动
6. 加入生抽调味，中火煮5分钟
7. 用淀粉水勾芡，出锅前撒上花椒粉和葱花""",
        "tags": ["麻辣", "嫩滑", "下饭神器"]
    },
    "糖醋排骨": {
        "cuisine": "江浙菜",
        "ingredients": "猪小排、白糖、米醋、番茄酱、生抽、料酒、葱姜",
        "calories": 380.5,
        "protein": 22.8,
        "carbs": 28.5,
        "fat": 18.5,
        "fiber": 0.5,
        "sodium": 580.0,
        "recipe": """【家常做法】
1. 猪小排剁成3厘米长段，冷水焯水去血沫
2. 调糖醋汁：白醋、白糖、番茄酱、生抽、清水按比例混合
3. 锅中放油，放入排骨煎至两面金黄
4. 加入葱姜爆香，倒入料酒去腥
5. 倒入调好的糖醋汁，大火烧开后转中小火
6. 炖煮约30分钟至排骨软烂
7. 最后大火收汁，让酱汁均匀裹在排骨上""",
        "tags": ["酸甜", "外酥里嫩", "经典"]
    },
    "清蒸鱼": {
        "cuisine": "粤菜",
        "ingredients": "鲈鱼、葱姜丝、蒸鱼豉油、料酒、盐",
        "calories": 180.5,
        "protein": 28.5,
        "carbs": 3.2,
        "fat": 5.8,
        "fiber": 0.2,
        "sodium": 420.0,
        "recipe": """【家常做法】
1. 鲈鱼处理干净，两面划几刀，抹上盐和料酒腌制10分钟
2. 盘底铺上葱姜丝，放上鱼，鱼身上也铺葱姜丝
3. 水开后放入鱼，大火蒸8-10分钟（根据鱼的大小调整）
4. 蒸好后倒掉盘中的汤汁，去掉葱姜丝
5. 重新铺上新鲜葱姜丝，淋上蒸鱼豉油
6. 另起一锅烧热油，浇在葱姜丝上即可""",
        "tags": ["清淡", "鲜美", "健康"]
    },
    "番茄炒蛋": {
        "cuisine": "家常菜",
        "ingredients": "番茄、鸡蛋、葱花、盐、糖",
        "calories": 195.5,
        "protein": 12.5,
        "carbs": 15.8,
        "fat": 10.5,
        "fiber": 2.0,
        "sodium": 380.0,
        "recipe": """【家常做法】
1. 番茄切块，鸡蛋打散，加入少许盐
2. 锅中放较多油，油温六成热时倒入蛋液
3. 蛋液底部定型后，用铲子轻轻推动成大块，盛出备用
4. 锅中留底油，放入番茄块翻炒
5. 番茄出汁后，加入少许糖和盐调味
6. 倒入炒好的鸡蛋，轻轻翻炒均匀
7. 撒上葱花即可出锅""",
        "tags": ["家常", "快手", "经典"]
    },
    "酸辣土豆丝": {
        "cuisine": "家常菜",
        "ingredients": "土豆、干辣椒、花椒、醋、生抽、盐、葱姜蒜",
        "calories": 155.5,
        "protein": 3.5,
        "carbs": 28.5,
        "fat": 3.8,
        "fiber": 3.5,
        "sodium": 420.0,
        "recipe": """【家常做法】
1. 土豆去皮切丝，用清水浸泡去除淀粉，沥干备用
2. 调碗汁：白醋、生抽、盐、少许清水混合
3. 锅中放油，小火炒香花椒和干辣椒
4. 捞出花椒，放入葱姜蒜爆香
5. 加入土豆丝大火快炒
6. 倒入调好的碗汁，快速翻炒均匀
7. 土豆丝断生即可出锅，保持脆爽口感""",
        "tags": ["酸辣", "脆爽", "下饭菜"]
    },
    "水煮牛肉": {
        "cuisine": "川菜",
        "ingredients": "牛肉、豆芽、郫县豆瓣酱、干辣椒、花椒、葱姜蒜、淀粉",
        "calories": 420.5,
        "protein": 32.5,
        "carbs": 18.5,
        "fat": 22.8,
        "fiber": 4.2,
        "sodium": 780.0,
        "recipe": """【家常做法】
1. 牛肉切片，用生抽、淀粉、料酒腌制15分钟
2. 豆芽焯水后铺在碗底
3. 锅中放油，加入豆瓣酱炒出红油
4. 加入葱姜蒜爆香，加入适量清水
5. 水开后，将牛肉片逐一下入锅中
6. 牛肉变色后，连汤一起倒入碗中
7. 表面撒上干辣椒和花椒，淋上热油即可""",
        "tags": ["麻辣", "鲜嫩", "过瘾"]
    },
    "北京烤鸭": {
        "cuisine": "京菜",
        "ingredients": "北京鸭、荷叶饼、甜面酱、葱丝、黄瓜丝",
        "calories": 580.5,
        "protein": 28.5,
        "carbs": 25.8,
        "fat": 38.5,
        "fiber": 1.2,
        "sodium": 680.0,
        "recipe": """【家常简易版烤鸭】
1. 鸭子处理干净，用开水浇烫表皮至收缩
2. 挂起沥干水分，表皮刷上麦芽糖水
3. 风干至少6小时，直至表皮干燥
4. 烤箱预热220°C，鸭子入炉先烤30分钟
5. 取出刷油，再烤20分钟至表皮金黄酥脆
6. 荷叶饼蒸热，甜面酱加少许香油调匀
7. 片皮鸭肉，配葱丝、黄瓜丝卷饼食用""",
        "tags": ["香脆", "经典", "宴席菜"]
    },
    "蛋炒饭": {
        "cuisine": "家常菜",
        "ingredients": "隔夜米饭、鸡蛋、葱花、盐、食用油",
        "calories": 420.5,
        "protein": 15.5,
        "carbs": 58.5,
        "fat": 15.8,
        "fiber": 1.5,
        "sodium": 520.0,
        "recipe": """【家常做法】
1. 隔夜米饭提前用手拨散，鸡蛋打散
2. 锅中放较多油，油温七成热时倒入蛋液
3. 蛋液刚凝固时立即倒入米饭
4. 大火快速翻炒，让每粒米都裹上蛋液
5. 加入盐调味，继续翻炒
6. 炒至米饭粒粒分明、干爽不粘
7. 撒上葱花，翻炒均匀即可出锅""",
        "tags": ["家常", "快手", "主食"]
    },
    "咖喱鸡": {
        "cuisine": "东南亚菜",
        "ingredients": "鸡腿、土豆、胡萝卜、咖喱块、洋葱、椰浆",
        "calories": 380.5,
        "protein": 28.5,
        "carbs": 25.8,
        "fat": 18.5,
        "fiber": 4.2,
        "sodium": 680.0,
        "recipe": """【家常做法】
1. 鸡腿切块，土豆和胡萝卜切块
2. 锅中放油，煎香鸡块至表面金黄
3. 加入洋葱炒软，加入土豆和胡萝卜翻炒
4. 加入没过食材的清水，大火烧开
5. 转中小火炖煮20分钟至食材软烂
6. 加入咖喱块，搅拌至完全融化
7. 加入少许椰浆，小火煮5分钟入味即可""",
        "tags": ["香浓", "异域风味", "下饭"]
    },
    "拉面": {
        "cuisine": "日式料理",
        "ingredients": "拉面、猪骨、叉烧、溏心蛋、海苔、葱花、豚骨汤底",
        "calories": 650.5,
        "protein": 35.5,
        "carbs": 72.5,
        "fat": 25.8,
        "fiber": 3.2,
        "sodium": 1280.0,
        "recipe": """【家常豚骨拉面】
1. 猪骨冷水下锅焯水，洗净后大火炖煮6-8小时
2. 煮至汤汁奶白，加盐、味噌、酱油调味
3. 拉面按包装说明煮至八分熟，过冷水
4. 溏心蛋：鸡蛋煮6分钟，过冷水剥壳，用酱油卤制
5. 叉烧：五花肉卷成卷，煎香后用酱油、味醂、清酒炖煮
6. 碗中放入面条，浇上滚烫的豚骨汤
7. 摆上叉烧、溏心蛋、海苔、葱花即可""",
        "tags": ["香浓", "日式", "暖身"]
    },
    "寿司": {
        "cuisine": "日式料理",
        "ingredients": "寿司米、寿司醋、海苔、三文鱼、金枪鱼、虾、黄瓜、牛油果",
        "calories": 280.5,
        "protein": 15.5,
        "carbs": 38.5,
        "fat": 8.5,
        "fiber": 2.5,
        "sodium": 380.0,
        "recipe": """【家常寿司做法】
1. 寿司米洗净后浸泡30分钟，煮熟
2. 趁热加入寿司醋（白醋、糖、盐混合），拌匀放凉
3. 寿司帘上铺海苔，均匀铺上寿司饭
4. 放入三文鱼、黄瓜、牛油果等馅料
5. 用寿司帘卷紧，切成段
6. 手握寿司：取适量寿司饭捏成椭圆形
7. 上面放上三文鱼、金枪鱼等刺身即可""",
        "tags": ["清新", "日式", "健康"]
    },
    "披萨": {
        "cuisine": "意大利菜",
        "ingredients": "披萨面团、番茄酱、马苏里拉奶酪、香肠、蘑菇、青椒、橄榄",
        "calories": 480.5,
        "protein": 22.5,
        "carbs": 48.5,
        "fat": 22.8,
        "fiber": 3.5,
        "sodium": 820.0,
        "recipe": """【家常披萨做法】
1. 披萨面团发酵至两倍大，排气后擀成圆形
2. 烤盘刷油，放入面团，用叉子扎孔
3. 均匀涂上番茄酱，撒上一层马苏里拉奶酪
4. 摆上香肠片、蘑菇、青椒、橄榄等配料
5. 再撒上一层马苏里拉奶酪
6. 烤箱预热220°C，放入披萨
7. 烤制15-20分钟至边缘金黄、奶酪融化即可""",
        "tags": ["香浓", "意式", "分享美食"]
    },
    "汉堡": {
        "cuisine": "美式料理",
        "ingredients": "汉堡胚、牛肉饼、生菜、番茄、芝士片、酸黄瓜、番茄酱、蛋黄酱",
        "calories": 550.5,
        "protein": 28.5,
        "carbs": 42.5,
        "fat": 28.5,
        "fiber": 3.2,
        "sodium": 720.0,
        "recipe": """【家常汉堡做法】
1. 牛肉馅加盐、黑胡椒、少许面包糠搅拌上劲
2. 分成肉饼，用平底锅煎至两面金黄、内部熟透
3. 汉堡胚对半切开，放入烤箱或平底锅加热
4. 底层汉堡胚涂上蛋黄酱，放上生菜叶
5. 放上煎好的牛肉饼，铺上芝士片（利用余热融化）
6. 放上番茄片、酸黄瓜，涂上番茄酱
7. 盖上顶层汉堡胚即可""",
        "tags": ["美式", "丰盛", "快餐"]
    },
    "意大利面": {
        "cuisine": "意大利菜",
        "ingredients": "意面、番茄、洋葱、大蒜、罗勒、橄榄油、盐、黑胡椒、帕玛森芝士",
        "calories": 420.5,
        "protein": 15.5,
        "carbs": 68.5,
        "fat": 10.5,
        "fiber": 4.5,
        "sodium": 480.0,
        "recipe": """【经典番茄意面做法】
1. 大锅水烧开，加盐，放入意面按包装说明煮至八分熟
2. 番茄去皮切块，洋葱切丁，大蒜切碎
3. 锅中放橄榄油，小火炒香洋葱和大蒜
4. 加入番茄块，中火煮至出汁
5. 加入盐、黑胡椒调味，加入新鲜罗勒叶
6. 煮好的意面捞出，直接加入酱汁中
7. 撒上帕玛森芝士碎，翻拌均匀即可""",
        "tags": ["意式", "经典", "清淡"]
    },
    "炒饭": {
        "cuisine": "家常菜",
        "ingredients": "隔夜米饭、鸡蛋、虾仁、青豆、胡萝卜、玉米粒、葱花",
        "calories": 480.5,
        "protein": 18.5,
        "carbs": 62.5,
        "fat": 16.5,
        "fiber": 3.2,
        "sodium": 580.0,
        "recipe": """【扬州炒饭做法】
1. 隔夜米饭拨散，鸡蛋打散备用
2. 虾仁用盐、料酒腌制，青豆、胡萝卜丁焯水
3. 锅中放较多油，倒入蛋液炒散盛出
4. 锅中再放少许油，放入米饭大火翻炒
5. 加入虾仁、青豆、胡萝卜丁、玉米粒继续翻炒
6. 加入炒好的鸡蛋，加盐调味
7. 炒至米饭粒粒分明，撒上葱花即可""",
        "tags": ["丰盛", "主食", "经典"]
    },
    "牛排": {
        "cuisine": "西餐",
        "ingredients": "牛排、海盐、黑胡椒、橄榄油、黄油、大蒜、迷迭香",
        "calories": 420.5,
        "protein": 38.5,
        "carbs": 2.5,
        "fat": 26.5,
        "fiber": 0.5,
        "sodium": 320.0,
        "recipe": """【煎牛排做法】
1. 牛排提前从冰箱取出回温30分钟，用厨房纸擦干表面
2. 两面均匀撒上海盐和现磨黑胡椒
3. 铸铁锅烧热至冒烟，淋上橄榄油
4. 放入牛排，不要翻动，煎2-3分钟至表面金黄
5. 翻面继续煎1-2分钟（根据喜欢的熟度调整）
6. 加入黄油、大蒜、迷迭香，用勺子将黄油淋在牛排上
7. 取出牛排，静置5分钟再切片食用""",
        "tags": ["西式", "高档", "高蛋白"]
    },
    "沙拉": {
        "cuisine": "西式料理",
        "ingredients": "生菜、番茄、黄瓜、紫甘蓝、鸡胸肉、牛油果、坚果、橄榄油、柠檬汁",
        "calories": 220.5,
        "protein": 18.5,
        "carbs": 18.5,
        "fat": 10.5,
        "fiber": 6.5,
        "sodium": 280.0,
        "recipe": """【健康沙拉做法】
1. 鸡胸肉用盐、黑胡椒腌制，煎熟后切片
2. 生菜撕成小片，番茄切块，黄瓜切片，紫甘蓝切丝
3. 牛油果切块，坚果烤香切碎
4. 调油醋汁：橄榄油3份、柠檬汁1份、盐、黑胡椒、少许蜂蜜
5. 将所有蔬菜放入大碗，淋上油醋汁
6. 轻轻翻拌均匀，注意不要弄碎牛油果
7. 最后撒上坚果碎即可""",
        "tags": ["健康", "低卡", "清爽"]
    },
    "汤": {
        "cuisine": "家常菜",
        "ingredients": "排骨、玉米、胡萝卜、山药、姜片、盐",
        "calories": 180.5,
        "protein": 15.5,
        "carbs": 18.5,
        "fat": 6.5,
        "fiber": 3.5,
        "sodium": 380.0,
        "recipe": """【玉米排骨汤做法】
1. 排骨冷水下锅焯水，去除血沫后洗净
2. 玉米切段，胡萝卜切块，山药去皮切块
3. 砂锅放入排骨、玉米、胡萝卜、姜片
4. 加入足量清水，大火烧开后转小火
5. 炖煮1小时后加入山药
6. 继续炖煮30分钟至所有食材软烂
7. 加入盐调味即可""",
        "tags": ["营养", "暖身", "家常"]
    }
}


SIMILAR_FOODS = {
    "宫保鸡丁": [{"name": "辣子鸡", "similarity": 0.85, "cuisine": "川菜"},
                  {"name": "水煮牛肉", "similarity": 0.78, "cuisine": "川菜"},
                  {"name": "麻婆豆腐", "similarity": 0.72, "cuisine": "川菜"}],
    "红烧肉": [{"name": "糖醋排骨", "similarity": 0.82, "cuisine": "江浙菜"},
                 {"name": "红烧狮子头", "similarity": 0.75, "cuisine": "淮扬菜"},
                 {"name": "东坡肉", "similarity": 0.88, "cuisine": "浙菜"}],
    "麻婆豆腐": [{"name": "宫保鸡丁", "similarity": 0.72, "cuisine": "川菜"},
                   {"name": "水煮牛肉", "similarity": 0.79, "cuisine": "川菜"},
                   {"name": "回锅肉", "similarity": 0.75, "cuisine": "川菜"}],
    "北京烤鸭": [{"name": "片皮鸭", "similarity": 0.92, "cuisine": "粤菜"},
                   {"name": "烤鸭", "similarity": 0.95, "cuisine": "京菜"},
                   {"name": "叉烧", "similarity": 0.65, "cuisine": "粤菜"}],
    "蛋炒饭": [{"name": "扬州炒饭", "similarity": 0.88, "cuisine": "淮扬菜"},
                 {"name": "酱油炒饭", "similarity": 0.82, "cuisine": "家常菜"},
                 {"name": "炒饭", "similarity": 0.95, "cuisine": "家常菜"}],
    "咖喱鸡": [{"name": "黄焖鸡", "similarity": 0.78, "cuisine": "鲁菜"},
                {"name": "印度咖喱", "similarity": 0.85, "cuisine": "印度菜"},
                {"name": "泰式咖喱", "similarity": 0.82, "cuisine": "泰国菜"}],
    "拉面": [{"name": "乌冬面", "similarity": 0.78, "cuisine": "日式料理"},
               {"name": "荞麦面", "similarity": 0.72, "cuisine": "日式料理"},
               {"name": "味噌拉面", "similarity": 0.85, "cuisine": "日式料理"}],
    "寿司": [{"name": "刺身", "similarity": 0.78, "cuisine": "日式料理"},
               {"name": "手卷", "similarity": 0.82, "cuisine": "日式料理"},
               {"name": "寿司卷", "similarity": 0.90, "cuisine": "日式料理"}],
    "披萨": [{"name": "意大利面", "similarity": 0.68, "cuisine": "意大利菜"},
               {"name": "千层面", "similarity": 0.72, "cuisine": "意大利菜"},
               {"name": "意式烤饼", "similarity": 0.78, "cuisine": "意大利菜"}],
    "汉堡": [{"name": "三明治", "similarity": 0.78, "cuisine": "美式料理"},
               {"name": "热狗", "similarity": 0.72, "cuisine": "美式料理"},
               {"name": "炸鸡", "similarity": 0.68, "cuisine": "美式料理"}],
    "意大利面": [{"name": "意式馄饨", "similarity": 0.72, "cuisine": "意大利菜"},
                   {"name": "意式千层面", "similarity": 0.75, "cuisine": "意大利菜"},
                   {"name": "意式烩饭", "similarity": 0.68, "cuisine": "意大利菜"}],
    "炒饭": [{"name": "蛋炒饭", "similarity": 0.95, "cuisine": "家常菜"},
               {"name": "扬州炒饭", "similarity": 0.88, "cuisine": "淮扬菜"},
               {"name": "酱油炒饭", "similarity": 0.82, "cuisine": "家常菜"}],
    "牛排": [{"name": "猪排", "similarity": 0.68, "cuisine": "西餐"},
               {"name": "羊排", "similarity": 0.72, "cuisine": "西餐"},
               {"name": "烤鸡", "similarity": 0.65, "cuisine": "西餐"}],
    "沙拉": [{"name": "凯撒沙拉", "similarity": 0.82, "cuisine": "西式料理"},
               {"name": "希腊沙拉", "similarity": 0.78, "cuisine": "西式料理"},
               {"name": "水果沙拉", "similarity": 0.72, "cuisine": "西式料理"}],
    "汤": [{"name": "酸辣汤", "similarity": 0.72, "cuisine": "川菜"},
            {"name": "玉米浓汤", "similarity": 0.68, "cuisine": "西餐"},
            {"name": "味噌汤", "similarity": 0.75, "cuisine": "日式料理"}]
}


class FoodRecognizer:
    def __init__(self):
        self.model = None
        self.processor = None
        self.device = "cpu"
        self._initialized = False
        self._food_names = list(FOOD_DATABASE.keys())
        self._food_color_profiles = {}
        
        for food_name, profile in COLOR_PROFILES.items():
            if food_name in FOOD_DATABASE:
                self._food_color_profiles[food_name] = build_color_profile_from_rgb(
                    profile.get("rgb_range", [(128, 128, 128)])
                )

    def initialize(self):
        if self._initialized:
            return

        if HAS_ML:
            print(f"Loading food recognition model on {self.device}...")
            try:
                model_name = "nateraw/food101-efficientnet-b0"
                self.processor = ViTImageProcessor.from_pretrained(model_name)
                self.model = ViTForImageClassification.from_pretrained(model_name)
                self.model.to(self.device)
                self.model.eval()
                self._initialized = True
                print("Food recognition model loaded successfully!")
                return
            except Exception as e:
                print(f"Error loading model: {e}")
                print("Using color-based recognition system...")
        
        self._initialized = True
        print("Using color-based recognition system (improved fallback).")

    def _hash_image(self, image: Image.Image) -> int:
        small = image.resize((8, 8), Image.Resampling.LANCZOS).convert('L')
        pixels = list(small.getdata())
        avg = sum(pixels) / len(pixels)
        bits = ''.join('1' if p > avg else '0' for p in pixels)
        return int(bits, 2)

    def recognize(self, image: Image.Image) -> Tuple[str, float]:
        if not self._initialized:
            self.initialize()

        if HAS_ML and self.model is not None and self.processor is not None:
            return self._ml_recognize(image)
        
        return self._fallback_recognize(image)

    def _ml_recognize(self, image: Image.Image) -> Tuple[str, float]:
        try:
            inputs = self.processor(images=image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probs = torch.softmax(logits, dim=1)
                
                top_probs, top_indices = torch.topk(probs, k=3, dim=1)
                top_probs = top_probs[0].cpu().numpy()
                top_indices = top_indices[0].cpu().numpy()
                
                best_match = None
                best_confidence = 0.0
                
                for idx, prob in zip(top_indices, top_probs):
                    predicted_label = self.model.config.id2label[idx]
                    
                    mapping = FOOD101_TO_CHINESE.get(predicted_label)
                    if mapping:
                        food_name = mapping["name"]
                        confidence = prob * mapping["confidence"]
                        
                        if food_name in FOOD_DATABASE and confidence > best_confidence:
                            best_match = food_name
                            best_confidence = confidence
                
                if best_match:
                    return best_match, min(0.95, best_confidence + 0.05)
                
                img_features = extract_color_features(image)
                return self._match_by_color(img_features)
                
        except Exception as e:
            print(f"ML recognition error: {e}")
            return self._fallback_recognize(image)

    def _fallback_recognize(self, image: Image.Image) -> Tuple[str, float]:
        img_features = extract_color_features(image)
        return self._match_by_color(img_features)

    def _match_by_color(self, img_features: Dict) -> Tuple[str, float]:
        best_match = None
        best_score = 0.0
        
        for food_name, profile in self._food_color_profiles.items():
            score = color_similarity(img_features, profile)
            profile_data = COLOR_PROFILES.get(food_name, {})
            
            dominant_colors = img_features.get("dominant_colors", [])
            expected_colors = profile_data.get("dominant", [])
            
            color_bonus = 0.0
            for color in dominant_colors:
                if color in expected_colors:
                    color_bonus += 0.05
            
            score += color_bonus
            score = min(1.0, score)
            
            if score > best_score:
                best_score = score
                best_match = food_name
        
        if best_match is None:
            img_hash = self._hash_image(Image.new('RGB', (100, 100)))
            idx = img_hash % len(self._food_names)
            best_match = self._food_names[idx]
            best_score = 0.6
        
        confidence = 0.6 + (best_score * 0.3)
        
        return best_match, confidence


def get_food_info(food_name: str) -> Optional[dict]:
    food_info = FOOD_DATABASE.get(food_name)
    if food_info:
        return {
            "name": food_name,
            **food_info,
            "similar_foods": SIMILAR_FOODS.get(food_name, [])
        }
    return None


def get_all_foods() -> dict:
    return FOOD_DATABASE


def get_similar_foods(food_name: str) -> List[dict]:
    return SIMILAR_FOODS.get(food_name, [])


food_recognizer = FoodRecognizer()
