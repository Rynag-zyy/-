"""本地知识库：LLM / 高德均不可用时的兜底数据。"""

LOCAL_ATTRACTIONS = {
    "成都": [
        {"name": "宽窄巷子", "category": "历史文化", "price": 0, "longitude": 104.057, "latitude": 30.670, "description": "清代古街区，老成都缩影"},
        {"name": "锦里古街", "category": "历史文化", "price": 0, "longitude": 104.047, "latitude": 30.645, "description": "三国文化主题商业街"},
        {"name": "武侯祠", "category": "历史文化", "price": 50, "longitude": 104.048, "latitude": 30.645, "description": "纪念诸葛亮的祠堂"},
        {"name": "成都大熊猫繁育研究基地", "category": "自然生态", "price": 55, "longitude": 104.149, "latitude": 30.734, "description": "近距离观看大熊猫"},
        {"name": "春熙路", "category": "购物美食", "price": 0, "longitude": 104.081, "latitude": 30.656, "description": "时尚商圈，美食云集"},
        {"name": "都江堰", "category": "自然景观", "price": 80, "longitude": 103.618, "latitude": 31.002, "description": "千年水利工程"},
        {"name": "人民公园", "category": "休闲", "price": 0, "longitude": 104.061, "latitude": 30.658, "description": "体验成都慢生活"},
        {"name": "杜甫草堂", "category": "历史文化", "price": 50, "longitude": 104.024, "latitude": 30.660, "description": "诗圣杜甫故居"},
    ],
    "杭州": [
        {"name": "西湖", "category": "自然景观", "price": 0, "longitude": 120.155, "latitude": 30.274, "description": "人间天堂"},
        {"name": "灵隐寺", "category": "历史文化", "price": 30, "longitude": 120.100, "latitude": 30.240, "description": "千年古刹"},
        {"name": "河坊街", "category": "美食", "price": 0, "longitude": 120.172, "latitude": 30.246, "description": "杭州特色小吃街"},
        {"name": "西溪湿地", "category": "自然生态", "price": 80, "longitude": 120.077, "latitude": 30.272, "description": "城市湿地公园"},
        {"name": "千岛湖", "category": "自然景观", "price": 150, "longitude": 119.014, "latitude": 29.604, "description": "湖光山色"},
        {"name": "宋城", "category": "历史文化", "price": 320, "longitude": 120.117, "latitude": 30.173, "description": "宋文化主题乐园"},
        {"name": "雷峰塔", "category": "历史文化", "price": 40, "longitude": 120.144, "latitude": 30.231, "description": "白娘子传说"},
        {"name": "九溪烟树", "category": "自然景观", "price": 0, "longitude": 120.111, "latitude": 30.210, "description": "溪流与绿树"},
    ],
    "北京": [
        {"name": "故宫博物院", "category": "历史文化", "price": 60, "longitude": 116.397, "latitude": 39.917, "description": "明清皇宫"},
        {"name": "天安门广场", "category": "历史文化", "price": 0, "longitude": 116.391, "latitude": 39.906, "description": "首都地标"},
        {"name": "颐和园", "category": "自然景观", "price": 30, "longitude": 116.276, "latitude": 39.997, "description": "皇家园林"},
        {"name": "八达岭长城", "category": "历史文化", "price": 40, "longitude": 116.024, "latitude": 40.354, "description": "万里长城"},
        {"name": "南锣鼓巷", "category": "美食", "price": 0, "longitude": 116.403, "latitude": 39.940, "description": "胡同文化街"},
        {"name": "天坛公园", "category": "历史文化", "price": 15, "longitude": 116.412, "latitude": 39.882, "description": "皇家祭天之所"},
        {"name": "鸟巢", "category": "现代建筑", "price": 50, "longitude": 116.390, "latitude": 39.993, "description": "国家体育场"},
        {"name": "什刹海", "category": "自然景观", "price": 0, "longitude": 116.383, "latitude": 39.940, "description": "老北京水景"},
    ],
    "西安": [
        {"name": "秦始皇兵马俑", "category": "历史文化", "price": 120, "longitude": 109.279, "latitude": 34.385, "description": "世界第八大奇迹"},
        {"name": "大雁塔", "category": "历史文化", "price": 50, "longitude": 108.964, "latitude": 34.219, "description": "唐长安标志"},
        {"name": "大唐不夜城", "category": "历史文化", "price": 0, "longitude": 108.966, "latitude": 34.217, "description": "盛唐夜景"},
        {"name": "回民街", "category": "美食", "price": 0, "longitude": 108.940, "latitude": 34.265, "description": "西北美食街"},
        {"name": "西安城墙", "category": "历史文化", "price": 54, "longitude": 108.949, "latitude": 34.256, "description": "完整古城墙"},
        {"name": "华清宫", "category": "历史文化", "price": 120, "longitude": 109.207, "latitude": 34.366, "description": "唐代离宫"},
    ],
    "上海": [
        {"name": "外滩", "category": "自然景观", "price": 0, "longitude": 121.491, "latitude": 31.241, "description": "万国建筑博览群"},
        {"name": "东方明珠", "category": "现代建筑", "price": 220, "longitude": 121.499, "latitude": 31.240, "description": "陆家嘴地标"},
        {"name": "豫园", "category": "历史文化", "price": 40, "longitude": 121.489, "latitude": 31.229, "description": "江南古典园林"},
        {"name": "南京路步行街", "category": "购物美食", "price": 0, "longitude": 121.482, "latitude": 31.238, "description": "中华第一商业街"},
        {"name": "上海迪士尼", "category": "亲子乐园", "price": 475, "longitude": 121.658, "latitude": 31.146, "description": "童话王国"},
        {"name": "田子坊", "category": "美食", "price": 0, "longitude": 121.467, "latitude": 31.212, "description": "石库门里弄"},
    ],
    "重庆": [
        {"name": "洪崖洞", "category": "自然景观", "price": 0, "longitude": 106.579, "latitude": 29.563, "description": "悬崖吊脚楼夜景"},
        {"name": "磁器口古镇", "category": "历史文化", "price": 0, "longitude": 106.444, "latitude": 29.581, "description": "千年古镇"},
        {"name": "长江索道", "category": "现代建筑", "price": 30, "longitude": 106.580, "latitude": 29.557, "description": "空中巴士"},
        {"name": "解放碑", "category": "购物美食", "price": 0, "longitude": 106.578, "latitude": 29.556, "description": "重庆地标商圈"},
        {"name": "武隆天生三桥", "category": "自然景观", "price": 135, "longitude": 107.930, "latitude": 29.436, "description": "喀斯特奇观"},
        {"name": "南山一棵树", "category": "自然景观", "price": 30, "longitude": 106.588, "latitude": 29.542, "description": "夜景观景台"},
    ],
    "南京": [
        {"name": "中山陵", "category": "历史文化", "price": 0, "longitude": 118.850, "latitude": 32.059, "description": "民国建筑典范"},
        {"name": "夫子庙", "category": "历史文化", "price": 0, "longitude": 118.793, "latitude": 32.020, "description": "秦淮风光"},
        {"name": "玄武湖", "category": "自然景观", "price": 0, "longitude": 118.797, "latitude": 32.075, "description": "江南皇家园林湖泊"},
        {"name": "南京博物院", "category": "历史文化", "price": 0, "longitude": 118.829, "latitude": 32.047, "description": "六朝古都文物"},
        {"name": "明孝陵", "category": "历史文化", "price": 70, "longitude": 118.850, "latitude": 32.060, "description": "世界文化遗产"},
        {"name": "老门东", "category": "美食", "price": 0, "longitude": 118.786, "latitude": 32.006, "description": "金陵美食街区"},
    ],
    "广州": [
        {"name": "广州塔", "category": "现代建筑", "price": 150, "longitude": 113.324, "latitude": 23.106, "description": "小蛮腰"},
        {"name": "白云山", "category": "自然景观", "price": 5, "longitude": 113.292, "latitude": 23.181, "description": "羊城第一秀"},
        {"name": "陈家祠", "category": "历史文化", "price": 10, "longitude": 113.246, "latitude": 23.133, "description": "岭南建筑瑰宝"},
        {"name": "沙面", "category": "历史文化", "price": 0, "longitude": 113.243, "latitude": 23.111, "description": "欧陆风情建筑群"},
        {"name": "北京路步行街", "category": "购物美食", "price": 0, "longitude": 113.273, "latitude": 23.124, "description": "千年商都"},
        {"name": "长隆野生动物世界", "category": "亲子乐园", "price": 300, "longitude": 113.315, "latitude": 23.002, "description": "野生动物王国"},
    ],
}

LOCAL_RESTAURANTS = {
    "成都": [
        {"name": "陈麻婆豆腐（骡马市店）", "price": 45, "specialty": "麻婆豆腐"},
        {"name": "龙抄手（春熙路总店）", "price": 30, "specialty": "红油抄手"},
        {"name": "钟水饺（总府路店）", "price": 25, "specialty": "钟水饺"},
        {"name": "蜀大侠火锅", "price": 120, "specialty": "牛油火锅"},
    ],
    "杭州": [
        {"name": "楼外楼（孤山路店）", "price": 150, "specialty": "西湖醋鱼"},
        {"name": "知味观（湖滨店）", "price": 80, "specialty": "龙井虾仁"},
        {"name": "新白鹿（西湖店）", "price": 60, "specialty": "杭帮家常菜"},
        {"name": "河坊街定胜糕", "price": 20, "specialty": "定胜糕"},
    ],
    "北京": [
        {"name": "全聚德烤鸭（前门店）", "price": 180, "specialty": "北京烤鸭"},
        {"name": "东来顺涮肉（王府井店）", "price": 140, "specialty": "铜锅涮肉"},
        {"name": "护国寺小吃", "price": 35, "specialty": "老北京小吃"},
        {"name": "南门涮肉", "price": 100, "specialty": "手切羊肉"},
    ],
    "西安": [
        {"name": "老孙家泡馍", "price": 55, "specialty": "羊肉泡馍"},
        {"name": "贾三灌汤包", "price": 35, "specialty": "灌汤包"},
        {"name": "马洪小炒泡馍", "price": 40, "specialty": "小炒泡馍"},
        {"name": "回民街肉夹馍", "price": 20, "specialty": "腊汁肉夹馍"},
    ],
    "上海": [
        {"name": "南翔小笼（豫园店）", "price": 50, "specialty": "蟹粉小笼"},
        {"name": "上海老饭店", "price": 120, "specialty": "本帮红烧肉"},
        {"name": "沈大成（南京东路店）", "price": 40, "specialty": "条头糕"},
        {"name": "老半斋", "price": 60, "specialty": "刀鱼汁面"},
    ],
    "重庆": [
        {"name": "小天鹅火锅（解放碑店）", "price": 110, "specialty": "九宫格火锅"},
        {"name": "李子坝梁山鸡", "price": 90, "specialty": "芋儿鸡"},
        {"name": "秦妈火锅", "price": 95, "specialty": "老火锅"},
        {"name": "磁器口陈麻花", "price": 25, "specialty": "陈麻花"},
    ],
    "南京": [
        {"name": "南京大牌档（夫子庙店）", "price": 85, "specialty": "盐水鸭"},
        {"name": "回味鸭血粉丝", "price": 30, "specialty": "鸭血粉丝汤"},
        {"name": "金陵饭店梅苑", "price": 160, "specialty": "淮扬菜"},
        {"name": "老门东鸡鸣汤包", "price": 30, "specialty": "鸡汁汤包"},
    ],
    "广州": [
        {"name": "点都德（北京路店）", "price": 100, "specialty": "虾饺烧麦"},
        {"name": "陶陶居", "price": 110, "specialty": "广式早茶"},
        {"name": "广州酒家", "price": 120, "specialty": "文昌鸡"},
        {"name": "银记肠粉", "price": 25, "specialty": "布拉肠粉"},
    ],
    "厦门": [
        {"name": "黄则和花生汤", "price": 30, "specialty": "花生汤"},
        {"name": "1980烧肉粽", "price": 40, "specialty": "烧肉粽"},
        {"name": "小眼镜大排档", "price": 90, "specialty": "海鲜大排档"},
    ],
    "武汉": [
        {"name": "蔡林记热干面", "price": 20, "specialty": "热干面"},
        {"name": "老通城豆皮", "price": 25, "specialty": "三鲜豆皮"},
        {"name": "户部巷小吃", "price": 45, "specialty": "汉味小吃"},
    ],
    "深圳": [
        {"name": "广州酒家（深圳店）", "price": 110, "specialty": "粤式点心"},
        {"name": "木屋烧烤", "price": 90, "specialty": "烧烤"},
        {"name": "潮汕牛肉火锅", "price": 100, "specialty": "手打牛肉丸"},
    ],
    "苏州": [
        {"name": "松鹤楼（观前店）", "price": 130, "specialty": "松鼠桂鱼"},
        {"name": "同得兴面馆", "price": 45, "specialty": "奥灶面"},
        {"name": "哑巴生煎", "price": 25, "specialty": "生煎馒头"},
    ],
    "恩施": [
        {"name": "恩施土家腊味馆", "price": 70, "specialty": "土家腊肉"},
        {"name": "合渣馆", "price": 35, "specialty": "土家合渣"},
        {"name": "富硒土鸡汤锅", "price": 90, "specialty": "恩施富硒菜"},
        {"name": "恩施豆皮铺", "price": 20, "specialty": "恩施豆皮"},
    ],
}

LOCAL_HOTELS = {
    "成都": [
        {"name": "成都春熙路亚朵酒店", "price": 480, "specialty": "商圈连锁"},
        {"name": "成都宽窄巷子民宿", "price": 260, "specialty": "川西民居"},
    ],
    "杭州": [
        {"name": "杭州西湖雷迪森酒店", "price": 520, "specialty": "湖景"},
        {"name": "杭州河坊街民宿", "price": 280, "specialty": "老城韵味"},
    ],
    "北京": [
        {"name": "北京王府井希尔顿", "price": 650, "specialty": "市中心"},
        {"name": "北京南锣鼓巷四合院", "price": 380, "specialty": "胡同四合院"},
    ],
    "西安": [
        {"name": "西安钟楼亚朵酒店", "price": 420, "specialty": "钟楼商圈"},
        {"name": "西安回民街客栈", "price": 240, "specialty": "回坊风情"},
    ],
    "上海": [
        {"name": "上海外滩华尔道夫", "price": 1200, "specialty": "外滩江景"},
        {"name": "上海豫园精品酒店", "price": 480, "specialty": "老上海风情"},
    ],
    "重庆": [
        {"name": "重庆解放碑威斯汀", "price": 560, "specialty": "解放碑"},
        {"name": "重庆洪崖洞江景民宿", "price": 320, "specialty": "江景吊脚楼"},
    ],
    "南京": [
        {"name": "南京夫子庙秦淮人家", "price": 400, "specialty": "秦淮河畔"},
        {"name": "南京老门东民宿", "price": 260, "specialty": "金陵民居"},
    ],
    "广州": [
        {"name": "广州塔岭南东方酒店", "price": 500, "specialty": "珠江新城"},
        {"name": "广州北京路民宿", "price": 280, "specialty": "老广街坊"},
    ],
    "厦门": [
        {"name": "厦门鼓浪屿别墅酒店", "price": 450, "specialty": "海岛风情"},
        {"name": "厦门曾厝垵民宿", "price": 260, "specialty": "渔村文艺"},
    ],
    "武汉": [
        {"name": "武汉户部巷江景酒店", "price": 380, "specialty": "江滩夜景"},
        {"name": "武汉吉庆街民宿", "price": 230, "specialty": "市井烟火"},
    ],
    "深圳": [
        {"name": "深圳福田平安酒店", "price": 520, "specialty": "CBD"},
        {"name": "深圳欢乐海岸民宿", "price": 320, "specialty": "滨海休闲"},
    ],
    "苏州": [
        {"name": "苏州平江路园林酒店", "price": 460, "specialty": "园林意境"},
        {"name": "苏州山塘街民宿", "price": 280, "specialty": "水乡古镇"},
    ],
    "恩施": [
        {"name": "恩施大峡谷云居酒店", "price": 280, "specialty": "峡谷景观"},
        {"name": "恩施土家风情客栈", "price": 180, "specialty": "土家吊脚楼"},
    ],
}


def _match(city: str, table: dict):
    for key, items in table.items():
        if key in city or city in key:
            return items
    return None


def get_local_attractions(city: str) -> list:
    items = _match(city, LOCAL_ATTRACTIONS)
    return items if items else LOCAL_ATTRACTIONS.get("杭州", [])


def get_local_restaurants(city: str) -> list:
    items = _match(city, LOCAL_RESTAURANTS)
    if items:
        return items
    return [
        {"name": f"{city}本地风味餐厅", "price": 60, "specialty": "当地特色菜"},
        {"name": f"{city}人气小吃馆", "price": 30, "specialty": "地道小吃"},
        {"name": f"{city}家常菜馆", "price": 45, "specialty": "家常味"},
    ]


def get_local_hotels(city: str, budget: float) -> list:
    items = _match(city, LOCAL_HOTELS)
    if items:
        return items
    high = max(200, int(round(budget * 0.35 / 10) * 10))
    low = max(120, int(round(budget * 0.2 / 10) * 10))
    return [
        {"name": f"{city}特色精品酒店", "price": high, "specialty": "当地风情"},
        {"name": f"{city}舒适商务酒店", "price": low, "specialty": "性价比"},
    ]