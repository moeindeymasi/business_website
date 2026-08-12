from django.contrib.contenttypes.models import (
    ContentType,
)

from django.db import (
    transaction,
)

from common.models import (
    UserReaction,
)


class ReactionMixin:

    # =========================================================
    # Like
    # =========================================================

    def like(
        self,
        user,
    ):

        return self._set_reaction(
            user=user,
            reaction="like",
        )

    # =========================================================
    # Dislike
    # =========================================================

    def dislike(
        self,
        user,
    ):

        return self._set_reaction(
            user=user,
            reaction="dislike",
        )

    # =========================================================
    # Set Reaction
    # =========================================================

    @transaction.atomic
    def _set_reaction(
        self,
        user,
        reaction,
    ):

        if reaction not in [
            "like",
            "dislike",
        ]:

            raise ValueError(
                "Reaction must be like or dislike."
            )

        # -----------------------------------------------------
        # Lock Object
        # -----------------------------------------------------

        obj = (
            self.__class__.objects
            .select_for_update()
            .get(
                pk=self.pk,
            )
        )

        # -----------------------------------------------------
        # Content Type
        # -----------------------------------------------------

        content_type = (
            ContentType.objects.get_for_model(
                obj,
                for_concrete_model=False,
            )
        )

        # -----------------------------------------------------
        # Current User Reaction
        # -----------------------------------------------------

        current_reaction = (
            UserReaction.objects
            .filter(
                user=user,
                content_type=content_type,
                object_id=obj.pk,
            )
            .first()
        )

        new_reaction = None

        # =====================================================
        # No Previous Reaction
        # =====================================================

        if current_reaction is None:

            UserReaction.objects.create(
                user=user,
                content_type=content_type,
                object_id=obj.pk,
                reaction=reaction,
            )

            new_reaction = reaction

            if reaction == "like":

                obj.likes_count += 1

            else:

                obj.dislikes_count += 1

        # =====================================================
        # Same Reaction -> Remove
        # =====================================================

        elif current_reaction.reaction == reaction:

            current_reaction.delete()

            new_reaction = None

            if reaction == "like":

                obj.likes_count = max(
                    0,
                    obj.likes_count - 1,
                )

            else:

                obj.dislikes_count = max(
                    0,
                    obj.dislikes_count - 1,
                )

        # =====================================================
        # Change Reaction
        # =====================================================

        else:

            old_reaction = (
                current_reaction.reaction
            )

            current_reaction.reaction = reaction

            current_reaction.save(
                update_fields=[
                    "reaction",
                ]
            )

            new_reaction = reaction

            # -------------------------------------------------
            # Like -> Dislike
            # -------------------------------------------------

            if (
                old_reaction == "like"
                and reaction == "dislike"
            ):

                obj.likes_count = max(
                    0,
                    obj.likes_count - 1,
                )

                obj.dislikes_count += 1

            # -------------------------------------------------
            # Dislike -> Like
            # -------------------------------------------------

            else:

                obj.dislikes_count = max(
                    0,
                    obj.dislikes_count - 1,
                )

                obj.likes_count += 1

        # -----------------------------------------------------
        # Save Counters
        # -----------------------------------------------------

        obj.save(
            update_fields=[
                "likes_count",
                "dislikes_count",
            ]
        )

        # -----------------------------------------------------
        # Result
        # -----------------------------------------------------

        return {
            "object": obj,
            "reaction": new_reaction,
            "likes_count": (
                obj.likes_count
            ),
            "dislikes_count": (
                obj.dislikes_count
            ),
        }
