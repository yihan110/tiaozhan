# -*- coding: utf-8 -*-
"""C6 本地规则引擎单元测试（演示模式，不依赖外部 AI 接口）。

运行：
    cd app
    .venv\\Scripts\\python.exe -m pytest tests -v
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ai_service  # noqa: E402


RESUME_SAMPLE = (
    "担任无人机社团副社长，主导招新宣传活动，搭建 3 架演示无人机，"
    "组织 12 场面向新生的科普讲座，覆盖 300 余名同学。"
)


def test_empty_text_returns_error():
    res = ai_service.analyze("   ", "resume")
    assert "error" in res


def test_too_long_returns_error():
    res = ai_service.analyze("字" * 8001, "resume")
    assert "error" in res
    assert "8000" in res["error"]


def test_mock_result_has_full_contract():
    res = ai_service.analyze(RESUME_SAMPLE, "resume")
    assert res["ai_mode"] == "mock"
    assert res["mode"] == "resume"
    # 四维打分齐全且在 0-100
    scores = res["scores"]
    for key in ("overall", "length", "structure", "conciseness", "actionability"):
        assert key in scores
        assert 0 <= scores[key] <= 100
    # 统计字段齐全
    for key in ("字符数", "句子数", "行数", "关键词"):
        assert key in res["stats"]
    assert res["stats"]["字符数"] == len(RESUME_SAMPLE)
    # 非摘要模式固定三段结果
    assert len(res["sections"]) == 3
    assert isinstance(res["suggestions"], list)


def test_summary_mode_sections_differ():
    text = "第一句讲背景。第二句讲方法。第三句讲结论。"
    res = ai_service.analyze(text, "summary")
    titles = [s["title"] for s in res["sections"]]
    assert titles == ["一句话摘要", "关键要点", "核心关键词"]


def test_short_resume_triggers_length_suggestion():
    res = ai_service.analyze("我做了一个项目。", "resume")
    joined = " ".join(res["suggestions"])
    assert "过短" in joined


def test_resume_without_numbers_gets_data_suggestion():
    text = "负责社团宣传工作，设计海报，组织活动，提升了同学参与度。"
    res = ai_service.analyze(text, "resume")
    joined = " ".join(res["suggestions"])
    assert "量化数据" in joined


def test_sentence_splitting_counts():
    sents = ai_service._split_sentences("第一句。第二句！第三句？")
    assert len(sents) == 3


def test_keywords_drop_english_stopwords():
    kws = ai_service._extract_keywords("the and of ResumeBuilder Project")
    assert "the" not in kws
    assert "and" not in kws
    assert any("ResumeBuilder" in k for k in kws)


def test_scores_are_within_bounds():
    for mode in ai_service.MODES:
        res = ai_service.analyze(RESUME_SAMPLE, mode)
        if "error" in res:
            continue
        for v in res["scores"].values():
            assert 0 <= v <= 100
