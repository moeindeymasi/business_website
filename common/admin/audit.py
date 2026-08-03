from django.contrib import admin
from common.utils.logger import log_admin


class AuditAdmin(admin.ModelAdmin):

    def get_object_repr(self, obj):
        return str(obj)

    def serialize_value(self, value):
        if value is None:
            return None

        if hasattr(value, "pk"):
            return {
                "id": value.pk,
                "repr": str(value),
            }

        return str(value)

    def get_changed_fields(self, form):
        changes = {}

        for field in form.changed_data:
            old = form.initial.get(field)
            new = form.cleaned_data.get(field)

            changes[field] = {
                "old": self.serialize_value(old),
                "new": self.serialize_value(new),
            }

        return changes

    def get_m2m_snapshot(self, obj):
        snapshot = {}

        for field in obj._meta.many_to_many:

            snapshot[field.name] = set(
                getattr(obj, field.name)
                .values_list("pk", flat=True)
            )

        return snapshot

    def save_model(self, request, obj, form, change):
        if change:
            request._audit_old_m2m = self.get_m2m_snapshot(obj)
            changes = self.get_changed_fields(form)

        else:
            request._audit_old_m2m = {}

            changes = {}

        super().save_model(
            request,
            obj,
            form,
            change,
        )

        log_admin(
            event=f"{self.object_name}_{'UPDATED' if change else 'CREATED'}",
            request=request,
            user=request.user,
            object_id=obj.pk,
            object_repr=self.get_object_repr(obj),
            changes=changes if change else None,
        )

    def delete_model(self, request, obj):
        log_admin(
            event=f"{self.object_name}_DELETED",
            request=request,
            user=request.user,
            object_id=obj.pk,
            object_repr=self.get_object_repr(obj),
        )

        super().delete_model(
            request,
            obj,
        )

    def delete_queryset(self, request, queryset):
        ids = list(
            queryset.values_list(
                "id",
                flat=True
            )
        )

        objects = [
            self.get_object_repr(obj)
            for obj in queryset
        ]

        log_admin(
            event=f"{self.object_name}_BULK_DELETED",
            request=request,
            user=request.user,
            object_ids=ids,
            object_repr=objects,
            total=len(ids),
        )

        super().delete_queryset(
            request,
            queryset,
        )

    def log_m2m_changes(
        self,
        request,
        obj,
    ):

        changes = {}

        for field in obj._meta.many_to_many:
            current = set(
                getattr(obj, field.name)
                .values_list(
                    "pk",
                    flat=True,
                )
            )

            previous = getattr(
                request,
                "_audit_old_m2m",
                {},
            ).get(
                field.name,
                set(),
            )

            added_queryset = getattr(
                obj,
                field.name,
            ).filter(
                pk__in=current - previous
            )

            removed_queryset = field.related_model.objects.filter(
                pk__in=previous - current
            )

            if added_queryset.exists() or removed_queryset.exists():
                changes[field.name] = {
                    "added": [
                        {
                            "id": o.pk,
                            "repr": str(o),
                        }
                        for o in added_queryset
                    ],

                    "removed": [
                        {
                            "id": o.pk,
                            "repr": str(o),
                        }
                        for o in removed_queryset
                    ],

                }

        if changes:
            log_admin(
                event=f"{self.object_name}_M2M_UPDATED",
                request=request,
                user=request.user,
                object_id=obj.pk,
                object_repr=self.get_object_repr(obj),
                changes=changes,
            )

    def log_inline_changes(
        self,
        request,
        obj,
        formsets,
    ):

        changes = {}

        for formset in formsets:
            model_name = (
                formset.model._meta.model_name
            )

            added = [
                {
                    "id": o.pk,
                    "repr": str(o),
                }
                for o in formset.new_objects

            ]

            deleted = [
                {
                    "id": o.pk,
                    "repr": str(o),
                }
                for o in formset.deleted_objects

            ]

            changed = [
                {
                    "id": o.pk,
                    "repr": str(o),
                    "fields": fields,
                }
                for o, fields in formset.changed_objects

            ]

            if added or changed or deleted:
                changes[model_name] = {
                    "added": added,
                    "changed": changed,
                    "deleted": deleted,

                }

        if changes:
            log_admin(
                event=f"{self.object_name}_INLINE_UPDATED",
                request=request,
                user=request.user,
                object_id=obj.pk,
                object_repr=self.get_object_repr(obj),
                changes=changes,
            )

    def save_related(
        self,
        request,
        form,
        formsets,
        change,
    ):
        super().save_related(
            request,
            form,
            formsets,
            change,
        )

        if change:
            self.log_m2m_changes(
                request,
                form.instance,
            )

        self.log_inline_changes(
            request,
            form.instance,
            formsets,
        )
