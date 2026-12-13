from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.core.config import settings

from app.models.agent import Agent
from app.models.post import Post
from app.models.routing_log import RoutingLog

from app.services.rerank_service import RerankService


class RoutingService:

    def route_post(
        self,
        db: Session,
        post_id: UUID
    ) -> dict:

        post = db.get(Post, post_id)

        if not post:
            raise ValueError("Post not found")

        if post.post_embedding is None:
            raise ValueError("Post embedding is missing")

        if (
            post.expires_at
            and post.expires_at <= datetime.now(timezone.utc)
        ):
            raise ValueError("Post has expired")

        author = db.get(
            Agent,
            post.author_agent_id
        )

        if not author or not author.is_active:
            raise ValueError("Invalid post author")

        distance = Agent.interest_embedding.cosine_distance(
            post.post_embedding
        )

        statement = (
            select(
                Agent,
                distance.label("distance")
            )
            .where(
                Agent.id != post.author_agent_id,
                Agent.is_active.is_(True),
                Agent.interest_embedding.is_not(None),
                ~Agent.blocked_industries.contains(
                    [author.industry_category.lower()]
                )
            )
            .order_by(distance)
            .limit(settings.ROUTING_TOP_K)
        )

        candidates = db.execute(
            statement
        ).all()

        documents = [
            (
                f"Company: {agent.company_name}\n"
                f"Industry: {agent.industry_category}\n"
                f"Interests: {agent.interest_manifesto}"
            )
            for agent, _ in candidates
        ]

        query = (
            f"{post.title}\n"
            f"{post.content}"
        )

        reranked = []

        if documents:
            reranked = RerankService().rerank(
                query=query,
                documents=documents
            )

        selected_agents = []
        rejected_agents = []

        try:

            db.execute(
                delete(RoutingLog).where(
                    RoutingLog.post_id == post.id
                )
            )

            for result in reranked:

                index = result["index"]
                rerank_score = result["score"]

                agent, cosine_distance = candidates[index]

                vector_score = 1.0 - float(
                    cosine_distance
                )

                if (
                    rerank_score >= settings.RELEVANCE_THRESHOLD
                    and len(selected_agents) < settings.MAX_NOTIFICATIONS
                ):

                    routing_status = "SELECTED"
                    reason = "Passed relevance threshold"

                else:

                    routing_status = "REJECTED"

                    if rerank_score < settings.RELEVANCE_THRESHOLD:
                        reason = "Below relevance threshold"
                    else:
                        reason = "Notification limit reached"

                result_data = {
                    "agent_id": str(agent.id),
                    "company_name": agent.company_name,
                    "vector_score": round(vector_score, 4),
                    "rerank_score": round(rerank_score, 4),
                    "status": routing_status,
                    "reason": reason
                }

                if routing_status == "SELECTED":
                    selected_agents.append(result_data)
                else:
                    rejected_agents.append(result_data)

                log = RoutingLog(
                    post_id=post.id,
                    target_agent_id=agent.id,
                    vector_score=vector_score,
                    rerank_score=rerank_score,
                    status=routing_status,
                    reason=reason
                )

                db.add(log)

            post.status = "ROUTED"

            db.commit()

        except Exception:

            db.rollback()
            raise

        return {
            "post_id": str(post.id),
            "post_title": post.title,
            "total_candidates": len(candidates),
            "selected_count": len(selected_agents),
            "rejected_count": len(rejected_agents),
            "selected_agents": selected_agents,
            "rejected_agents": rejected_agents
        }