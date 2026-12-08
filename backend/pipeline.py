"""One-shot flow: photo -> symptoms (vision model) -> product recommendation (RAG model) -> LLM report."""
import logging
import time
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, ValidationError

from questionnaire import Answers, to_report_answers, to_user_info
from recommend import RecommendedProduct, RecommendRequest, recommend_products
from report import ProductInput, ReportRequest, ReportResponse, generate_report
from vision import analyze_image

logger = logging.getLogger('uvicorn.error')

Category = Literal['shampoo', 'scaler', 'treatment', 'tonic']


class AnalysisReportResponse(BaseModel):
    symptoms: dict[str, int]
    recommendations: list[RecommendedProduct]
    report: ReportResponse
    analysis_id: int | None = None


async def analysis_report(content: bytes, categories: list[Category], answers: Answers) -> AnalysisReportResponse:
    t0 = time.perf_counter()
    analysis = await analyze_image(content)
    t1 = time.perf_counter()
    recommended = await recommend_products(
        RecommendRequest(symptoms=analysis.symptoms, categories=categories, user_info=to_user_info(answers)),
    )

    t2 = time.perf_counter()

    # Fit the recommended products into the report input; the report is written only for these.
    products = [
        ProductInput(product_id=p.product_id, product_name=p.product_name[:200], brand_name=p.brand[:100] if p.brand else None)
        for p in recommended.recommendations
    ]
    try:
        report_request = ReportRequest(symptoms=analysis.symptoms, questionnaire=to_report_answers(answers), products=products)
    except ValidationError:
        raise HTTPException(422, {'code': 'QUESTIONNAIRE_INVALID', 'message': '문진 문항과 답변이 너무 깁니다.'}) from None

    report = await generate_report(report_request)
    t3 = time.perf_counter()
    logger.info('파이프라인 시간 | 이미지분석 %.1fs | 상품추천(rag) %.1fs | 리포트(LLM) %.1fs | 합계 %.1fs', t1 - t0, t2 - t1, t3 - t2, t3 - t0)

    return AnalysisReportResponse(
        symptoms=analysis.symptoms.model_dump(),
        recommendations=recommended.recommendations,
        report=report,
    )
