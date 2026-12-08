"""初始化点位数据。

运行方式（在 backend 目录下）：
    python scripts/init_data.py

说明：
1. 经纬度为 GCJ-02 坐标，2026-12 起以高德 POI 检索结果校准；
2. 八大山人纪念馆、小平小道陈列馆两处高德无收录，坐标沿用示意值，描述中已注明；
3. 开放时间、门票与人均为整理参考，出行前以官方公示为准；
4. 前 16 条顺序保持不变，保证已有路线引用的 poi_id 不漂移。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import Base, SessionLocal, engine  # noqa: E402
from app.models import POI  # noqa: E402

RAW_POIS = [
    {
        "name": "滕王阁", "type": "spot", "district": "东湖区",
        "address": "仿古街58号", "longitude": 115.881197, "latitude": 28.681332,
        "description": "江南三大名楼之一，因《滕王阁序》闻名，登阁可俯瞰赣江与红谷滩天际线。",
        "open_time": "08:00 - 22:00", "stay_minutes": 90, "ticket": "门票 ¥50",
    },
    {
        "name": "秋水广场", "type": "spot", "district": "红谷滩区",
        "address": "赣江中大道", "longitude": 115.864475, "latitude": 28.685675,
        "description": "赣江西岸滨江广场，音乐喷泉与灯光秀是夜间看点，与滕王阁隔江相望。",
        "open_time": "全天开放", "stay_minutes": 60,
    },
    {
        "name": "江西省博物馆", "type": "spot", "district": "红谷滩区",
        "address": "赣江北大道698号", "longitude": 115.881823, "latitude": 28.705900,
        "description": "江西最大的综合性博物馆，海昏侯墓出土文物与江西古代文明展为常设重点。",
        "open_time": "09:00 - 17:00（周一闭馆）", "stay_minutes": 120,
        "ticket": "免费预约",
    },
    {
        "name": "八一广场", "type": "spot", "district": "东湖区",
        "address": "八一大道317号", "longitude": 115.904477, "latitude": 28.673856,
        "description": "南昌城市中心地标，八一南昌起义纪念塔矗立于此，周边为商业与地铁枢纽。",
        "open_time": "全天开放", "stay_minutes": 40,
    },
    {
        "name": "八一起义纪念馆", "type": "spot", "district": "西湖区",
        "address": "中山路380号", "longitude": 115.889435, "latitude": 28.674670,
        "description": "依托起义总指挥部旧址建立，系统展示八一南昌起义的历史与人物，开放状态以官方公告为准。",
        "open_time": "09:00 - 17:30（周一闭馆）", "stay_minutes": 75, "ticket": "免费",
    },
    {
        "name": "万寿宫历史文化街区", "type": "leisure", "district": "西湖区",
        "address": "中山路", "longitude": 115.887019, "latitude": 28.674121,
        "description": "赣派建筑历史街区，非遗文创、特色小吃与夜景逛购集中，适合傍晚后游览。",
        "open_time": "10:00 - 22:00", "stay_minutes": 90,
    },
    {
        "name": "绳金塔", "type": "spot", "district": "西湖区",
        "address": "绳金塔街1号", "longitude": 115.899890, "latitude": 28.660962,
        "description": "南昌老城千年古塔，塔下街区集中本地小吃，夜间人气较高。",
        "open_time": "09:00 - 21:00", "stay_minutes": 60,
    },
    {
        "name": "八一公园", "type": "spot", "district": "东湖区",
        "address": "民德路106号", "longitude": 115.897626, "latitude": 28.678562,
        "description": "市中心老牌公园，东湖、亭廊与花木构成市民日常休闲空间。",
        "open_time": "全天开放", "stay_minutes": 45,
    },
    {
        "name": "天香园", "type": "spot", "district": "青山湖区",
        "address": "青山湖南大道333号", "longitude": 115.956298, "latitude": 28.653498,
        "description": "城市湿地与候鸟栖息地，盆景园和鹭鸟群是主要看点。",
        "open_time": "08:00 - 17:30", "stay_minutes": 90, "ticket": "门票 ¥40",
    },
    {
        "name": "青山湖风景区", "type": "spot", "district": "东湖区",
        "address": "湖滨西路1号", "longitude": 115.932502, "latitude": 28.702448,
        "description": "青山湖西岸滨水景区，绿道适合骑行散步，傍晚湖面视野开阔。",
        "open_time": "全天开放", "stay_minutes": 60,
    },
    {
        "name": "八大山人纪念馆", "type": "spot", "district": "青云谱区",
        "address": "青云谱路269号", "longitude": 115.910000, "latitude": 28.605000,
        "description": "建于青云谱道院旧址，纪念明末清初写意画大师朱耷。坐标为示意值，出行前请核对。",
        "open_time": "09:00 - 17:00（周一闭馆）", "stay_minutes": 80, "ticket": "免费",
    },
    {
        "name": "小平小道陈列馆", "type": "spot", "district": "新建区",
        "address": "望城街道", "longitude": 115.780000, "latitude": 28.690000,
        "description": "邓小平同志1969至1973年在南昌劳动期间走过的小道，现为陈列馆。坐标为示意值，出行前请核对。",
        "open_time": "09:00 - 17:00", "stay_minutes": 60, "ticket": "免费",
    },
    {
        "name": "南昌瓦罐汤（珠宝街店）", "type": "food", "district": "西湖区",
        "address": "珠宝街81号", "longitude": 115.890382, "latitude": 28.672113,
        "description": "南昌街头常见的瓦罐煨汤老店，配拌粉是本地经典早餐组合。",
        "open_time": "06:00 - 20:00", "stay_minutes": 40, "cost": "人均 ¥20 - 35",
    },
    {
        "name": "豫章大老五汤店（大士院店）", "type": "food", "district": "东湖区",
        "address": "大士院95号", "longitude": 115.883680, "latitude": 28.685010,
        "description": "大士院老字号汤店，瓦罐汤、拌粉与白糖糕是常点组合。",
        "open_time": "06:00 - 20:30", "stay_minutes": 40, "cost": "人均 ¥20 - 35",
    },
    {
        "name": "汪山土库", "type": "spot", "district": "新建区",
        "address": "大塘坪乡汪山岗", "longitude": 115.911006, "latitude": 29.010144,
        "description": "清代赣派民居建筑群，砖木石三雕精细，有“江南小朝廷”之称。",
        "open_time": "09:00 - 17:00", "stay_minutes": 90, "cost": "门票约 ¥40",
    },
    {
        "name": "洪崖丹井", "type": "spot", "district": "新建区",
        "address": "湾里管理局洪崖路与紫清路交叉口", "longitude": 115.728349, "latitude": 28.728172,
        "description": "梅岭脚下的溪谷景区，相传为伶伦炼丹处，存摩崖石刻与瀑布。",
        "open_time": "08:30 - 17:30", "stay_minutes": 90, "cost": "门票约 ¥30",
    },
    {
        "name": "南昌之星游乐园", "type": "spot", "district": "红谷滩区",
        "address": "赣江南大道1号", "longitude": 115.849862, "latitude": 28.655084,
        "description": "赣江畔游乐园，摩天轮曾为城市地标，园区含多项游乐设施。",
        "open_time": "09:00 - 22:00", "stay_minutes": 90, "ticket": "项目另计",
    },
    {
        "name": "南昌汉代海昏侯国遗址博物馆", "type": "spot", "district": "新建区",
        "address": "大塘坪乡X043县道", "longitude": 115.939837, "latitude": 29.030113,
        "description": "展示海昏侯刘贺墓出土金器、简牍与车马器，是国内重要考古遗址博物馆。",
        "open_time": "09:00 - 17:00（周一闭馆）", "stay_minutes": 150, "ticket": "门票 ¥60",
    },
    {
        "name": "佑民寺", "type": "spot", "district": "东湖区",
        "address": "民德路181号", "longitude": 115.896865, "latitude": 28.682202,
        "description": "南昌老城著名寺院，始建于南朝，寺内铜佛与古建为看点。",
        "open_time": "08:00 - 17:00", "stay_minutes": 40, "ticket": "免费",
    },
    {
        "name": "象湖湿地公园", "type": "spot", "district": "西湖区",
        "address": "芳湖路", "longitude": 115.889755, "latitude": 28.624243,
        "description": "象湖西岸城市湿地公园，环湖步道与亲水栈道适合慢行。",
        "open_time": "全天开放", "stay_minutes": 60,
    },
    {
        "name": "艾溪湖森林湿地公园", "type": "spot", "district": "青山湖区",
        "address": "艾溪湖东路", "longitude": 115.990201, "latitude": 28.689605,
        "description": "城东大型湿地公园，樱花岛、环湖绿道与候鸟栖息地为特色。",
        "open_time": "全天开放", "stay_minutes": 90,
    },
    {
        "name": "梅岭生态旅游度假区", "type": "spot", "district": "新建区",
        "address": "052县道", "longitude": 115.720587, "latitude": 28.810114,
        "description": "南昌西郊山地度假区，狮子峰、洪崖丹井等景点分布其间。",
        "open_time": "08:00 - 17:30", "stay_minutes": 180, "ticket": "分区售票",
    },
    {
        "name": "南昌动物园", "type": "spot", "district": "西湖区",
        "address": "桃花南路1288号", "longitude": 115.877513, "latitude": 28.632217,
        "description": "桃花南路综合动物园，含大熊猫馆、水族馆与动物展区。",
        "open_time": "08:30 - 17:00", "stay_minutes": 120, "ticket": "门票 ¥50",
    },
    {
        "name": "南昌舰主题园", "type": "spot", "district": "红谷滩区",
        "address": "赣江北大道", "longitude": 115.889146, "latitude": 28.719474,
        "description": "以退役的南昌舰为核心的水上国防教育基地，可登舰参观。",
        "open_time": "09:00 - 17:00", "stay_minutes": 75, "ticket": "门票 ¥50",
    },
    {
        "name": "杏花楼", "type": "spot", "district": "东湖区",
        "address": "南湖路34号", "longitude": 115.894609, "latitude": 28.681531,
        "description": "南湖之畔的明清风格楼阁，与佑民寺、八一公园同属老城游览带。",
        "open_time": "09:00 - 17:00", "stay_minutes": 30, "ticket": "免费",
    },
    {
        "name": "周真真南昌粉面（豫章店）", "type": "food", "district": "东湖区",
        "address": "阳明路279号", "longitude": 115.890179, "latitude": 28.688515,
        "description": "南昌连锁粉面馆，拌粉、汤粉与瓦罐汤组合出餐快，适合早餐。",
        "open_time": "06:30 - 20:30", "stay_minutes": 30, "cost": "人均 ¥15 - 25",
    },
    {
        "name": "小柴米·传统江西菜（万寿宫店）", "type": "food", "district": "西湖区",
        "address": "船山路322号", "longitude": 115.888531, "latitude": 28.671043,
        "description": "主打传统江西菜的连锁餐厅，藜蒿炒腊肉、啤酒鸭等菜品齐备。",
        "open_time": "11:00 - 21:00", "stay_minutes": 70, "cost": "人均 ¥60 - 90",
    },
    {
        "name": "铁头烧菜馆（立新路店）", "type": "food", "district": "新建区",
        "address": "立新路12号", "longitude": 115.823643, "latitude": 28.689060,
        "description": "新建区人气南昌菜馆，以重油重辣的家常烧菜为主。",
        "open_time": "11:00 - 21:00", "stay_minutes": 70, "cost": "人均 ¥50 - 70",
    },
    {
        "name": "季季红火锅（地铁大厦天虹店）", "type": "food", "district": "红谷滩区",
        "address": "丰和中大道818号", "longitude": 115.851268, "latitude": 28.683351,
        "description": "江西本土火锅连锁，鸳鸯锅与自助调料台适合多人聚餐。",
        "open_time": "10:30 - 22:00", "stay_minutes": 90, "cost": "人均 ¥70 - 100",
    },
    {
        "name": "味福记·江西小炒（万象汇店）", "type": "food", "district": "青山湖区",
        "address": "高新大道1918号", "longitude": 115.959735, "latitude": 28.675829,
        "description": "江西小炒与南昌小吃集合店，适合一次尝多种本地菜。",
        "open_time": "10:30 - 21:30", "stay_minutes": 70, "cost": "人均 ¥60 - 80",
    },
    {
        "name": "千百味红餐厅（绿地双子塔总店）", "type": "food", "district": "红谷滩区",
        "address": "红谷中大道998号", "longitude": 115.854975, "latitude": 28.685227,
        "description": "红谷滩正餐餐厅，以非遗江西菜和宴请场景为主。",
        "open_time": "11:00 - 21:00", "stay_minutes": 80, "cost": "人均 ¥80 - 120",
    },
    {
        "name": "699文化创意园", "type": "leisure", "district": "青山湖区",
        "address": "上海路699号", "longitude": 115.942702, "latitude": 28.665630,
        "description": "由老厂房改造的文创园区，餐饮、展览与演出空间集中。",
        "open_time": "10:00 - 22:00", "stay_minutes": 60,
    },
    {
        "name": "99樟树林文创园", "type": "leisure", "district": "东湖区",
        "address": "佘山路66号", "longitude": 115.916573, "latitude": 28.697129,
        "description": "老工业厂区改造的文化生活公园，适合夜间散步与拍照。",
        "open_time": "10:00 - 22:00", "stay_minutes": 60,
    },
    {
        "name": "胜利路步行街", "type": "leisure", "district": "东湖区",
        "address": "胜利路", "longitude": 115.888103, "latitude": 28.678755,
        "description": "南昌老牌商业步行街，连接中山路与八一广场商圈。",
        "open_time": "10:00 - 22:00", "stay_minutes": 60,
    },
    {
        "name": "南昌站", "type": "facility", "district": "青山湖区",
        "address": "二七南路213号", "longitude": 115.919876, "latitude": 28.661832,
        "description": "南昌主要铁路客运站之一，位于老城东部，地铁2号线接驳。",
        "open_time": "全天开放",
    },
    {
        "name": "南昌西站", "type": "facility", "district": "红谷滩区",
        "address": "西站大街1号", "longitude": 115.792938, "latitude": 28.622886,
        "description": "高铁主要到发站，地铁2号线直达市区。",
        "open_time": "全天开放",
    },
    {
        "name": "昌北国际机场", "type": "facility", "district": "新建区",
        "address": "昌北机场T2航站楼", "longitude": 115.916925, "latitude": 28.858925,
        "description": "南昌昌北国际机场T2航站楼，机场大巴与地铁接驳市区。",
        "open_time": "全天开放",
    },
]


def init(db=None):
    """幂等写入初始点位。

    参数 db 用于测试注入会话；不传时自行建表并新建会话。
    返回本次写入条数，表非空时返回 0（重复执行不会产生脏数据）。
    """
    owns_session = db is None
    if owns_session:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
    try:
        if db.query(POI).count() > 0:
            print("点位表非空，跳过初始化")
            return 0
        for row in RAW_POIS:
            db.add(POI(**row, status=1))
        db.commit()
        print(f"已写入 {len(RAW_POIS)} 个点位")
        return len(RAW_POIS)
    finally:
        if owns_session:
            db.close()


if __name__ == "__main__":
    init()
