# zhixue_objects_client.py
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import requests


# ============================================================
# 基础工具
# ============================================================


class ZhixueApiError(RuntimeError):
    def __init__(
        self,
        error_code: Optional[int],
        error_info: str,
        raw: Optional[Dict[str, Any]] = None,
    ):
        self.error_code = error_code
        self.error_info = error_info
        self.raw = raw or {}
        super().__init__(f"接口返回错误：{error_code} - {error_info}")

def _json_loads_if_possible(value: Any) -> Any:
    """
    有些字段本身是 JSON 字符串，例如：
    - getPaperAnalysis 的 result
    - getCheckSheet 的 result.answerSheetLocation
    - getPaperAnalysis 里主观题的 imageAnswer
    """
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    return value


def _safe_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value)
    except Exception:
        return None


def _safe_int(value: Any) -> Optional[int]:
    if value is None:
        return None
    try:
        return int(value)
    except Exception:
        return None


# ============================================================
# 通用对象
# ============================================================

@dataclass
class ApiResponse:
    error_code: int
    error_info: str
    result: Any
    raw: Dict[str, Any]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ApiResponse":
        return cls(
            error_code=data.get("errorCode"),
            error_info=data.get("errorInfo", ""),
            result=data.get("result"),
            raw=data,
        )


@dataclass
class Position:
    id: Optional[str] = None
    error_code: Optional[int] = None

    top: Optional[float] = None
    left: Optional[float] = None
    width: Optional[float] = None
    height: Optional[float] = None

    p_top: Optional[float] = None
    p_left: Optional[float] = None

    top_percent: Optional[float] = None
    left_percent: Optional[float] = None
    width_percent: Optional[float] = None
    height_percent: Optional[float] = None

    stroke_style: Optional[str] = None
    line_width: Optional[float] = None

    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Optional[Dict[str, Any]]) -> Optional["Position"]:
        if not isinstance(data, dict):
            return None

        return cls(
            id=data.get("ID") or data.get("id"),
            error_code=data.get("ErrorCode") or data.get("errorCode"),
            top=_safe_float(data.get("top")),
            left=_safe_float(data.get("left")),
            width=_safe_float(data.get("width")),
            height=_safe_float(data.get("height")),
            p_top=_safe_float(data.get("pTop")),
            p_left=_safe_float(data.get("pLeft")),
            top_percent=_safe_float(data.get("topPercent")),
            left_percent=_safe_float(data.get("leftPercent")),
            width_percent=_safe_float(data.get("widthPercent")),
            height_percent=_safe_float(data.get("heightPercent")),
            stroke_style=data.get("strokeStyle"),
            line_width=_safe_float(data.get("lineWidth")),
            raw=data,
        )


# ============================================================
# 1. 用户信息对象
# ============================================================

@dataclass
class ChildInfo:
    current_child: bool
    user_code: Optional[str]
    user_id: Optional[str]
    user_name: Optional[str]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChildInfo":
        return cls(
            current_child=bool(data.get("currentChild")),
            user_code=data.get("userCode"),
            user_id=data.get("userId"),
            user_name=data.get("userName"),
            raw=data,
        )


@dataclass
class UserInfo:
    children: List[ChildInfo]
    grade_code: Optional[str]
    role_type: Optional[int]
    school_id: Optional[str]
    school_name: Optional[str]
    student_flag: bool
    user_id: Optional[str]
    user_name: Optional[str]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserInfo":
        return cls(
            children=[
                ChildInfo.from_dict(x)
                for x in data.get("childrenDTOS", [])
                if isinstance(x, dict)
            ],
            grade_code=data.get("gradeCode"),
            role_type=_safe_int(data.get("roleType")),
            school_id=data.get("schoolId"),
            school_name=data.get("schoolName"),
            student_flag=bool(data.get("studentFlag")),
            user_id=data.get("userId"),
            user_name=data.get("userName"),
            raw=data,
        )


# ============================================================
# 2. 学年对象
# ============================================================

@dataclass
class AcademicYear:
    name: Optional[str]
    code: Optional[str]
    begin_time: Optional[str]
    end_time: Optional[str]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AcademicYear":
        return cls(
            name=data.get("name"),
            code=data.get("code"),
            begin_time=str(data.get("beginTime")) if data.get("beginTime") is not None else None,
            end_time=str(data.get("endTime")) if data.get("endTime") is not None else None,
            raw=data,
        )


# ============================================================
# 3. 考试列表对象
# ============================================================

@dataclass
class Pagination:
    actual_position: Optional[int]
    page_index: Optional[int]
    page_size: Optional[int]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Pagination":
        return cls(
            actual_position=_safe_int(data.get("actualPosition")),
            page_index=_safe_int(data.get("pageIndex")),
            page_size=_safe_int(data.get("pageSize")),
            raw=data,
        )


@dataclass
class ExamInfo:
    exam_create_date_time: Optional[int]
    exam_id: Optional[str]
    exam_name: Optional[str]
    exam_type: Optional[str]
    final: bool
    has_exam_report: bool
    home_work: bool
    is_final: bool
    is_single_publish: bool
    new_type: bool
    score: Optional[float]
    show_export_offline_report: bool
    show_home_work_analysis: bool
    sign: bool
    standard_total_score: Optional[float]
    three_or_x: bool
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExamInfo":
        return cls(
            exam_create_date_time=_safe_int(data.get("examCreateDateTime")),
            exam_id=data.get("examId"),
            exam_name=data.get("examName"),
            exam_type=data.get("examType"),
            final=bool(data.get("final")),
            has_exam_report=bool(data.get("hasExamReport")),
            home_work=bool(data.get("homeWork")),
            is_final=bool(data.get("isFinal")),
            is_single_publish=bool(data.get("isSinglePublish")),
            new_type=bool(data.get("newType")),
            score=_safe_float(data.get("score")),
            show_export_offline_report=bool(data.get("showExportOfflineReport")),
            show_home_work_analysis=bool(data.get("showHomeWorkAnalysis")),
            sign=bool(data.get("sign")),
            standard_total_score=_safe_float(data.get("standardTotalScore")),
            three_or_x=bool(data.get("threeOrX")),
            raw=data,
        )


@dataclass
class ExamListResult:
    pagination: Optional[Pagination]
    has_next_page: bool
    exam_info_list: List[ExamInfo]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExamListResult":
        return cls(
            pagination=Pagination.from_dict(data.get("pagination", {}))
            if isinstance(data.get("pagination"), dict)
            else None,
            has_next_page=bool(data.get("hasNextPage")),
            exam_info_list=[
                ExamInfo.from_dict(x)
                for x in data.get("examInfoList", [])
                if isinstance(x, dict)
            ],
            raw=data,
        )


# ============================================================
# 4. 报告主页对象
# ============================================================

@dataclass
class Tag:
    code: Optional[str]
    name: Optional[str]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Optional[Dict[str, Any]]) -> Optional["Tag"]:
        if not isinstance(data, dict):
            return None
        return cls(
            code=data.get("code"),
            name=data.get("name"),
            raw=data,
        )


@dataclass
class PaperScore:
    paper_id: Optional[str]
    paper_name: Optional[str]
    subject_code: Optional[str]
    subject_name: Optional[str]
    title: Optional[str]

    user_score: Optional[float]
    pre_assign_score: Optional[float]
    standard_score: Optional[float]
    assign_standard_score: Optional[float]
    score_rate: Optional[float]

    has_assign_score: bool
    has_level: bool
    user_level: Optional[str]
    set_level: bool
    is_single_publish: bool

    scoring_model: Optional[int]
    be_sub_subject: bool
    be_vip_exp: bool
    show_download_original_paper: bool
    show_knowledge: bool

    tag: Optional[Tag]
    raw: Dict[str, Any] = field(default_factory=dict)

    @property
    def display_score(self) -> Optional[float]:
        """
        页面显示分。
        赋分科目里通常 user_score 是赋分后成绩，pre_assign_score 是原始分。
        """
        return self.user_score

    @property
    def raw_score(self) -> Optional[float]:
        """
        近似理解为原始分。
        """
        return self.pre_assign_score

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PaperScore":
        return cls(
            paper_id=data.get("paperId"),
            paper_name=data.get("paperName"),
            subject_code=data.get("subjectCode"),
            subject_name=data.get("subjectName"),
            title=data.get("title"),
            user_score=_safe_float(data.get("userScore")),
            pre_assign_score=_safe_float(data.get("preAssignScore")),
            standard_score=_safe_float(data.get("standardScore")),
            assign_standard_score=_safe_float(data.get("assignStandardScore")),
            score_rate=_safe_float(data.get("scoreRate")),
            has_assign_score=bool(data.get("hasAssignScore")),
            has_level=bool(data.get("hasLevel")),
            user_level=data.get("userLevel"),
            set_level=bool(data.get("setLevel")),
            is_single_publish=bool(data.get("isSinglePublish")),
            scoring_model=_safe_int(data.get("scoringModel")),
            be_sub_subject=bool(data.get("beSubSubject")),
            be_vip_exp=bool(data.get("beVipExp")),
            show_download_original_paper=bool(data.get("showDownloadOriginalPaper")),
            show_knowledge=bool(data.get("showKnowledge")),
            tag=Tag.from_dict(data.get("tag")),
            raw=data,
        )


@dataclass
class TotalScore:
    exam_id: Optional[str]
    exam_name: Optional[str]
    subject_name: Optional[str]
    title: Optional[str]

    user_score: Optional[float]
    pre_assign_score: Optional[float]
    standard_score: Optional[float]
    assign_standard_score: Optional[float]
    score_rate: Optional[float]

    has_assign_score: bool
    has_level: bool
    user_level: Optional[str]
    set_level: bool
    is_single_publish: bool
    examination_type: Optional[int]

    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TotalScore":
        return cls(
            exam_id=data.get("examId"),
            exam_name=data.get("examName"),
            subject_name=data.get("subjectName"),
            title=data.get("title"),
            user_score=_safe_float(data.get("userScore")),
            pre_assign_score=_safe_float(data.get("preAssignScore")),
            standard_score=_safe_float(data.get("standardScore")),
            assign_standard_score=_safe_float(data.get("assignStandardScore")),
            score_rate=_safe_float(data.get("scoreRate")),
            has_assign_score=bool(data.get("hasAssignScore")),
            has_level=bool(data.get("hasLevel")),
            user_level=data.get("userLevel"),
            set_level=bool(data.get("setLevel")),
            is_single_publish=bool(data.get("isSinglePublish")),
            examination_type=_safe_int(data.get("examinationType")),
            raw=data,
        )


@dataclass
class ReportMain:
    phase: Optional[str]
    exam_type_code: Optional[str]
    is_single_subject: bool
    title: Optional[str]
    show_score_lv: bool
    paper_list: List[PaperScore]
    total_score: Optional[TotalScore]
    raw: Dict[str, Any] = field(default_factory=dict)

    def get_paper_by_subject_code(self, subject_code: str) -> Optional[PaperScore]:
        for paper in self.paper_list:
            if paper.subject_code == subject_code:
                return paper
        return None

    def get_paper_by_subject_name(self, subject_name: str) -> Optional[PaperScore]:
        for paper in self.paper_list:
            if paper.subject_name == subject_name:
                return paper
        return None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ReportMain":
        return cls(
            phase=data.get("phase"),
            exam_type_code=data.get("examTypeCode"),
            is_single_subject=bool(data.get("isSingleSubject")),
            title=data.get("title"),
            show_score_lv=bool(data.get("showScoreLv")),
            paper_list=[
                PaperScore.from_dict(x)
                for x in data.get("paperList", [])
                if isinstance(x, dict)
            ],
            total_score=TotalScore.from_dict(data.get("totalScore", {}))
            if isinstance(data.get("totalScore"), dict)
            else None,
            raw=data,
        )


# ============================================================
# 5. 学科均衡度对象
# ============================================================

@dataclass
class SubjectBrief:
    subject_code: Optional[str]
    subject_name: Optional[str]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SubjectBrief":
        return cls(
            subject_code=data.get("subjectCode"),
            subject_name=data.get("subjectName"),
            raw=data,
        )


@dataclass
class SubjectBalanceItem:
    subject_code: Optional[str]
    subject_name: Optional[str]
    medium_level: Optional[float]
    this_level: Optional[float]
    usual_level: Optional[float]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SubjectBalanceItem":
        return cls(
            subject_code=data.get("subjectCode"),
            subject_name=data.get("subjectName"),
            medium_level=_safe_float(data.get("mediumLevel")),
            this_level=_safe_float(data.get("thisLevel")),
            usual_level=_safe_float(data.get("usualLevel")),
            raw=data,
        )


@dataclass
class SubjectBalance:
    chart_name: Optional[str]
    adv_subjects: List[SubjectBrief]
    dis_adv_subjects: List[SubjectBrief]
    items: List[SubjectBalanceItem]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SubjectBalance":
        return cls(
            chart_name=data.get("chartName"),
            adv_subjects=[
                SubjectBrief.from_dict(x)
                for x in data.get("advSubjects", [])
                if isinstance(x, dict)
            ],
            dis_adv_subjects=[
                SubjectBrief.from_dict(x)
                for x in data.get("disAdvSubjects", [])
                if isinstance(x, dict)
            ],
            items=[
                SubjectBalanceItem.from_dict(x)
                for x in data.get("list", [])
                if isinstance(x, dict)
            ],
            raw=data,
        )


# ============================================================
# 6. 成绩趋势对象
# ============================================================

@dataclass
class LevelRule:
    name: Optional[str]
    low_bound: Optional[float]
    upper_bound: Optional[float]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LevelRule":
        return cls(
            name=data.get("name"),
            low_bound=_safe_float(data.get("lowBound")),
            upper_bound=_safe_float(data.get("upperBound")),
            raw=data,
        )


@dataclass
class ImproveTag:
    code: Optional[str]
    name: Optional[str]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Optional[Dict[str, Any]]) -> Optional["ImproveTag"]:
        if not isinstance(data, dict):
            return None
        return cls(
            code=data.get("code"),
            name=data.get("name"),
            raw=data,
        )


@dataclass
class ImproveBar:
    level_scale: Optional[str]
    offset: Optional[float]
    show: bool
    tag: Optional[ImproveTag]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Optional[Dict[str, Any]]) -> Optional["ImproveBar"]:
        if not isinstance(data, dict):
            return None
        return cls(
            level_scale=data.get("levelScale"),
            offset=_safe_float(data.get("offset")),
            show=bool(data.get("show")),
            tag=ImproveTag.from_dict(data.get("tag")),
            raw=data,
        )


@dataclass
class TrendDataPoint:
    id: Optional[str]
    name: Optional[str]
    date_disp: Optional[str]
    date_time: Optional[int]
    level: Optional[str]
    subject_num: Optional[int]
    stat_total_num: Optional[int]
    total_num: Optional[int]
    total_score: Optional[float]
    improve_bar: Optional[ImproveBar]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TrendDataPoint":
        return cls(
            id=data.get("id"),
            name=data.get("name"),
            date_disp=data.get("dateDisp"),
            date_time=_safe_int(data.get("dateTime")),
            level=data.get("level"),
            subject_num=_safe_int(data.get("subjectNum")),
            stat_total_num=_safe_int(data.get("statTotalNum")),
            total_num=_safe_int(data.get("totalNum")),
            total_score=_safe_float(data.get("totalScore")),
            improve_bar=ImproveBar.from_dict(data.get("improveBar")),
            raw=data,
        )

    def estimate_rank(
        self,
        scope_code: Optional[str] = None,
        scope_name: Optional[str] = None,
    ) -> Optional["EstimatedRank"]:
        """
        基于智学网等级与 offset 的近似排位估算，不是官方排名。
        """
        level = None
        offset = None

        if self.improve_bar:
            level = self.improve_bar.level_scale or self.level
            offset = self.improve_bar.offset
        else:
            level = self.level

        if not level or offset is None:
            return None

        return estimate_rank_by_level_offset(
            level=level,
            offset=offset,
            stat_total_num=self.stat_total_num,
            total_num=self.total_num,
            scope_code=scope_code,
            scope_name=scope_name,
        )

    def estimate_rank_from_left(
        self,
        left_percent: float,
        subject_stu_num: Optional[int] = None,
    ) -> "EstimatedRank":
        return estimate_rank_from_frontend_left(left_percent, subject_stu_num)


@dataclass
class TrendReference:
    content: Optional[str]
    link_url: Optional[str]
    title: Optional[str]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Optional[Dict[str, Any]]) -> Optional["TrendReference"]:
        if not isinstance(data, dict):
            return None
        return cls(
            content=data.get("content"),
            link_url=data.get("linkUrl"),
            title=data.get("title"),
            raw=data,
        )


LEVEL_PERCENTILE_RANGES = {
    "A等": (0.0, 15.0),
    "B等": (15.0, 50.0),
    "C等": (50.0, 85.0),
    "D等": (85.0, 98.0),
    "E等": (98.0, 100.0),
}


FRONTEND_LEVEL_VISUAL_RANGES = {
    "A等": (85.0, 100.0),
    "B等": (50.0, 85.0),
    "C等": (15.0, 50.0),
    "D等": (2.0, 15.0),
    "E等": (0.0, 2.0),
}


@dataclass
class EstimatedRank:
    scope_code: Optional[str]
    scope_name: Optional[str]
    level: Optional[str]
    offset: Optional[float]
    frontend_left: Optional[float]
    percentile: Optional[float]
    stat_total_num: Optional[int]
    total_num: Optional[int]
    used_total_num: Optional[int]
    estimated_rank: Optional[int]
    best_percentile: Optional[float]
    worst_percentile: Optional[float]
    show_low_bound: Optional[float]
    show_upper_bound: Optional[float]
    confidence: str
    note: str

    # backward-compatible legacy fields
    left_percent: Optional[float]
    progress_in_level: Optional[float]
    progress_percent: Optional[float]
    subject_stu_num: Optional[int]
    visual_start: Optional[float]
    visual_end: Optional[float]


def normalize_level_name(level: Optional[str]) -> Optional[str]:
    if not level:
        return None

    value = str(level).strip().upper().replace(" ", "")
    mapping = {
        "A": "A等",
        "A等": "A等",
        "B": "B等",
        "B等": "B等",
        "C": "C等",
        "C等": "C等",
        "D": "D等",
        "D等": "D等",
        "E": "E等",
        "E等": "E等",
    }
    return mapping.get(value)


def calculate_frontend_left(level: str, offset: float) -> Optional[float]:
    normalized_level = normalize_level_name(level)
    if not normalized_level:
        return None

    try:
        offset_value = float(offset)
    except (TypeError, ValueError):
        return None

    offset_value = max(0.0, min(100.0, offset_value))
    show_range = FRONTEND_LEVEL_VISUAL_RANGES.get(normalized_level)
    if not show_range:
        return None

    show_low_bound, show_upper_bound = show_range
    return show_low_bound + (show_upper_bound - show_low_bound) * offset_value / 100.0


def extract_frontend_left_from_html(html: str) -> Optional[float]:
    if not html:
        return None

    match = re.search(
        r"left\s*:\s*([+-]?\d+(?:\.\d+)?)\s*%",
        html,
        flags=re.IGNORECASE,
    )
    if not match:
        return None

    try:
        return float(match.group(1))
    except (TypeError, ValueError):
        return None


def estimate_percentile_from_frontend_left(left_percent: float) -> EstimatedRank:
    try:
        left_value = float(left_percent)
    except (TypeError, ValueError):
        left_value = 0.0

    left_value = max(0.0, min(100.0, left_value))

    level = "A等"
    visual_start = 85.0
    visual_end = 100.0
    for current_level, (start, end) in FRONTEND_LEVEL_VISUAL_RANGES.items():
        if start <= left_value < end or (current_level == "A等" and left_value <= end):
            level = current_level
            visual_start = start
            visual_end = end
            break

    visual_width = visual_end - visual_start
    progress_in_level = 0.0
    if visual_width > 0:
        progress_in_level = (left_value - visual_start) / visual_width
    progress_in_level = max(0.0, min(1.0, progress_in_level))

    best_percentile, worst_percentile = LEVEL_PERCENTILE_RANGES[level]
    percentile = worst_percentile - (
        worst_percentile - best_percentile
    ) * progress_in_level

    return EstimatedRank(
        scope_code=None,
        scope_name=None,
        level=level,
        offset=None,
        frontend_left=left_value,
        percentile=round(percentile, 2),
        stat_total_num=None,
        total_num=None,
        used_total_num=None,
        estimated_rank=None,
        best_percentile=best_percentile,
        worst_percentile=worst_percentile,
        show_low_bound=visual_start,
        show_upper_bound=visual_end,
        confidence="experimental",
        note=(
            "该结果基于前端等级条位置换算，不是官方排名；"
            "选考科目请确认参考人数是否为该科实际人数。"
        ),
        left_percent=left_value,
        progress_in_level=progress_in_level,
        progress_percent=round(progress_in_level * 100.0, 2),
        subject_stu_num=None,
        visual_start=visual_start,
        visual_end=visual_end,
    )


def estimate_rank_from_frontend_left(
    left_percent: float,
    subject_stu_num: Optional[int] = None,
) -> EstimatedRank:
    estimated = estimate_percentile_from_frontend_left(left_percent)

    estimated_rank = None
    if (
        estimated.percentile is not None
        and subject_stu_num is not None
        and subject_stu_num > 0
    ):
        estimated_rank = max(1, round(subject_stu_num * estimated.percentile / 100.0))

    estimated.subject_stu_num = subject_stu_num
    estimated.used_total_num = subject_stu_num
    estimated.estimated_rank = estimated_rank
    estimated.stat_total_num = subject_stu_num
    return estimated


def estimate_percentile_by_level_offset(level: str, offset: float) -> Optional[float]:
    normalized_level = normalize_level_name(level)
    if not normalized_level or offset is None:
        return None

    try:
        offset_value = float(offset)
    except (TypeError, ValueError):
        return None

    offset_value = max(0.0, min(100.0, offset_value))
    range_values = LEVEL_PERCENTILE_RANGES.get(normalized_level)
    if not range_values:
        return None

    best_percentile, worst_percentile = range_values
    return worst_percentile - (worst_percentile - best_percentile) * (offset_value / 100.0)


def estimate_rank_by_level_offset(
    level: str,
    offset: float,
    stat_total_num: Optional[int] = None,
    total_num: Optional[int] = None,
    scope_code: Optional[str] = None,
    scope_name: Optional[str] = None,
) -> EstimatedRank:
    normalized_level = normalize_level_name(level)

    try:
        offset_value = float(offset)
    except (TypeError, ValueError):
        offset_value = 0.0

    offset_value = max(0.0, min(100.0, offset_value))
    percentile = estimate_percentile_by_level_offset(normalized_level or "", offset_value)
    range_values = LEVEL_PERCENTILE_RANGES.get(normalized_level) if normalized_level else None
    show_range = FRONTEND_LEVEL_VISUAL_RANGES.get(normalized_level) if normalized_level else None

    best = range_values[0] if range_values else None
    worst = range_values[1] if range_values else None
    show_low_bound = show_range[0] if show_range else None
    show_upper_bound = show_range[1] if show_range else None
    frontend_left = calculate_frontend_left(normalized_level or "", offset_value)
    used_total_num = stat_total_num if stat_total_num and stat_total_num > 0 else total_num

    estimated_rank = None
    if percentile is not None and used_total_num is not None and used_total_num > 0:
        estimated_rank = max(1, round(used_total_num * percentile / 100.0))

    return EstimatedRank(
        scope_code=scope_code,
        scope_name=scope_name,
        level=normalized_level,
        offset=offset_value,
        frontend_left=frontend_left,
        percentile=round(percentile, 2) if percentile is not None else None,
        stat_total_num=stat_total_num,
        total_num=total_num,
        used_total_num=used_total_num,
        estimated_rank=estimated_rank,
        best_percentile=best,
        worst_percentile=worst,
        show_low_bound=show_low_bound,
        show_upper_bound=show_upper_bound,
        confidence="experimental",
        note="该结果根据智学网等级与 offset 估算，为近似排位，不是官方排名。",
        left_percent=frontend_left,
        progress_in_level=None,
        progress_percent=None,
        subject_stu_num=used_total_num,
        visual_start=show_low_bound,
        visual_end=show_upper_bound,
    )


@dataclass
class TrendSeries:
    title: Optional[str]
    tag: Optional[ImproveTag]
    subject_num: Optional[int]
    stat_total_num: Optional[int]
    total_num: Optional[int]
    total_score: Optional[float]
    data_list: List[TrendDataPoint]
    improve_bar: Optional[ImproveBar]
    level_list: List[LevelRule]
    level_show_list: List[LevelRule]
    reference: Optional[TrendReference]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TrendSeries":
        improve_bar = ImproveBar.from_dict(data.get("improveBar"))
        return cls(
            title=data.get("title"),
            tag=ImproveTag.from_dict(data.get("tag")) or (improve_bar.tag if improve_bar else None),
            subject_num=_safe_int(data.get("subjectNum")),
            stat_total_num=_safe_int(data.get("statTotalNum")),
            total_num=_safe_int(data.get("totalNum")),
            total_score=_safe_float(data.get("totalScore")),
            data_list=[
                TrendDataPoint.from_dict(x)
                for x in data.get("dataList", [])
                if isinstance(x, dict)
            ],
            improve_bar=improve_bar,
            level_list=[
                LevelRule.from_dict(x)
                for x in data.get("levelList", [])
                if isinstance(x, dict)
            ],
            level_show_list=[
                LevelRule.from_dict(x)
                for x in data.get("levelShowList", [])
                if isinstance(x, dict)
            ],
            reference=TrendReference.from_dict(data.get("reference")),
            raw=data,
        )

    def estimate_current_rank(self) -> Optional[EstimatedRank]:
        level = None
        offset = None

        if self.improve_bar:
            level = self.improve_bar.level_scale
            offset = self.improve_bar.offset

        if (not level or offset is None) and self.data_list:
            latest_point = self.data_list[-1]
            if latest_point.improve_bar:
                level = level or latest_point.improve_bar.level_scale
                if offset is None:
                    offset = latest_point.improve_bar.offset
            level = level or latest_point.level

        if not level or offset is None:
            return None

        return estimate_rank_by_level_offset(
            level=level,
            offset=offset,
            stat_total_num=self.stat_total_num,
            total_num=self.total_num,
            scope_code=self.tag.code if self.tag else None,
            scope_name=self.tag.name if self.tag else None,
        )


@dataclass
class LevelTrend:
    chart_name: Optional[str]
    level_list: List[LevelRule]
    level_show_list: List[LevelRule]
    series_list: List[TrendSeries]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LevelTrend":
        return cls(
            chart_name=data.get("chartName"),
            level_list=[
                LevelRule.from_dict(x)
                for x in data.get("levelList", [])
                if isinstance(x, dict)
            ],
            level_show_list=[
                LevelRule.from_dict(x)
                for x in data.get("levelShowList", [])
                if isinstance(x, dict)
            ],
            series_list=[
                TrendSeries.from_dict(x)
                for x in data.get("list", [])
                if isinstance(x, dict)
            ],
            raw=data,
        )

    def latest_point(self) -> Optional[TrendDataPoint]:
        if not self.series_list:
            return None

        first_series = self.series_list[0]
        if not first_series.data_list:
            return None

        return first_series.data_list[-1]

    def estimate_latest_rank(self, subject_stu_num: Optional[int] = None) -> Optional[EstimatedRank]:
        latest = self.latest_point()
        if not latest:
            return None

        estimated = latest.estimate_rank()
        if estimated and subject_stu_num is not None and subject_stu_num > 0:
            estimated.subject_stu_num = subject_stu_num
            estimated.used_total_num = subject_stu_num
            estimated.stat_total_num = subject_stu_num
            estimated.total_num = subject_stu_num
            if estimated.percentile is not None:
                estimated.estimated_rank = max(
                    1,
                    round(subject_stu_num * estimated.percentile / 100.0),
                )
        return estimated


# ============================================================
# 7. 小题得分对象
# ============================================================

@dataclass
class AnswerInfoItem:
    difficult: Optional[str]
    disp_title: Optional[str]
    grade_avg_score: Optional[float]
    score: Optional[float]
    score_rate: Optional[float]
    section_code: Optional[str]
    section_name: Optional[str]
    standard_score: Optional[float]
    topic_number: Optional[int]
    raw: Dict[str, Any] = field(default_factory=dict)

    @property
    def lost_score(self) -> Optional[float]:
        if self.standard_score is None or self.score is None:
            return None
        return self.standard_score - self.score

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AnswerInfoItem":
        return cls(
            difficult=data.get("difficult"),
            disp_title=data.get("dispTitle"),
            grade_avg_score=_safe_float(data.get("gradeAvgScore")),
            score=_safe_float(data.get("score")),
            score_rate=_safe_float(data.get("scoreRate")),
            section_code=data.get("sectionCode"),
            section_name=data.get("sectionName"),
            standard_score=_safe_float(data.get("standardScore")),
            topic_number=_safe_int(data.get("topicNumber")),
            raw=data,
        )


@dataclass
class AnswerInfo:
    items: List[AnswerInfoItem]
    raw: Dict[str, Any] = field(default_factory=dict)

    def grade_avg_total_score(self) -> Optional[float]:
        scores = [
            item.grade_avg_score
            for item in self.items
            if item.grade_avg_score is not None
        ]
        if not scores:
            return None
        return round(sum(scores), 2)

    def wrong_or_lost_items(self) -> List[AnswerInfoItem]:
        return [
            item for item in self.items
            if item.score is not None
            and item.standard_score is not None
            and item.score < item.standard_score
        ]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AnswerInfo":
        return cls(
            items=[
                AnswerInfoItem.from_dict(x)
                for x in data.get("answerInfoDTOList", [])
                if isinstance(x, dict)
            ],
            raw=data,
        )


# ============================================================
# 8. getCheckSheet 对象
# ============================================================

@dataclass
class BarCode:
    enabled: bool
    error_code: Optional[int]
    position: Optional[Position]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Optional[Dict[str, Any]]) -> Optional["BarCode"]:
        if not isinstance(data, dict):
            return None
        return cls(
            enabled=bool(data.get("enabled")),
            error_code=_safe_int(data.get("ErrorCode")),
            position=Position.from_dict(data.get("position")),
            raw=data,
        )


@dataclass
class PageSheet:
    no_absent: bool
    no_subject: bool
    is_title_page: bool
    has_selective: bool
    is_self_correct: bool

    correct_type: Optional[int]
    image_url: Optional[str]
    correct_img_url: Optional[str]
    correct_rotate_img_url: Optional[str]

    direction_block_point: Optional[Position]
    subject_mark: Optional[Position]
    barcode: Optional[BarCode]
    gen_locate_points: List[Position]

    original_img_base64: Optional[str]
    whole_img_block: Optional[str]

    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PageSheet":
        return cls(
            no_absent=bool(data.get("noAbsent")),
            no_subject=bool(data.get("noSubject")),
            is_title_page=bool(data.get("isTitlePage")),
            has_selective=bool(data.get("hasSelective")),
            is_self_correct=bool(data.get("isSelfCorrect")),
            correct_type=_safe_int(data.get("correctType")),
            image_url=data.get("imageUrl"),
            correct_img_url=data.get("correctImgUrl"),
            correct_rotate_img_url=data.get("correctRotateImgUrl"),
            direction_block_point=Position.from_dict(data.get("directionBlockPoint")),
            subject_mark=Position.from_dict(data.get("subjectMark")),
            barcode=BarCode.from_dict(data.get("BarCode")),
            gen_locate_points=[
                p for p in (
                    Position.from_dict(x)
                    for x in data.get("genLocatePointsRan", [])
                    if isinstance(x, dict)
                )
                if p is not None
            ],
            original_img_base64=data.get("originalImgBase64"),
            whole_img_block=data.get("wholeImgBlock"),
            raw=data,
        )


@dataclass
class AnswerSheetLocation:
    template_from: Optional[str]
    template_id: Optional[str]
    paper_id: Optional[str]
    paper_type: Optional[str]
    paper_class: bool
    answer_sheet_from: Optional[str]
    answer_sheet_type: Optional[str]
    shape: Optional[str]

    is_new_process: bool
    select_paper_type: Optional[int]
    single_side_print: bool
    ab_card: bool
    correct_type: Optional[int]
    is_auto_delete: bool

    direction_block_point: Optional[Position]
    direction_block_img: Optional[str]

    page_sheets: List[PageSheet]

    raw: Dict[str, Any] = field(default_factory=dict)

    @property
    def first_correct_img_url(self) -> Optional[str]:
        for page in self.page_sheets:
            if page.correct_img_url:
                return page.correct_img_url
        return None

    @property
    def first_correct_rotate_img_url(self) -> Optional[str]:
        for page in self.page_sheets:
            if page.correct_rotate_img_url:
                return page.correct_rotate_img_url
        return None

    @classmethod
    def from_any(cls, value: Any) -> Optional["AnswerSheetLocation"]:
        data = _json_loads_if_possible(value)
        if not isinstance(data, dict):
            return None

        return cls(
            template_from=data.get("templateFrom"),
            template_id=data.get("templateId"),
            paper_id=data.get("paperId"),
            paper_type=data.get("paperType"),
            paper_class=bool(data.get("paperClass")),
            answer_sheet_from=data.get("answerSheetFrom"),
            answer_sheet_type=data.get("answerSheetType"),
            shape=data.get("shape"),
            is_new_process=bool(data.get("isNewProcess")),
            select_paper_type=_safe_int(data.get("selectPaperType")),
            single_side_print=bool(data.get("singleSidePrint")),
            ab_card=bool(data.get("abCard")),
            correct_type=_safe_int(data.get("correctType")),
            is_auto_delete=bool(data.get("isAutoDelete")),
            direction_block_point=Position.from_dict(data.get("directionBlockPoint")),
            direction_block_img=data.get("directionBlockImg"),
            page_sheets=[
                PageSheet.from_dict(x)
                for x in data.get("pageSheets", [])
                if isinstance(x, dict)
            ],
            raw=data,
        )


@dataclass
class CheckSheet:
    answer_sheet_location: Optional[AnswerSheetLocation]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CheckSheet":
        return cls(
            answer_sheet_location=AnswerSheetLocation.from_any(
                data.get("answerSheetLocation")
            ),
            raw=data,
        )


# ============================================================
# 9. getPaperAnalysis 对象
# ============================================================

@dataclass
class Knowledge:
    id: Optional[str]
    name: Optional[str]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Knowledge":
        return cls(
            id=str(data.get("id")) if data.get("id") is not None else None,
            name=data.get("name"),
            raw=data,
        )


@dataclass
class KnowledgeGroup:
    related_knowledges: List[Knowledge]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "KnowledgeGroup":
        return cls(
            related_knowledges=[
                Knowledge.from_dict(x)
                for x in data.get("relatedKnowledges", [])
                if isinstance(x, dict)
            ],
            raw=data,
        )


@dataclass
class TopicScore:
    disp_title: Optional[str]
    score: Optional[float]
    stand_score: Optional[float]
    topic_number: Optional[int]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TopicScore":
        return cls(
            disp_title=data.get("dispTitle"),
            score=_safe_float(data.get("score")),
            stand_score=_safe_float(data.get("standScore")),
            topic_number=_safe_int(data.get("topicNumber")),
            raw=data,
        )


@dataclass
class TopicAnalysis:
    topic_type: Optional[str]
    answer_type: Optional[str]

    disp_title: Optional[str]
    dis_title_number: Optional[str]
    topic_number: Optional[int]

    score: Optional[float]
    standard_score: Optional[float]
    user_score_rate: Optional[float]

    user_answer: Optional[str]
    standard_answer: Optional[str]
    is_correct: bool

    analysis_html: Optional[str]
    answer_html: Optional[str]

    image_answer: List[str]
    relative_image_answers: List[str]

    topic_set_id: Optional[str]
    topic_set_name: Optional[str]

    topic_scores: List[TopicScore]
    related_knowledge_groups: List[KnowledgeGroup]

    raw: Dict[str, Any] = field(default_factory=dict)

    @property
    def knowledge_names(self) -> List[str]:
        names: List[str] = []
        for group in self.related_knowledge_groups:
            for knowledge in group.related_knowledges:
                if knowledge.name:
                    names.append(knowledge.name)
        return names

    @property
    def lost_score(self) -> Optional[float]:
        if self.score is None or self.standard_score is None:
            return None
        return self.standard_score - self.score

    @classmethod
    def from_dict(cls, data: Dict[str, Any], topic_type: Optional[str] = None) -> "TopicAnalysis":
        image_answer_raw = _json_loads_if_possible(data.get("imageAnswer"))
        if isinstance(image_answer_raw, list):
            image_answer = [str(x) for x in image_answer_raw]
        elif isinstance(image_answer_raw, str) and image_answer_raw:
            image_answer = [image_answer_raw]
        else:
            image_answer = []

        return cls(
            topic_type=topic_type,
            answer_type=data.get("answerType"),
            disp_title=data.get("dispTitle"),
            dis_title_number=data.get("disTitleNumber"),
            topic_number=_safe_int(data.get("topicNumber")),
            score=_safe_float(data.get("score")),
            standard_score=_safe_float(data.get("standardScore")),
            user_score_rate=_safe_float(data.get("userScoreRate")),
            user_answer=data.get("userAnswer"),
            standard_answer=data.get("standardAnswer"),
            is_correct=bool(data.get("isCorrect")),
            analysis_html=data.get("analysisHtml"),
            answer_html=data.get("answerHtml"),
            image_answer=image_answer,
            relative_image_answers=[
                str(x) for x in data.get("relativeImageAnswers", [])
            ]
            if isinstance(data.get("relativeImageAnswers"), list)
            else [],
            topic_set_id=data.get("topicSetId"),
            topic_set_name=data.get("topicSetName"),
            topic_scores=[
                TopicScore.from_dict(x)
                for x in data.get("topicScoreDTOs", [])
                if isinstance(x, dict)
            ],
            related_knowledge_groups=[
                KnowledgeGroup.from_dict(x)
                for x in data.get("relatedKnowledgeGroups", [])
                if isinstance(x, dict)
            ],
            raw=data,
        )


@dataclass
class TopicAnalysisGroup:
    topic_type: Optional[str]
    topics: List[TopicAnalysis]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TopicAnalysisGroup":
        topic_type = data.get("topicType")
        return cls(
            topic_type=topic_type,
            topics=[
                TopicAnalysis.from_dict(x, topic_type=topic_type)
                for x in data.get("topicAnalysisDTOs", [])
                if isinstance(x, dict)
            ],
            raw=data,
        )


@dataclass
class PaperAnalysis:
    disptitle_subject_map: Dict[str, Any]
    is_multi_subject: bool
    is_related_topic: bool
    is_forbid_complain: bool
    is_forbid_ea: bool
    is_multi_subject_report_devided: bool
    is_forbid_analysis: bool

    hand_book_config: List[str]
    groups: List[TopicAnalysisGroup]

    raw: Dict[str, Any] = field(default_factory=dict)

    @property
    def topics(self) -> List[TopicAnalysis]:
        """
        展开后的全部题目。
        """
        result: List[TopicAnalysis] = []
        for group in self.groups:
            result.extend(group.topics)
        return result

    def wrong_topics(self) -> List[TopicAnalysis]:
        """
        客观题中明确错误，或主观题未满分的题。
        """
        return [
            topic for topic in self.topics
            if (
                topic.is_correct is False
                or (
                    topic.score is not None
                    and topic.standard_score is not None
                    and topic.score < topic.standard_score
                )
            )
        ]

    def get_topic_by_disp_title(self, disp_title: str) -> Optional[TopicAnalysis]:
        for topic in self.topics:
            if topic.disp_title == disp_title:
                return topic
        return None

    @classmethod
    def from_any(cls, value: Any) -> "PaperAnalysis":
        data = _json_loads_if_possible(value)
        if not isinstance(data, dict):
            raise ValueError("PaperAnalysis result 不是合法 JSON 对象")

        return cls(
            disptitle_subject_map=data.get("disptitleSubjectMap", {})
            if isinstance(data.get("disptitleSubjectMap"), dict)
            else {},
            is_multi_subject=bool(data.get("isMultiSubject")),
            is_related_topic=bool(data.get("isRelatedTopic")),
            is_forbid_complain=bool(data.get("isForbidComplain")),
            is_forbid_ea=bool(data.get("isForbidEA")),
            is_multi_subject_report_devided=bool(
                data.get("isMultiSubjectReportDevided")
            ),
            is_forbid_analysis=bool(data.get("isForbidAnalysis")),
            hand_book_config=[
                str(x) for x in data.get("handBookConfig", [])
            ]
            if isinstance(data.get("handBookConfig"), list)
            else [],
            groups=[
                TopicAnalysisGroup.from_dict(x)
                for x in data.get("typeTopicAnalysis", [])
                if isinstance(x, dict)
            ],
            raw=data,
        )


# ============================================================
# 10. 人数与等级规则对象
# ============================================================

@dataclass
class AssignRule:
    level_name: Optional[str]
    level_rate: Optional[float]
    min: Optional[float]
    max: Optional[float]
    assign_score: Optional[float]
    assign_score_section: Optional[str]
    sort: Optional[int]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AssignRule":
        return cls(
            level_name=data.get("levelName"),
            level_rate=_safe_float(data.get("levelRate")),
            min=_safe_float(data.get("min")),
            max=_safe_float(data.get("max")),
            assign_score=_safe_float(data.get("assignScore")),
            assign_score_section=data.get("assignScoreSection"),
            sort=_safe_int(data.get("sort")),
            raw=data,
        )


@dataclass
class ScoreRules:
    exam_id: Optional[str]
    template_type: Optional[str]
    subject_code: Optional[str]
    subject_name: Optional[str]
    is_assign_score: bool
    level_type: Optional[str]
    assign_rule_list: List[AssignRule]
    total_stu_num: Optional[int]
    raw: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ScoreRules":
        return cls(
            exam_id=data.get("examId"),
            template_type=data.get("templateType"),
            subject_code=data.get("subjectCode"),
            subject_name=data.get("subjectName"),
            is_assign_score=bool(data.get("isAssignScore")),
            level_type=data.get("levelType"),
            assign_rule_list=[
                AssignRule.from_dict(x)
                for x in data.get("assignRuleList", [])
                if isinstance(x, dict)
            ],
            total_stu_num=_safe_int(data.get("totalStuNum")),
            raw=data,
        )


# ============================================================
# 客户端
# ============================================================

class ZhixueParentReportClient:
    def __init__(
        self,
        token: str,
        timeout: int = 20,
    ):
        self.token = token
        self.timeout = timeout

        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "*/*",
                "Accept-Encoding": "gzip, deflate, br",
                "User-Agent": "PostmanRuntime-ApipostRuntime/1.1.0",
                "Connection": "keep-alive",
            }
        )

    def _get(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None,
        auto_token: bool = True,
    ) -> Dict[str, Any]:
        params = dict(params or {})

        if auto_token and "token" not in params:
            params["token"] = self.token

        response = self.session.get(
            url,
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()

        data = response.json()

        if data.get("errorCode") != 0:
            raise ZhixueApiError(
                error_code=_safe_int(data.get("errorCode")),
                error_info=str(data.get("errorInfo") or ""),
                raw=data,
            )

        return data

    # ------------------------------------------------------------
    # 用户信息
    # ------------------------------------------------------------

    def get_user_info(self) -> UserInfo:
        url = "https://www.zhixue.com/tfbreportService/api/ist/getUserInfo"
        data = self._get(url)
        return UserInfo.from_dict(data["result"])

    # ------------------------------------------------------------
    # 学年
    # ------------------------------------------------------------

    def get_academic_years(self) -> List[AcademicYear]:
        url = "https://ali-bg.zhixue.com/zxbReport/base/common/academicYear"
        data = self._get(url)
        return [
            AcademicYear.from_dict(x)
            for x in data.get("result", [])
            if isinstance(x, dict)
        ]

    # ------------------------------------------------------------
    # 考试列表
    # ------------------------------------------------------------

    def get_exam_list(
        self,
        start_school_year: str,
        end_school_year: str,
        page_index: int = 1,
        page_size: int = 10,
        exam_name: str = "",
        report_type: str = "exam",
        actual_position: int = 0,
        subject_code: str = "",
    ) -> ExamListResult:
        url = "https://ali-bg.zhixue.com/api-parentReport/report/getPageAllExamList"
        params = {
            "pageIndex": str(page_index),
            "pageSize": str(page_size),
            "startSchoolYear": str(start_school_year),
            "endSchoolYear": str(end_school_year),
            "examName": exam_name,
            "reportType": report_type,
            "actualPosition": str(actual_position),
            "subjectCode": subject_code,
        }
        data = self._get(url, params)
        return ExamListResult.from_dict(data["result"])

    def get_all_exam_list(
        self,
        start_school_year: str,
        end_school_year: str,
        page_size: int = 10,
        exam_name: str = "",
        subject_code: str = "",
    ) -> List[ExamInfo]:
        result: List[ExamInfo] = []
        page_index = 1
        actual_position = 0

        while True:
            page = self.get_exam_list(
                start_school_year=start_school_year,
                end_school_year=end_school_year,
                page_index=page_index,
                page_size=page_size,
                exam_name=exam_name,
                subject_code=subject_code,
                actual_position=actual_position,
            )

            result.extend(page.exam_info_list)

            if not page.has_next_page:
                break

            actual_position = (
                page.pagination.actual_position
                if page.pagination and page.pagination.actual_position is not None
                else actual_position
            )
            page_index += 1

        return result

    # ------------------------------------------------------------
    # 考试报告主页
    # ------------------------------------------------------------

    def get_report_main(self, exam_id: str) -> ReportMain:
        url = "https://ali-bg.zhixue.com/api-parentReport/report/exam/getReportMain"
        data = self._get(url, {"examId": exam_id})
        return ReportMain.from_dict(data["result"])

    # ------------------------------------------------------------
    # 学科均衡度
    # ------------------------------------------------------------

    def get_subject_balance(self, exam_id: str) -> SubjectBalance:
        url = "https://ali-bg.zhixue.com/api-parentReport/report/exam/getSubjectBalance"
        data = self._get(url, {"examId": exam_id})
        return SubjectBalance.from_dict(data["result"])

    # ------------------------------------------------------------
    # 成绩趋势：总分 / 单科
    # ------------------------------------------------------------

    def get_level_trend(
        self,
        exam_id: str,
        start_school_year: str,
        end_school_year: str,
        subject_code: str = "00",
        paper_id: str = "",
        page_index: int = 1,
        page_size: int = 5,
    ) -> LevelTrend:
        url = "https://ali-bg.zhixue.com/api-parentReport/report/exam/getLevelTrend"
        params = {
            "examId": exam_id,
            "paperId": paper_id,
            "subjectCode": subject_code,
            "startSchoolYear": str(start_school_year),
            "endSchoolYear": str(end_school_year),
            "pageIndex": str(page_index),
            "pageSize": str(page_size),
        }
        try:
            data = self._get(url, params)
        except ZhixueApiError as exc:
            if exc.error_code == 40221:
                return LevelTrend(
                    chart_name="等级趋势暂不可用",
                    level_list=[],
                    level_show_list=[],
                    series_list=[],
                    raw={
                        "fallback": True,
                        "errorCode": exc.error_code,
                        "errorInfo": exc.error_info,
                        "message": "getLevelTrend 获取等级规则失败，已降级为空趋势数据。",
                        "request": params,
                    },
                )
            raise
        return LevelTrend.from_dict(data["result"])

    def get_total_level_trend(
        self,
        exam_id: str,
        start_school_year: str,
        end_school_year: str,
        page_index: int = 1,
        page_size: int = 5,
    ) -> LevelTrend:
        return self.get_level_trend(
            exam_id=exam_id,
            start_school_year=start_school_year,
            end_school_year=end_school_year,
            subject_code="00",
            paper_id="",
            page_index=page_index,
            page_size=page_size,
        )

    def get_subject_level_trend(
        self,
        exam_id: str,
        paper_id: str,
        subject_code: str,
        start_school_year: str,
        end_school_year: str,
        page_index: int = 1,
        page_size: int = 5,
    ) -> LevelTrend:
        return self.get_level_trend(
            exam_id=exam_id,
            start_school_year=start_school_year,
            end_school_year=end_school_year,
            subject_code=subject_code,
            paper_id=paper_id,
            page_index=page_index,
            page_size=page_size,
        )

    # ------------------------------------------------------------
    # 小题得分
    # ------------------------------------------------------------

    def get_answer_info(self, exam_id: str, paper_id: str) -> AnswerInfo:
        url = "https://ali-bg.zhixue.com/api-parentReport/report/paper/getAnswerInfo"
        data = self._get(
            url,
            {
                "examId": exam_id,
                "paperId": paper_id,
            },
        )
        return AnswerInfo.from_dict(data["result"])

    # ------------------------------------------------------------
    # 单科答题卡详情
    # ------------------------------------------------------------

    def get_check_sheet(self, exam_id: str, paper_id: str) -> CheckSheet:
        url = "https://ali-bg.zhixue.com/api-parentReport/report/paper/getCheckSheet"
        data = self._get(
            url,
            {
                "examId": exam_id,
                "paperId": paper_id,
            },
        )
        return CheckSheet.from_dict(data["result"])

    # ------------------------------------------------------------
    # 单科答题卡分析
    # ------------------------------------------------------------

    def get_paper_analysis(self, exam_id: str, paper_id: str) -> PaperAnalysis:
        url = "https://ali-bg.zhixue.com/api-parentReport/report/paper/getPaperAnalysis"
        data = self._get(
            url,
            {
                "examId": exam_id,
                "paperId": paper_id,
            },
        )
        return PaperAnalysis.from_any(data["result"])

    # ------------------------------------------------------------
    # 考试人数与等级划分规则
    # ------------------------------------------------------------

    def get_teacher_side_score_rules(
        self,
        exam_id: str,
        subject_code: str,
    ) -> ScoreRules:
        url = "https://www.zhixue.com/zhixuebao/report/common/getTeacherSideScoreRules"
        data = self._get(
            url,
            {
                "examId": exam_id,
                "subjectCode": subject_code,
            },
        )
        return ScoreRules.from_dict(data["result"])


# ============================================================
# 调用入口
# ============================================================

if __name__ == "__main__":
    print("请运行 main.py 查看交互式示例：python main.py")
