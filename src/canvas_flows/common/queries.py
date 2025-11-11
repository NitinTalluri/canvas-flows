import json

from sqlalchemy import Boolean, Connection, Integer, TextualSelect, text

from canvas_flows.common import CanvasMemberRows, UiEnum


def _make_wf_enum_query(val: UiEnum) -> "TextualSelect":
    query = (
        text(
            """
    SELECT
        TREE_ID
    FROM
        DC_WF_ACTION_ITEM
    WHERE
        UI_ENUM = :ui_enum
        LIMIT 1
        """
        )
        .bindparams(ui_enum=str(val))
        .columns(tree_id=Integer)
    )

    return query


def get_canvas_action_tree_id(conn: "Connection") -> int:
    query = _make_wf_enum_query(UiEnum.canvas_actions)
    result = conn.execute(query).scalar_one()
    return result


def get_request_id(conn: "Connection") -> int:
    stmt = text("select seq_dc_request.nextval")
    result = conn.execute(stmt).scalar_one()
    return result


def get_notification_id(conn: "Connection") -> int:
    stmt = text("select dc_wf_notification_seq.nextval")
    result = conn.execute(stmt).scalar_one()
    return result


def create_notification(
    conn: "Connection",
    tree_id: int,
    dc_user_id: int,
    dc_engagement_id: int,
    request_id: int,
    notification_id: int,
    subject: str,
    message: str,
    created_by: str,
    status: str = "pending",
) -> None:
    stmt = text(
        """
        insert into DC_WF_NOTIFICATION (CREATED_BY, CREATE_DTM, IS_DELETED, NOTIFICATION_ID, TREE_ID, NOTIFICATION_CATEGORY, DATA, DC_USER_ID, DC_ENGAGEMENT_ID, SUBJECT, REQUEST_ID)
        values (:created_by, SYSDATE(), 'F', :notification_id, :tree_id, :status, :message, :dc_user_id, :dc_engagement_id, :subject, :request_id)
        
        """
    ).bindparams(
        created_by=created_by,
        notification_id=notification_id,
        tree_id=tree_id,
        status=status,
        message=json.dumps([{"data": message, "type": "text"}], separators=(",", ":")),
        dc_user_id=dc_user_id,
        dc_engagement_id=dc_engagement_id,
        subject=subject,
        request_id=request_id,
    )
    conn.execute(stmt)


def _make_canvas_user_query(canvas_id: int) -> "TextualSelect":
    query = (
        text(
            """
    WITH
    CANVAS_CTE AS (SELECT DC_ENGAGEMENT_ID,
     CANVAS_ID FROM DC_CANVAS_HDR WHERE CANVAS_ID = :canvas_id
                  ),
    E2USR      AS (SELECT
                       C2E.USER_ID,
                       C2E.DC_ENGAGEMENT_ID,
                       CC.CANVAS_ID,
                       U2.USER_ID AS ENGAGEMENT_OWNER_USER_ID
                       FROM
                           DC_CAM_TO_ENGAGEMENT C2E
                               JOIN CANVAS_CTE CC ON (C2E.DC_ENGAGEMENT_ID = CC.DC_ENGAGEMENT_ID)
                               JOIN DC_ENGAGEMENT_HDR E ON (C2E.DC_ENGAGEMENT_ID = E.DC_ENGAGEMENT_ID)
                               JOIN DC_USERS U2 ON (E.CREATED_BY = U2.CISCO_CCO_ID)
                       WHERE
                             C2E.IS_DELETED = 'F'
                         AND E.IS_DELETED = 'F'
                         AND U2.IS_DELETED = 'F'
                  )

SELECT
    USER_ID,
    DC_ENGAGEMENT_ID,
    CANVAS_ID,
    ENGAGEMENT_OWNER_USER_ID = USER_ID AS IS_OWNER
    FROM
        E2USR
        """
        )
        .bindparams(canvas_id=canvas_id)
        .columns(
            user_id=Integer,
            dc_engagement_id=Integer,
            canvas_id=Integer,
            is_owner=Boolean,
        )
    )

    return query


def get_canvas_users(conn: "Connection", canvas_id: int) -> CanvasMemberRows:
    query = _make_canvas_user_query(canvas_id)
    result = conn.execute(query).mappings().all()
    return CanvasMemberRows.validate_python(result)
