import json
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st


APP_DIR = Path(__file__).resolve().parent
STATE_PATH = APP_DIR / "progress_state.json"

PHASE_ORDER = ["启动", "基础准则", "资产模块", "负债权益", "特殊事项", "报告模块", "高频主线", "专项训练", "冲刺"]

CHAPTER_ROWS = [
    ("基础准则", "总论", 2, 5, False, "会计基本假设|会计信息质量要求|会计要素|确认计量属性"),
    ("资产模块", "存货", 2, 7, False, "初始计量|发出计价|可变现净值|跌价准备"),
    ("资产模块", "固定资产", 3, 8, False, "初始计量|折旧|后续支出|处置与盘亏"),
    ("资产模块", "无形资产", 3, 7, False, "研发支出|使用寿命|摊销|处置"),
    ("资产模块", "投资性房地产", 3, 7, False, "成本模式|公允价值模式|转换|处置"),
    ("高频主线", "长期股权投资与合营安排", 5, 16, True, "初始计量|成本法|权益法|转换|合营安排"),
    ("资产模块", "资产减值", 4, 10, True, "减值迹象|可收回金额|资产组|商誉减值"),
    ("负债权益", "负债", 2, 5, False, "流动负债|非流动负债|应付债券|偿债安排"),
    ("负债权益", "职工薪酬", 3, 6, False, "短期薪酬|离职后福利|辞退福利|其他长期职工福利"),
    ("高频主线", "股份支付", 4, 10, True, "权益结算|现金结算|可行权条件|集团股份支付"),
    ("负债权益", "借款费用", 3, 7, False, "资本化条件|资本化期间|专门借款|一般借款"),
    ("负债权益", "或有事项", 3, 6, False, "预计负债|或有负债|或有资产|列报披露"),
    ("高频主线", "金融工具", 5, 18, True, "金融资产分类|摊余成本|公允价值变动|减值|套期会计"),
    ("高频主线", "租赁", 4, 12, True, "租赁识别|承租人计量|出租人分类|售后租回"),
    ("特殊事项", "持有待售的非流动资产、处置组和终止经营", 3, 6, False, "划分条件|计量|减值|列报"),
    ("负债权益", "所有者权益", 2, 4, False, "实收资本|资本公积|其他综合收益|留存收益"),
    ("高频主线", "收入、费用和利润", 5, 16, True, "五步法|履约义务|交易价格|合同成本|特殊交易"),
    ("特殊事项", "政府补助", 3, 6, False, "总额法|净额法|资产相关补助|收益相关补助"),
    ("高频主线", "所得税", 5, 14, True, "计税基础|暂时性差异|递延所得税|特殊事项"),
    ("特殊事项", "非货币性资产交换", 3, 6, False, "商业实质|公允价值计量|账面价值计量|多项资产交换"),
    ("特殊事项", "债务重组", 4, 8, True, "债权人处理|债务人处理|多方式组合|金融工具衔接"),
    ("报告模块", "外币折算", 4, 8, True, "记账本位币|外币交易|汇兑差额|外币报表折算"),
    ("报告模块", "财务报告", 4, 12, True, "资产负债表|利润表|现金流量表|所有者权益变动表|附注"),
    ("报告模块", "会计政策、会计估计及其变更和差错更正", 4, 9, True, "政策变更|估计变更|前期差错|追溯调整"),
    ("报告模块", "资产负债表日后事项", 3, 7, False, "调整事项|非调整事项|利润分配|披露"),
    ("高频主线", "企业合并", 5, 14, True, "同一控制|非同一控制|合并成本|商誉|反向购买"),
    ("高频主线", "合并财务报表", 5, 22, True, "合并范围|调整抵销|内部交易|少数股东权益|连续编报"),
    ("报告模块", "每股收益", 3, 6, False, "基本每股收益|稀释每股收益|重新计算|列报"),
    ("特殊事项", "公允价值计量", 3, 6, False, "估值技术|输入值层次|非金融资产|披露"),
    ("特殊事项", "政府及民间非营利组织会计", 3, 9, False, "政府会计要素|预算会计|财务会计|民非会计"),
]

EXTRA_TASKS = [
    ("setup-1", "启动", "规划", "备考系统", "建立个人资料库与错题本", "准备教材、大纲、近年真题、准则索引、错题字段：题源、知识点、错误原因、重做日期。", 2, 2, False, ["资料", "错题本"]),
    ("setup-2", "启动", "规划", "备考系统", "完成一次诊断测试", "限时完成一套客观题与一题综合题，标记薄弱章节，后续权重可按个人情况调整。", 3, 3, False, ["诊断", "限时"]),
    ("method-1", "专项训练", "复盘", "跨章节方法", "整理核心分录总表", "按资产、负债权益、收入所得税、合并四条线汇总会计处理，形成可默写版本。", 4, 6, True, ["分录", "默写"]),
    ("method-2", "专项训练", "复盘", "跨章节方法", "整理易混判断清单", "覆盖政策变更与估计变更、调整事项与非调整事项、金融资产分类、收入总额法净额法等。", 4, 5, True, ["易混点", "判断"]),
    ("method-3", "专项训练", "做题", "客观题专项", "完成选择题专项 600 题", "按章节滚动做题，每 100 题复盘一次错误原因，避免只刷正确率。", 4, 18, True, ["选择题", "错题"]),
    ("method-4", "专项训练", "做题", "计算分析专项", "完成计算分析题专项 20 题", "重点覆盖借款费用、股份支付、所得税、租赁、金融工具、非货币性资产交换和债务重组。", 4, 16, True, ["计算分析题"]),
    ("method-5", "专项训练", "做题", "综合题专项", "完成综合题专项 12 题", "重点覆盖长投、企业合并、合并报表、收入、所得税、财务报告的跨章节组合。", 5, 24, True, ["综合题", "跨章节"]),
    ("exam-1", "冲刺", "机考", "机考适应", "熟悉机考模拟系统", "练习计算器、复制粘贴、主观题录入、标记题目和时间分配。", 2, 2, False, ["机考", "工具"]),
    ("exam-2", "冲刺", "模考", "全真模考", "全真模考 1：建立时间基线", "180 分钟完整作答，记录选择题、计算分析题、综合题各模块耗时。", 4, 5, True, ["模考", "限时"]),
    ("exam-3", "冲刺", "复盘", "全真模考", "模考 1 深度复盘", "把失分拆成不会、审题、计算、表达、时间不足五类，回补到章节任务。", 4, 4, True, ["复盘"]),
    ("exam-4", "冲刺", "模考", "全真模考", "全真模考 2：提高主观题速度", "主观题先列处理路径再写分录，检查是否能留下 15 分钟回看。", 4, 5, True, ["主观题", "速度"]),
    ("exam-5", "冲刺", "复盘", "全真模考", "模考 2 深度复盘", "抽取三类反复错误，补做同类题并更新易混判断清单。", 4, 4, True, ["复盘", "错题"]),
    ("exam-6", "冲刺", "模考", "全真模考", "全真模考 3：压测综合题", "优先训练合并报表、企业合并、收入所得税组合题的作答顺序。", 5, 5, True, ["综合题"]),
    ("exam-7", "冲刺", "复盘", "全真模考", "模考 3 深度复盘", "复盘综合题标准答案结构，固化抵销、调整、列报的答题模板。", 5, 5, True, ["综合题", "模板"]),
    ("exam-8", "冲刺", "模考", "全真模考", "全真模考 4：考前稳定性", "按真实考试时间段作答，控制休息和审题节奏。", 4, 5, False, ["稳定性"]),
    ("final-1", "冲刺", "复盘", "考前回炉", "考前 7 天错题回炉", "只看高频错题、错因卡片和核心分录，不再扩展新资料。", 4, 10, True, ["错题", "分录"]),
    ("final-2", "冲刺", "复盘", "考前回炉", "考前 3 天大纲扫盲", "逐章核对是否存在完全未见过的概念，优先补齐政府会计、公允价值、每股收益等边角章节。", 3, 6, False, ["扫盲"]),
]


def round_half(value: float) -> float:
    return max(0.5, round(value * 2) / 2)


def make_task(id_, phase, type_, chapter, title, desc, difficulty, hours, hot, topics):
    weight = round(hours * (0.75 + difficulty * 0.25) * (1.18 if hot else 1), 2)
    return {
        "id": id_,
        "phase": phase,
        "type": type_,
        "chapter": chapter,
        "title": title,
        "desc": desc,
        "difficulty": difficulty,
        "hours": hours,
        "hot": hot,
        "topics": topics,
        "weight": weight,
    }


def build_tasks():
    tasks = []
    for no, (phase, title, difficulty, hours, hot, topic_text) in enumerate(CHAPTER_ROWS, start=1):
        topics = topic_text.split("|")
        base = f"ch-{no:02d}"
        objective_count = 80 if difficulty >= 5 else 60 if difficulty >= 4 else 45 if difficulty >= 3 else 30
        tasks.extend(
            [
                make_task(base + "-map", phase, "知识点", title, f"{no}. {title}：框架与大纲口径", f"建立本章思维导图，覆盖 {'、'.join(topics)}，标记确认、计量、列报三个层次。", max(1, difficulty - 1), round_half(hours * 0.22), hot, topics),
                make_task(base + "-entries", phase, "知识点", title, f"{no}. {title}：核心分录与判断", f"整理本章分录、计算口径和易错判断，至少能口述 {'、'.join(topics[:3])} 的处理路径。", difficulty, round_half(hours * 0.24), hot, topics),
                make_task(base + "-mcq", phase, "做题", title, f"{no}. {title}：客观题 {objective_count} 题", "限时完成单选、多选和判断型题目，错题必须写出错误原因和对应考点。", difficulty, round_half(hours * 0.26), hot, ["客观题", *topics[:3]]),
                make_task(base + "-case", phase, "做题", title, f"{no}. {title}：{'计算分析/综合题' if hot else '计算分析题'}训练", "完成本章与其他章节组合的主观题，重点练习条件识别、金额计算、分录表达和列报影响。" if hot else "完成本章典型计算题或小案例，训练从题干提取条件并写出规范分录。", min(5, difficulty + (0 if hot else 1)), round_half(hours * 0.28), hot, ["主观题", *topics[:3]]),
            ]
        )
        if hot:
            tasks.append(make_task(base + "-integrated", "专项训练", "复盘", title, f"{no}. {title}：跨章节串联复盘", "把本章与财务报告、所得税、合并报表或金融工具等章节串联，整理一页答题路径。", 5, max(3, round_half(hours * 0.22)), True, ["跨章节", *topics[:3]]))

    tasks.extend(make_task(*row) for row in EXTRA_TASKS)
    return sorted(tasks, key=lambda item: (PHASE_ORDER.index(item["phase"]), item["id"]))


TASKS = build_tasks()
TASK_MAP = {task["id"]: task for task in TASKS}
DEFAULT_STATE = {"completed": {}, "sessions": [], "settings": {"exam_date": "2026-08-29"}}


def load_state():
    if STATE_PATH.exists():
        try:
            loaded = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            loaded = {}
    else:
        loaded = {}
    return {
        "completed": loaded.get("completed", {}),
        "sessions": loaded.get("sessions", []),
        "settings": {**DEFAULT_STATE["settings"], **loaded.get("settings", {})},
    }


def save_state():
    STATE_PATH.write_text(json.dumps(st.session_state.progress_state, ensure_ascii=False, indent=2), encoding="utf-8")


def total_weight(tasks):
    return sum(task["weight"] for task in tasks)


def completion_summary():
    completed_ids = set(st.session_state.progress_state["completed"])
    done_tasks = [task for task in TASKS if task["id"] in completed_ids]
    all_weight = total_weight(TASKS)
    done_weight = total_weight(done_tasks)
    return {
        "done_tasks": done_tasks,
        "progress": done_weight / all_weight * 100 if all_weight else 0,
        "done_hours": sum(task["hours"] for task in done_tasks),
        "total_hours": sum(task["hours"] for task in TASKS),
        "done_weight": done_weight,
        "total_weight": all_weight,
    }


def build_daily(summary):
    daily = defaultdict(lambda: {"date": "", "weight": 0.0, "hours": 0.0, "minutes": 0, "percent": 0.0})
    for task_id, record in st.session_state.progress_state["completed"].items():
        task = TASK_MAP.get(task_id)
        if not task:
            continue
        key = record.get("completed_at", "")[:10]
        if not key:
            continue
        daily[key]["date"] = key
        daily[key]["weight"] += task["weight"]
        daily[key]["hours"] += task["hours"]
    for session in st.session_state.progress_state["sessions"]:
        key = session["date"]
        daily[key]["date"] = key
        daily[key]["minutes"] += int(session["minutes"])
    for item in daily.values():
        item["percent"] = item["weight"] / summary["total_weight"] * 100 if summary["total_weight"] else 0
    return dict(sorted(daily.items()))


def date_range(days):
    today = date.today()
    return [(today - timedelta(days=offset)).isoformat() for offset in range(days - 1, -1, -1)]


def render_header(summary):
    st.title("CPA 会计备考进度台")
    st.caption("按大纲章节、专项做题、模考冲刺拆解任务；总进度按难度和预计工作量加权计算。")
    st.progress(min(summary["progress"] / 100, 1.0), text=f"总进度 {summary['progress']:.1f}%")
    exam_date = datetime.strptime(st.session_state.progress_state["settings"]["exam_date"], "%Y-%m-%d").date()
    days_left = (exam_date - date.today()).days
    required = max(0, 100 - summary["progress"]) / max(1, days_left)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("已完成任务", f"{len(summary['done_tasks'])} / {len(TASKS)}")
    col2.metric("估算工时", f"{summary['done_hours']:.1f}h / {summary['total_hours']:.1f}h")
    col3.metric("剩余天数", f"{days_left} 天")
    col4.metric("所需日均进度", f"{required:.2f}%")


def render_sidebar():
    st.sidebar.header("控制台")
    exam_date = st.sidebar.date_input("目标考试日", value=datetime.strptime(st.session_state.progress_state["settings"]["exam_date"], "%Y-%m-%d").date())
    st.session_state.progress_state["settings"]["exam_date"] = exam_date.isoformat()

    query = st.sidebar.text_input("搜索", placeholder="章节、任务、考点")
    phase = st.sidebar.selectbox("阶段", ["全部", *PHASE_ORDER])
    type_ = st.sidebar.selectbox("类型", ["全部", *sorted({task["type"] for task in TASKS})])
    difficulty = st.sidebar.selectbox("难度", ["全部", "1", "2", "3", "4", "5"])
    unfinished_only = st.sidebar.checkbox("只看未完成", value=False)

    st.sidebar.download_button(
        "导出进度 JSON",
        json.dumps(st.session_state.progress_state, ensure_ascii=False, indent=2),
        file_name=f"cpa-accounting-progress-{date.today().isoformat()}.json",
        mime="application/json",
    )
    uploaded = st.sidebar.file_uploader("导入进度 JSON", type=["json"])
    if uploaded and st.sidebar.button("确认导入"):
        st.session_state.progress_state = {**DEFAULT_STATE, **json.loads(uploaded.read().decode("utf-8"))}
        save_state()
        st.rerun()
    if st.sidebar.button("重置全部进度", type="secondary"):
        st.session_state.progress_state = json.loads(json.dumps(DEFAULT_STATE))
        save_state()
        st.rerun()

    save_state()
    return query, phase, type_, difficulty, unfinished_only


def filter_tasks(query, phase, type_, difficulty, unfinished_only):
    query = query.strip().lower()
    completed = st.session_state.progress_state["completed"]
    result = []
    for task in TASKS:
        text = " ".join([task["title"], task["desc"], task["chapter"], task["phase"], task["type"], *task["topics"]]).lower()
        if query and query not in text:
            continue
        if phase != "全部" and task["phase"] != phase:
            continue
        if type_ != "全部" and task["type"] != type_:
            continue
        if difficulty != "全部" and str(task["difficulty"]) != difficulty:
            continue
        if unfinished_only and task["id"] in completed:
            continue
        result.append(task)
    return result


def render_tasks(tasks):
    groups = defaultdict(list)
    for task in tasks:
        groups[(task["phase"], task["chapter"])].append(task)
    for (phase, chapter), items in groups.items():
        done_weight = total_weight([task for task in items if task["id"] in st.session_state.progress_state["completed"]])
        group_weight = total_weight(items)
        title = f"{phase} · {chapter} · {done_weight / group_weight * 100 if group_weight else 0:.0f}%"
        with st.expander(title, expanded=True):
            for task in items:
                done = task["id"] in st.session_state.progress_state["completed"]
                cols = st.columns([0.08, 0.72, 0.2])
                checked = cols[0].checkbox("完成", value=done, key=f"done_{task['id']}", label_visibility="collapsed")
                if checked != done:
                    if checked:
                        st.session_state.progress_state["completed"][task["id"]] = {"completed_at": datetime.now().isoformat(timespec="seconds")}
                    else:
                        st.session_state.progress_state["completed"].pop(task["id"], None)
                    save_state()
                    st.rerun()
                tags = ["高频" if task["hot"] else "", "高难" if task["difficulty"] >= 4 else "", *task["topics"][:4]]
                cols[1].markdown(f"**{task['title']}**  \n{task['desc']}  \n`{task['type']}` " + " ".join(f"`{tag}`" for tag in tags if tag))
                cols[2].metric("进度点", f"{task['weight']:.1f}", f"{task['hours']:.1f}h · 难度{task['difficulty']}", delta_color="off")


def render_timeline(summary):
    daily = build_daily(summary)
    range_label = st.segmented_control("时间范围", ["近 14 天", "近 30 天", "全部"], default="近 14 天")
    if range_label == "全部":
        keys = list(daily)
    else:
        keys = date_range(14 if range_label == "近 14 天" else 30)
    rows = [daily.get(key, {"date": key, "weight": 0, "hours": 0, "minutes": 0, "percent": 0}) for key in keys]
    df = pd.DataFrame(rows)
    last7 = [daily.get(key, {"weight": 0, "hours": 0, "minutes": 0, "percent": 0}) for key in date_range(7)]
    week_gain = sum(item["percent"] for item in last7)
    logged_hours = sum(item["minutes"] for item in last7) / 60
    estimated_hours = sum(item["hours"] for item in last7)
    denominator = logged_hours or estimated_hours
    speed = week_gain / denominator if denominator else 0
    plan_weight_per_hour = summary["total_weight"] / summary["total_hours"] if summary["total_hours"] else 0
    recent_weight_per_hour = sum(item["weight"] for item in last7) / denominator if denominator else 0
    col1, col2, col3 = st.columns(3)
    col1.metric("近 7 天进度", f"{week_gain:.2f}%")
    col2.metric("进度/小时", f"{speed:.2f}%")
    col3.metric("难度校正指数", f"{recent_weight_per_hour / plan_weight_per_hour if plan_weight_per_hour else 0:.2f}")
    if not df.empty:
        st.bar_chart(df, x="date", y="percent")

    with st.form("session_form", clear_on_submit=True):
        col1, col2, col3 = st.columns([0.22, 0.2, 0.58])
        session_date = col1.date_input("学习日期", value=date.today())
        minutes = col2.number_input("学习分钟", min_value=1, step=5)
        note = col3.text_input("备注", placeholder="例如：合并报表错题")
        submitted = st.form_submit_button("记录学习时长")
        if submitted:
            st.session_state.progress_state["sessions"].append({"date": session_date.isoformat(), "minutes": int(minutes), "note": note})
            save_state()
            st.rerun()
    if st.session_state.progress_state["sessions"]:
        st.dataframe(pd.DataFrame(st.session_state.progress_state["sessions"]), use_container_width=True, hide_index=True)


def render_basis():
    st.markdown(
        """
        **编排依据**

        章节来自中注协 2026 年专业阶段《会计》考试大纲；题型按专业阶段常见的选择题、计算分析题、综合题组织。
        高频权重基于历年备考中常见主观题组合：长投、金融工具、收入、所得税、企业合并、合并财务报表、租赁、股份支付、财务报告等。

        官方大纲 PDF：<https://www.cicpa.org.cn/xxfb/tzgg/202603/W020260304555799366109.pdf>
        """
    )


def main():
    st.set_page_config(page_title="CPA 会计备考进度台", page_icon="📊", layout="wide")
    if "progress_state" not in st.session_state:
        st.session_state.progress_state = load_state()
    filters = render_sidebar()
    summary = completion_summary()
    render_header(summary)
    tab_tasks, tab_timeline, tab_basis = st.tabs(["任务清单", "时间轴速率", "编排依据"])
    with tab_tasks:
        render_tasks(filter_tasks(*filters))
    with tab_timeline:
        render_timeline(summary)
    with tab_basis:
        render_basis()


if __name__ == "__main__":
    main()
