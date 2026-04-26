import os
import json
from pathlib import Path
from typing import Optional

from zhixue_objects_client import ZhixueParentReportClient, normalize_level_name


def safe_filename(name: str) -> str:
    """
    简单清理文件名中的非法字符。
    """
    invalid_chars = '<>:"/\\|?*'
    for ch in invalid_chars:
        name = name.replace(ch, "_")
    return name.strip() or "untitled"


def save_json(path: Path, data):
    """
    保存 JSON 文件。
    dataclass 对象无法直接 json.dumps，所以这里优先保存 .raw。
    """
    path.parent.mkdir(parents=True, exist_ok=True)

    if hasattr(data, "raw"):
        data = data.raw

    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_env_file(path: Path = Path(".env")) -> None:
    """
    轻量读取 .env 文件，不覆盖已经存在的环境变量。
    """
    if not path.exists():
        return

    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")

        if key and key not in os.environ:
            os.environ[key] = value


def format_optional_percent(value: Optional[float]) -> str:
    return f"{value:.1f}%" if value is not None else "N/A"


def estimated_rank_to_dict(estimated) -> dict:
    return {
        "scope_code": estimated.scope_code,
        "scope_name": estimated.scope_name,
        "level": estimated.level,
        "offset": estimated.offset,
        "frontend_left": estimated.frontend_left,
        "percentile": estimated.percentile,
        "stat_total_num": estimated.stat_total_num,
        "total_num": estimated.total_num,
        "used_total_num": estimated.used_total_num,
        "estimated_rank": estimated.estimated_rank,
        "best_percentile": estimated.best_percentile,
        "worst_percentile": estimated.worst_percentile,
        "show_low_bound": estimated.show_low_bound,
        "show_upper_bound": estimated.show_upper_bound,
        "confidence": estimated.confidence,
        "note": estimated.note,
    }


VALID_SCOPE_CODES = {"clazz", "grade", "union"}


def collect_trend_estimated_ranks(trend, expected_level: Optional[str] = None):
    estimates = []
    normalized_expected_level = normalize_level_name(expected_level)
    for series in trend.series_list:
        estimated = series.estimate_current_rank()
        if estimated is None:
            continue
        if estimated.scope_code not in VALID_SCOPE_CODES:
            continue
        if normalized_expected_level and estimated.level != normalized_expected_level:
            continue
        estimates.append(estimated)
    return estimates


def print_trend_estimated_ranks(
    trend,
    title="趋势排位预估",
    expected_level: Optional[str] = None,
):
    estimates = collect_trend_estimated_ranks(trend, expected_level=expected_level)
    if not estimates:
        normalized_expected_level = normalize_level_name(expected_level)
        print(f"\n========== {title} ==========")
        if normalized_expected_level:
            print(
                "未输出排位预估：趋势接口中的等级/口径信息与当前报告页等级不一致，"
                "或缺少 clazz/grade/union 统计口径。"
            )
        else:
            print("未输出排位预估：趋势接口缺少可用于估算的 clazz/grade/union 统计口径。")
        return []

    print(f"\n========== {title} ==========")
    for estimated in estimates:
        scope_label = estimated.scope_name or estimated.scope_code or "未知口径"
        rank_text = (
            f"约第{estimated.estimated_rank}名"
            if estimated.estimated_rank is not None
            else "N/A"
        )
        print(
            f"[{scope_label}] "
            f"等级={estimated.level or 'N/A'} "
            f"offset={estimated.offset if estimated.offset is not None else 'N/A'} "
            f"left={format_optional_percent(estimated.frontend_left)} "
            f"约前{format_optional_percent(estimated.percentile)} "
            f"人数={estimated.used_total_num if estimated.used_total_num is not None else 'N/A'} "
            f"估算名次={rank_text}"
        )

    print(
        "说明：结果根据智学网等级与 offset 估算，不是官方排名；"
        "选考科目的 totalNum/statTotalNum 是否为该口径下当前科目人数仍需确认。"
    )
    return estimates


def choose_exam(exams):
    """
    让用户选择考试。
    """
    if not exams:
        raise RuntimeError("没有获取到考试列表")

    print("\n可用考试列表：")
    for idx, exam in enumerate(exams, start=1):
        print(f"{idx}. {exam.exam_name} | {exam.exam_id}")

    while True:
        value = input("\n请输入考试序号，默认 1：").strip()

        if not value:
            return exams[0]

        if value.isdigit():
            index = int(value)
            if 1 <= index <= len(exams):
                return exams[index - 1]

        print("输入无效，请重新输入。")


def choose_subject(report):
    """
    让用户选择科目。
    """
    if not report.paper_list:
        raise RuntimeError("该考试没有获取到科目信息")

    print("\n科目列表：")
    for idx, paper in enumerate(report.paper_list, start=1):
        assign_text = "赋分" if paper.has_assign_score else "原始分"
        print(
            f"{idx}. {paper.subject_name} "
            f"| subjectCode={paper.subject_code} "
            f"| paperId={paper.paper_id} "
            f"| 原始分={paper.raw_score} "
            f"| 显示分={paper.display_score} "
            f"| {assign_text}"
        )

    while True:
        value = input("\n请输入科目序号，默认 1：").strip()

        if not value:
            return report.paper_list[0]

        if value.isdigit():
            index = int(value)
            if 1 <= index <= len(report.paper_list):
                return report.paper_list[index - 1]

        print("输入无效，请重新输入。")


def confirm_continue(prompt: str = "\n是否继续查询其他考试/科目？[Y/n]：") -> bool:
    """
    询问用户是否继续。
    """
    while True:
        value = input(prompt).strip().lower()

        if not value or value in {"y", "yes", "是", "继续"}:
            return True

        if value in {"n", "no", "否", "退出", "q", "quit", "exit"}:
            return False

        print("输入无效，请输入 y 继续，或 n 退出。")


def print_user_info(user):
    print("\n========== 用户信息 ==========")
    print(f"用户名称：{user.user_name}")
    print(f"用户 ID：{user.user_id}")
    print(f"学校：{user.school_name}")
    print(f"学校 ID：{user.school_id}")
    print(f"年级代码：{user.grade_code}")

    if user.children:
        print("\n绑定学生：")
        for child in user.children:
            current = "当前" if child.current_child else ""
            print(f"- {child.user_name} | {child.user_id} | {child.user_code} {current}")


def print_report_main(report):
    print("\n========== 考试报告主页 ==========")

    if report.total_score:
        print(f"考试名称：{report.total_score.exam_name}")
        print(f"总分：{report.total_score.user_score}")
        print(f"原始/预赋分总分：{report.total_score.pre_assign_score}")
        print(f"总分等级：{report.total_score.user_level}")
        print(f"总分得分率：{report.total_score.score_rate}")

    print("\n各科成绩：")
    for paper in report.paper_list:
        print(
            f"- {paper.subject_name}: "
            f"显示分={paper.display_score}, "
            f"原始分={paper.raw_score}, "
            f"等级={paper.user_level}, "
            f"满分={paper.standard_score}, "
            f"是否赋分={paper.has_assign_score}"
        )


def print_answer_info(answer_info):
    print("\n========== 小题得分 ==========")

    for item in answer_info.items:
        print(
            f"题号 {item.disp_title:<4} "
            f"{item.score}/{item.standard_score} "
            f"失分={item.lost_score} "
            f"题型={item.section_name} "
            f"难度={item.difficult} "
            f"年级均分={item.grade_avg_score}"
        )

    lost_items = answer_info.wrong_or_lost_items()
    grade_avg_total_score = answer_info.grade_avg_total_score()
    print(f"\n失分题数量：{len(lost_items)}")
    print(
        "单科年级均分："
        f"{grade_avg_total_score if grade_avg_total_score is not None else 'N/A'}"
    )


def print_paper_analysis(analysis):
    print("\n========== 答题卡分析 ==========")

    for topic in analysis.topics:
        image_count = len(topic.image_answer)

        print(
            f"题号 {topic.disp_title:<4} "
            f"{topic.score}/{topic.standard_score} "
            f"失分={topic.lost_score} "
            f"是否正确={topic.is_correct} "
            f"用户答案={topic.user_answer} "
            f"标准答案={topic.standard_answer} "
            f"作答图片数={image_count}"
        )

    wrong_topics = analysis.wrong_topics()
    print(f"\n失分 / 错误题数量：{len(wrong_topics)}")

    if wrong_topics:
        print("\n失分 / 错误题：")
        for topic in wrong_topics:
            print(
                f"- 题号 {topic.disp_title}: "
                f"{topic.score}/{topic.standard_score}, "
                f"用户答案={topic.user_answer}, "
                f"标准答案={topic.standard_answer}"
            )


def print_check_sheet(check_sheet):
    print("\n========== 答题卡图片 ==========")

    location = check_sheet.answer_sheet_location
    if not location:
        print("没有解析到 answerSheetLocation")
        return

    print(f"模板 ID：{location.template_id}")
    print(f"答题卡类型：{location.answer_sheet_type}")
    print(f"纸张类型：{location.paper_type}")
    print(f"第一张批改图：{location.first_correct_img_url}")
    print(f"第一张旋转批改图：{location.first_correct_rotate_img_url}")

    for idx, page in enumerate(location.page_sheets, start=1):
        print(f"\n第 {idx} 页：")
        print(f"- correct_img_url: {page.correct_img_url}")
        print(f"- correct_rotate_img_url: {page.correct_rotate_img_url}")
        print(f"- image_url: {page.image_url}")


def print_score_rules(rules):
    print("\n========== 人数与等级规则 ==========")
    print(f"科目：{rules.subject_name}")
    print(f"参考人数：{rules.total_stu_num}")
    print(f"是否赋分：{rules.is_assign_score}")
    print(f"等级规则类型：{rules.level_type}")

    print("\n等级划分：")
    previous_rate = 0.0
    for rule in rules.assign_rule_list:
        rate = rule.level_rate or 0
        print(
            f"- {rule.level_name}: "
            f"{previous_rate * 100:.0f}% - {rate * 100:.0f}%"
        )
        previous_rate = rate


def print_level_trend(trend, title="成绩趋势"):
    print(f"\n========== {title} ==========")
    print(f"图表名称：{trend.chart_name}")

    for series in trend.series_list:
        print(f"\n{series.title}")
        for point in series.data_list:
            tag_name = ""
            if point.improve_bar and point.improve_bar.tag:
                tag_name = point.improve_bar.tag.name or point.improve_bar.tag.code or ""

            print(
                f"- {point.date_disp} | {point.name} | "
                f"等级={point.level} | 趋势={tag_name}"
            )


def print_subject_balance(balance):
    print("\n========== 学科均衡度 ==========")
    print(f"图表名称：{balance.chart_name}")

    print("\n劣势科目：")
    for subject in balance.dis_adv_subjects:
        print(f"- {subject.subject_name}")

    print("\n各科水平：")
    for item in balance.items:
        print(
            f"- {item.subject_name}: "
            f"本次={item.this_level}, "
            f"平时={item.usual_level}, "
            f"中位={item.medium_level}"
        )


def run_report_dialog(client, output_dir: Path, current_year):
    """
    执行一次考试/科目查询，并将结果保存到 output 目录。
    """
    # 1. 考试列表
    exams = client.get_all_exam_list(
        start_school_year=current_year.begin_time,
        end_school_year=current_year.end_time,
        page_size=10,
    )

    save_json(output_dir / "exam_list.json", [exam.raw for exam in exams])

    selected_exam = choose_exam(exams)

    if not selected_exam.exam_id:
        raise RuntimeError("考试 exam_id 为空")

    exam_id = selected_exam.exam_id
    exam_name = selected_exam.exam_name or exam_id
    exam_dir = output_dir / safe_filename(exam_name)
    exam_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n已选择考试：{exam_name}")
    print(f"examId：{exam_id}")

    # 2. 报告主页
    report = client.get_report_main(exam_id)
    print_report_main(report)
    save_json(exam_dir / "report_main.json", report)

    # 3. 总分趋势
    total_trend = client.get_total_level_trend(
        exam_id=exam_id,
        start_school_year=current_year.begin_time,
        end_school_year=current_year.end_time,
    )
    print_level_trend(total_trend, "总分趋势")
    save_json(exam_dir / "total_level_trend.json", total_trend)
    total_trend_estimates = print_trend_estimated_ranks(
        total_trend,
        "总分趋势排位预估",
        expected_level=report.total_score.user_level if report.total_score else None,
    )
    if total_trend_estimates:
        save_json(
            exam_dir / "trend_estimated_ranks.json",
            [estimated_rank_to_dict(item) for item in total_trend_estimates],
        )

    # 4. 学科均衡度
    balance = client.get_subject_balance(exam_id)
    print_subject_balance(balance)
    save_json(exam_dir / "subject_balance.json", balance)

    # 5. 选择科目
    selected_paper = choose_subject(report)

    if not selected_paper.paper_id:
        raise RuntimeError("科目 paper_id 为空")

    if not selected_paper.subject_code:
        raise RuntimeError("科目 subject_code 为空")

    subject_name = selected_paper.subject_name or selected_paper.subject_code
    subject_dir = exam_dir / safe_filename(subject_name)
    subject_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n已选择科目：{subject_name}")
    print(f"paperId：{selected_paper.paper_id}")
    print(f"subjectCode：{selected_paper.subject_code}")

    # 6. 小题得分
    answer_info = client.get_answer_info(
        exam_id=exam_id,
        paper_id=selected_paper.paper_id,
    )
    print_answer_info(answer_info)
    save_json(subject_dir / "answer_info.json", answer_info)
    save_json(
        subject_dir / "subject_grade_avg_score.json",
        {
            "subject_name": subject_name,
            "paper_id": selected_paper.paper_id,
            "subject_code": selected_paper.subject_code,
            "grade_avg_total_score": answer_info.grade_avg_total_score(),
            "source": "sum(answerInfoDTOList[].gradeAvgScore)",
        },
    )

    # 7. 单科答题卡分析
    paper_analysis = client.get_paper_analysis(
        exam_id=exam_id,
        paper_id=selected_paper.paper_id,
    )
    print_paper_analysis(paper_analysis)
    save_json(subject_dir / "paper_analysis.json", paper_analysis)

    # 额外保存展开后的题目列表
    topic_rows = []
    for topic in paper_analysis.topics:
        topic_rows.append(
            {
                "disp_title": topic.disp_title,
                "topic_number": topic.topic_number,
                "answer_type": topic.answer_type,
                "score": topic.score,
                "standard_score": topic.standard_score,
                "lost_score": topic.lost_score,
                "user_answer": topic.user_answer,
                "standard_answer": topic.standard_answer,
                "is_correct": topic.is_correct,
                "user_score_rate": topic.user_score_rate,
                "image_answer": topic.image_answer,
                "relative_image_answers": topic.relative_image_answers,
                "knowledge_names": topic.knowledge_names,
                "analysis_html": topic.analysis_html,
                "answer_html": topic.answer_html,
            }
        )

    save_json(subject_dir / "paper_analysis_flatten.json", topic_rows)

    # 8. 单科答题卡图片 / 模板信息
    check_sheet = client.get_check_sheet(
        exam_id=exam_id,
        paper_id=selected_paper.paper_id,
    )
    print_check_sheet(check_sheet)
    save_json(subject_dir / "check_sheet.json", check_sheet)

    # 9. 单科趋势
    subject_trend = client.get_subject_level_trend(
        exam_id=exam_id,
        paper_id=selected_paper.paper_id,
        subject_code=selected_paper.subject_code,
        start_school_year=current_year.begin_time,
        end_school_year=current_year.end_time,
    )
    if subject_trend.raw.get("fallback"):
        print(
            "\n[提示] 单科等级趋势暂不可用："
            f"{subject_trend.raw.get('errorCode')} - {subject_trend.raw.get('errorInfo')}"
        )
    print_level_trend(subject_trend, f"{subject_name}趋势")
    save_json(subject_dir / "subject_level_trend.json", subject_trend)
    subject_trend_estimates = print_trend_estimated_ranks(
        subject_trend,
        "趋势排位预估",
        expected_level=selected_paper.user_level,
    )
    if subject_trend_estimates:
        save_json(
            subject_dir / "trend_estimated_ranks.json",
            [estimated_rank_to_dict(item) for item in subject_trend_estimates],
        )

    # 10. 人数与等级规则
    score_rules = client.get_teacher_side_score_rules(
        exam_id=exam_id,
        subject_code=selected_paper.subject_code,
    )
    print_score_rules(score_rules)
    save_json(subject_dir / "score_rules.json", score_rules)

    print("\n========== 本次查询完成 ==========")
    print(f"结果已保存到：{exam_dir.resolve()}")


def main():
    """
    运行前建议设置 .env 文件或环境变量：

    .env:
        ZHIXUE_TOKEN=你的 token

    Windows PowerShell:
        $env:ZHIXUE_TOKEN="你的 token"

    也可以在运行时按提示输入 token。
    """

    load_env_file()
    TOKEN = os.getenv("ZHIXUE_TOKEN", "").strip()

    if not TOKEN:
        TOKEN = input("请输入 token：").strip()

    if not TOKEN:
        raise RuntimeError("token 不能为空")

    client = ZhixueParentReportClient(
        token=TOKEN,
    )

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    # 1. 用户信息
    user = client.get_user_info()
    print_user_info(user)
    save_json(output_dir / "user_info.json", user)

    # 2. 学年列表
    years = client.get_academic_years()
    if not years:
        raise RuntimeError("没有获取到学年列表")

    print("\n========== 学年列表 ==========")
    for idx, year in enumerate(years, start=1):
        print(f"{idx}. {year.name} | {year.begin_time} - {year.end_time}")

    year_input = input("\n请输入学年序号，默认 1：").strip()
    if year_input.isdigit() and 1 <= int(year_input) <= len(years):
        current_year = years[int(year_input) - 1]
    else:
        current_year = years[0]

    save_json(output_dir / "academic_years.json", [year.raw for year in years])

    while True:
        run_report_dialog(client, output_dir, current_year)

        if not confirm_continue():
            break

    print("\n========== 完成 ==========")
    print(f"全部结果已保存到：{output_dir.resolve()}")


if __name__ == "__main__":
    main()
