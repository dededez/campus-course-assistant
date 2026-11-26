from sqlalchemy.orm import Session
from app.common.exceptions import BusinessException
from app.common.response import PageResponse
from app.models.study_plan import StudyPlan
from app.models.user import User
from app.schemas.study_plan import StudyPlanCreateRequest, StudyPlanResponse
from app.config import STUDY_PLAN_MAX_LENGTH
def list_page_plans(
    db: Session, current_user: User, page: int = 1, pagesize: int = 10
) -> PageResponse:
    query = db.query(StudyPlan).filter(StudyPlan.user_id == current_user.id)
    total = query.count()
    rows = (
        query.order_by(StudyPlan.id.desc())
        .offset((page - 1) * pagesize)
        .limit(pagesize)
        .all()
    )
    return PageResponse(
        list=[StudyPlanResponse.model_validate(row) for row in rows], total=total
    )


def create_study_plan(
    db: Session, current_user: User, data: StudyPlanCreateRequest,
    *, turn_id: str | None = None,
) -> StudyPlanResponse:
    if not data.content:
        raise BusinessException(message="请输入学习计划内容")
    if len(data.content) > STUDY_PLAN_MAX_LENGTH:
        raise BusinessException(message=f"计划内容不能超过{STUDY_PLAN_MAX_LENGTH}")
    row = StudyPlan(user_id=current_user.id, content=data.content, turn_id=turn_id)
    db.add(row)
    try:
        db.commit()
        db.refresh(row)
    except Exception:
        # 提交或刷新失败都先清理当前事务，由调用方决定如何核对保存结果。
        db.rollback()
        raise
    return StudyPlanResponse.model_validate(row)
def delete_study_plan(db:Session, current_user:User,plan_id:int) -> None:
    row = (
        db.query(StudyPlan)
        .filter(StudyPlan.id == plan_id, StudyPlan.user_id == current_user.id)
        .first()
    )
    if not row:
        raise BusinessException(message="学习计划不存在")
    db.delete(row)
    db.commit()







