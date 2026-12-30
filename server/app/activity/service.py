from datetime import UTC, datetime, timedelta
from typing import Literal

from fastapi import (
    HTTPException,
)
from sqlalchemy import (
    BigInteger,
    ColumnElement,
    String,
    and_,
    case,
    cast,
    false,
    func,
    or_,
    select,
    true,
    type_coerce,
    union_all,
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.activity.model import OdciActivity
from app.activity.schemas import (
    OdciActivityFeedItem,
    OdciActivityFeedResponse,
    OdciActivityResponse,
    OdciActivitySummary,
    OdciActivityWrite,
    OdciFeedEventType,
    OdciRecentActivityResponse,
)
from app.audit.model import AuditRecord
from app.audit.service import set_audit_actor
from app.authorization import policy
from app.business_terms.models.term import BusinessTerm
from app.core.database.transactions import commit_deletion
from app.core.database.types import String as CatalogueString
from app.data_products.model import DataProduct
from app.domains.model import Domain
from app.glossaries.model import Glossary
from app.glossaries.repository import reference_visibility_clause, visibility_clause
from app.use_cases.model import UseCase
from app.users.model import User


def _visible_catalogue_activity(current_user: User) -> ColumnElement[bool]:
    # Past activity must not reveal vocabulary after its glossary becomes private or access is revoked.
    clause = visibility_clause(current_user)
    if clause is None:
        return true()
    glossary = (
        select(Glossary.id)
        .where(Glossary.id == OdciActivity.entity_id, clause)
        .correlate(OdciActivity)
        .exists()
    )
    term = (
        select(BusinessTerm.id)
        .join(Glossary, Glossary.id == BusinessTerm.glossary_id)
        .where(
            BusinessTerm.id == OdciActivity.entity_id,
            clause,
            reference_visibility_clause(current_user),
        )
        .correlate(OdciActivity)
        .exists()
    )
    return or_(
        OdciActivity.entity_type.not_in(("glossary", "business_term")),
        (OdciActivity.entity_type == "glossary") & glossary,
        (OdciActivity.entity_type == "business_term") & term,
    )


def record_odci_view(
    entity_type: Literal["data_product", "business_term", "domain", "glossary"],
    entity_id: int,
    current_user: User,
    db: Session,
) -> None:
    activity = OdciActivity(
        user_id=current_user.id,
        entity_type=entity_type,
        entity_id=entity_id,
        event_type="view",
    )
    db.add(activity)
    commit_odci_activity(activity, db)


def get_odci_activity_or_404(activity_id: int, db: Session) -> OdciActivity:
    activity = db.get(OdciActivity, activity_id)
    if activity is None:
        raise HTTPException(
            status_code=404, detail="Open Data Catalog Initiative activity not found"
        )
    return activity


def require_odci_activity_access(activity: OdciActivity, current_user: User) -> None:
    if not policy.is_admin(current_user) and activity.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You cannot access this activity")


def validate_odci_activity_user(
    data: OdciActivityWrite, current_user: User, db: Session
) -> None:
    if not policy.is_admin(current_user) and data.user_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="You can only record activity for yourself"
        )
    if db.get(User, data.user_id) is None:
        raise HTTPException(
            status_code=422, detail="Activity user must be an existing user"
        )


def commit_odci_activity(activity: OdciActivity, db: Session) -> OdciActivity:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Open Data Catalog Initiative activity could not be saved",
        ) from None
    db.refresh(activity)
    return activity


def create_odci_activity(
    data: OdciActivityWrite, db: Session, current_user: User
) -> OdciActivity:
    # Attribute this change before any helper writes or commits.
    set_audit_actor(db, current_user)
    validate_odci_activity_user(data, current_user, db)
    activity = OdciActivity(**data.model_dump())
    db.add(activity)
    return commit_odci_activity(activity, db)


def list_odci_activities(
    db: Session, current_user: User, offset: int = 0, limit: int = 100
) -> list[OdciActivity]:
    statement = select(OdciActivity).where(_visible_catalogue_activity(current_user))
    if not policy.is_admin(current_user):
        statement = statement.where(OdciActivity.user_id == current_user.id)
    statement = statement.order_by(OdciActivity.id).offset(offset).limit(limit)
    return list(db.scalars(statement).all())


def list_recent_odci_activities(
    db: Session, current_user: User
) -> list[OdciRecentActivityResponse]:
    statement = (
        select(
            OdciActivity,
            func.coalesce(
                DataProduct.name,
                BusinessTerm.name,
                Domain.name,
                Glossary.name,
                UseCase.name,
            ),
            BusinessTerm.glossary_id,
        )
        .outerjoin(
            DataProduct,
            and_(
                OdciActivity.entity_type == "data_product",
                OdciActivity.entity_id == DataProduct.id,
            ),
        )
        .outerjoin(
            BusinessTerm,
            and_(
                OdciActivity.entity_type == "business_term",
                OdciActivity.entity_id == BusinessTerm.id,
            ),
        )
        .outerjoin(
            Domain,
            and_(
                OdciActivity.entity_type == "domain",
                OdciActivity.entity_id == Domain.id,
            ),
        )
        .outerjoin(
            Glossary,
            and_(
                OdciActivity.entity_type == "glossary",
                OdciActivity.entity_id == Glossary.id,
            ),
        )
        .outerjoin(
            UseCase,
            and_(
                OdciActivity.entity_type == "use_case",
                OdciActivity.entity_id == UseCase.id,
            ),
        )
        .where(
            OdciActivity.user_id == current_user.id,
            _visible_catalogue_activity(current_user),
        )
        .order_by(OdciActivity.timestamp.desc(), OdciActivity.id.desc())
        .limit(6)
    )
    return [
        OdciRecentActivityResponse(
            **OdciActivityResponse.model_validate(activity).model_dump(),
            entity_name=entity_name,
            glossary_id=glossary_id,
        )
        for activity, entity_name, glossary_id in db.execute(statement).all()
    ]


def list_odci_activity_feed(
    db: Session,
    current_user: User,
    *,
    offset: int,
    limit: int,
    days: int | None,
    event_type: OdciFeedEventType | None,
    search: str,
) -> OdciActivityFeedResponse:
    # Keep headline metrics tied to personal interactions and the selected date range.
    date_conditions = [
        OdciActivity.user_id == current_user.id,
        _visible_catalogue_activity(current_user),
    ]
    cutoff = (
        datetime.now(UTC).replace(tzinfo=None) - timedelta(days=days) if days else None
    )
    if cutoff is not None:
        date_conditions.append(OdciActivity.timestamp >= cutoff)
    counts = {
        event: total
        for event, total in db.execute(
            select(OdciActivity.event_type, func.count())
            .where(*date_conditions)
            .group_by(OdciActivity.event_type)
        ).all()
    }

    # Only direct changes to catalogue types supported by this feed are projected.
    # Negative receipt IDs keep the existing numeric item keys unique across both sources.
    interactions = select(
        OdciActivity.id,
        OdciActivity.user_id,
        cast(OdciActivity.entity_type, String).label("entity_type"),
        OdciActivity.entity_id,
        cast(OdciActivity.event_type, String).label("event_type"),
        OdciActivity.timestamp,
    ).where(*date_conditions)
    numeric_object_id = AuditRecord.object_id.collate("C").regexp_match(
        r"^[1-9][0-9]{0,9}$"
    )
    changes = select(
        (-AuditRecord.id).label("id"),
        AuditRecord.user_id,
        AuditRecord.object_type.label("entity_type"),
        cast(case((numeric_object_id, AuditRecord.object_id)), BigInteger).label(
            "entity_id"
        ),
        AuditRecord.operation.label("event_type"),
        AuditRecord.timestamp,
    ).where(
        AuditRecord.actor_kind == "user",
        AuditRecord.user_id == current_user.id,
        AuditRecord.operation.in_(("update", "delete")),
        AuditRecord.object_type.in_(
            ("data_product", "business_term", "domain", "glossary", "use_case")
        ),
        numeric_object_id,
        or_(AuditRecord.outcome == "success", AuditRecord.outcome.is_(None)),
        or_(
            AuditRecord.event_category.in_(("mutation", "business")),
            AuditRecord.event_category.is_(None),
        ),
    )
    if cutoff is not None:
        changes = changes.where(AuditRecord.timestamp >= cutoff)
    if event_type is not None:
        interactions = (
            interactions.where(OdciActivity.event_type == event_type)
            if event_type not in ("update", "delete")
            else interactions.where(false())
        )
        changes = changes.where(AuditRecord.operation == event_type)
    activity = union_all(interactions, changes).subquery("activity")

    # Deletion receipts never resolve live names. Edits must still have a readable target.
    live = activity.c.event_type != "delete"
    entity_name = func.coalesce(
        DataProduct.name, BusinessTerm.name, Domain.name, Glossary.name, UseCase.name
    ).label("entity_name")
    statement = select(*activity.c, entity_name, BusinessTerm.glossary_id).select_from(
        activity
    )
    for entity_type, model in (
        ("data_product", DataProduct),
        ("business_term", BusinessTerm),
        ("domain", Domain),
        ("glossary", Glossary),
        ("use_case", UseCase),
    ):
        statement = statement.outerjoin(
            model,
            and_(
                live,
                activity.c.entity_type == entity_type,
                activity.c.entity_id == model.id,
            ),
        )
    glossary_visibility = visibility_clause(current_user)
    if glossary_visibility is not None:
        statement = statement.where(
            or_(
                activity.c.event_type != "update",
                activity.c.entity_type.not_in(("glossary", "business_term")),
                and_(activity.c.entity_type == "glossary", glossary_visibility),
                and_(
                    activity.c.entity_type == "business_term",
                    select(Glossary.id)
                    .where(Glossary.id == BusinessTerm.glossary_id, glossary_visibility)
                    .correlate(BusinessTerm)
                    .exists(),
                    reference_visibility_clause(current_user),
                ),
            )
        )
    statement = statement.where(
        or_(activity.c.event_type != "update", entity_name.is_not(None))
    )

    # Search and paginate across both sources, including stable references for deletes.
    if search_term := search.strip():
        entity_label = func.replace(activity.c.entity_type.collate("C"), "_", " ")
        event_label = case(
            (activity.c.event_type == "view", "Viewed"),
            (activity.c.event_type == "open", "Opened"),
            (activity.c.event_type == "favorite", "Added to favorites"),
            (activity.c.event_type == "search_click", "Selected from search"),
            (activity.c.event_type == "update", "Edited"),
            (activity.c.event_type == "delete", "Deleted"),
        )
        statement = statement.where(
            or_(
                type_coerce(entity_name, CatalogueString()).contains(
                    search_term, autoescape=True
                ),
                entity_label.icontains(search_term, autoescape=True),
                event_label.collate("C").icontains(search_term, autoescape=True),
                func.concat(entity_label, " #", activity.c.entity_id)
                .collate("C")
                .icontains(search_term, autoescape=True),
            )
        )

    total = db.scalar(select(func.count()).select_from(statement.subquery())) or 0
    rows = db.execute(
        statement.order_by(activity.c.timestamp.desc(), activity.c.id.desc())
        .offset(offset)
        .limit(limit)
    ).mappings()
    items = [OdciActivityFeedItem.model_validate(row) for row in rows]
    return OdciActivityFeedResponse(
        items=items,
        total=total,
        summary=OdciActivitySummary(
            views=counts.get("view", 0),
            opens=counts.get("open", 0),
            favorites=counts.get("favorite", 0),
            search_clicks=counts.get("search_click", 0),
        ),
    )


def read_odci_activity(
    activity_id: int, db: Session, current_user: User
) -> OdciActivity:
    activity = get_odci_activity_or_404(activity_id, db)
    require_odci_activity_access(activity, current_user)
    return activity


def update_odci_activity(
    activity_id: int, data: OdciActivityWrite, db: Session, current_user: User
) -> OdciActivity:
    # Attribute this change before any helper writes or commits.
    set_audit_actor(db, current_user)
    activity = get_odci_activity_or_404(activity_id, db)
    require_odci_activity_access(activity, current_user)
    validate_odci_activity_user(data, current_user, db)
    activity.user_id = data.user_id
    activity.entity_type = data.entity_type
    activity.entity_id = data.entity_id
    activity.event_type = data.event_type
    return commit_odci_activity(activity, db)


def delete_odci_activity(activity_id: int, db: Session, current_user: User) -> None:
    # Attribute this change before any helper writes or commits.
    set_audit_actor(db, current_user)
    activity = get_odci_activity_or_404(activity_id, db)
    require_odci_activity_access(activity, current_user)
    db.delete(activity)
    commit_deletion(db, "Open Data Catalog Initiative activity could not be deleted")
