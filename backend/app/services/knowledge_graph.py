"""知识图谱构建：从 PlanResult 提取实体/关系，输出 ECharts 力导向图数据。"""

from typing import Any, Dict, List

NODE_COLORS = {
    "city": "#4A90D9",
    "day": "#5B8FF9",
    "attraction": "#5AD8A6",
    "hotel": "#F6BD16",
    "meal": "#E8684A",
    "weather": "#6DC8EC",
    "budget": "#FF9845",
    "preference": "#B37FEB",
}

NODE_SIZES = {
    "city": 70,
    "day": 45,
    "attraction": 35,
    "hotel": 35,
    "meal": 25,
    "weather": 28,
    "budget": 40,
    "preference": 30,
}


def build_knowledge_graph(result: Dict[str, Any]) -> Dict[str, Any]:
    """从 PlanResult（dict）构建知识图谱数据。"""
    categories = [
        {"name": "城市"}, {"name": "日程"}, {"name": "景点"},
        {"name": "酒店"}, {"name": "餐饮"}, {"name": "天气"},
        {"name": "预算"}, {"name": "建议"},
    ]
    cat_map = {c["name"]: i for i, c in enumerate(categories)}
    style_key = {
        "城市": "city", "日程": "day", "景点": "attraction",
        "酒店": "hotel", "餐饮": "meal", "天气": "weather",
        "预算": "budget", "建议": "preference",
    }

    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
    seen: set = set()

    def add_node(nid: str, name: str, cat: str, value: str = "") -> None:
        if nid in seen:
            return
        seen.add(nid)
        key = style_key.get(cat, "city")
        nodes.append({
            "id": nid,
            "name": name,
            "category": cat_map[cat],
            "symbolSize": NODE_SIZES.get(key, 30),
            "itemStyle": {"color": NODE_COLORS.get(key, "#999")},
            "value": value,
        })

    def add_edge(src: str, dst: str, label: str = "") -> None:
        edges.append({"source": src, "target": dst, "label": label})

    destination = result.get("destination", "目的地")
    root = f"city_{destination}"
    add_node(root, destination, "城市", f"{result.get('days', 0)}天 · 预算¥{result.get('budget', 0)}")

    weather = result.get("weather", []) or []

    for day in result.get("itinerary", []):
        did = f"day_{day.get('day', 0)}"
        add_node(did, f"第{day.get('day', 0)}天", "日程", day.get("date", ""))
        add_edge(root, did, "行程")

        # 景点
        attractions = day.get("attractions") or []
        for i, attr in enumerate(attractions):
            aid = f"attr_{day.get('day', 0)}_{i}"
            value_parts = []
            if attr.get("address"):
                value_parts.append(str(attr["address"]))
            if attr.get("visit_duration"):
                value_parts.append(f"游览{attr['visit_duration']}分钟")
            if attr.get("ticket_price"):
                value_parts.append(f"门票¥{attr['ticket_price']}")
            add_node(aid, attr.get("name", "景点"), "景点", " | ".join(value_parts))
            add_edge(did, aid, "游览")
            if i > 0:
                add_edge(f"attr_{day.get('day', 0)}_{i-1}", aid, "下一站")

        # 酒店
        hotel = day.get("hotel")
        if hotel and hotel.get("name"):
            hid = f"hotel_{day.get('day', 0)}"
            hval = f"¥{hotel.get('price', '')}" if hotel.get("price") else ""
            add_node(hid, hotel.get("name"), "酒店", str(hval))
            add_edge(did, hid, "入住")

        # 餐饮（meals + dining 去重）
        meals = day.get("meals") or []
        meal_labels = {"breakfast": "早餐", "lunch": "午餐", "dinner": "晚餐", "snack": "小吃"}
        for j, meal in enumerate(meals):
            label = meal_labels.get(meal.get("type", ""), meal.get("type", "餐饮"))
            mid = f"meal_{day.get('day', 0)}_{j}"
            add_node(mid, f"{label}: {meal.get('name', '')}", "餐饮", f"¥{meal.get('estimated_cost', 0)}")
            add_edge(did, mid, label)
        for k, dining in enumerate(day.get("dining") or []):
            did_item = f"dining_{day.get('day', 0)}_{k}"
            add_node(did_item, dining.get("name", "美食"), "餐饮", f"¥{dining.get('price', 0)}")
            add_edge(did, did_item, "顺路美食")

        # 天气
        day_weather = day.get("weather")
        if day_weather:
            wid = f"weather_{day.get('day', 0)}"
            wtext = f"{day_weather.get('day_weather', '')} {day_weather.get('day_temp', '')}"
            add_node(wid, wtext.strip() or "天气", "天气", day.get("date", ""))
            add_edge(did, wid, "天气")

    # 预算节点
    bb = result.get("budget_breakdown") or {}
    budget_total = bb.get("总预算", 0)
    budget_id = "budget_total"
    add_node(budget_id, f"总预算 ¥{budget_total}", "预算", "")
    add_edge(root, budget_id, "预算")
    for label, value in bb.items():
        if label == "总预算" or not value:
            continue
        sub = f"budget_{label}"
        add_node(sub, f"{label} ¥{value}", "预算", "")
        add_edge(budget_id, sub, label)

    # 建议节点
    if result.get("suggestion"):
        sug = result["suggestion"]
        add_node("suggestion_overall", (sug[:14] + "...") if len(sug) > 14 else sug, "建议", sug)
        add_edge(root, "suggestion_overall", "建议")

    return {"nodes": nodes, "edges": edges, "categories": categories}