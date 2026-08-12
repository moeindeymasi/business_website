from rest_framework.response import Response
from common.responses import success_response


class BaseResponseMixin:

    success_detail = None
    success_details = {}

    def get_success_detail(self, response):

        if self.request.method in self.success_details:
            return self.success_details[self.request.method]

        if self.success_detail:
            return self.success_detail

        status_code = response.status_code

        if status_code == 200:
            return "عملیات با موفقیت انجام شد."

        if status_code == 201:
            return "اطلاعات با موفقیت ایجاد شد."

        if status_code == 202:
            return "درخواست با موفقیت دریافت شد."

        return None

    def finalize_response(
        self,
        request,
        response,
        *args,
        **kwargs,
    ):
        response = super().finalize_response(
            request,
            response,
            *args,
            **kwargs,
        )

        # فقط Responseهای DRF
        if not isinstance(response, Response):
            return response

        # خطاها توسط Exception Handler مدیریت شده‌اند
        if not 200 <= response.status_code < 300:
            return response

        # 204 نباید body داشته باشد
        if response.status_code == 204:
            return response

        # اگر قبلاً استاندارد شده، دوباره wrap نکن
        if isinstance(response.data, dict):
            if response.data.get("success") is True:
                return response

        detail = self.get_success_detail(response)

        # ساخت Response استاندارد با helper
        standardized_response = success_response(
            data=response.data,
            detail=detail,
            status_code=response.status_code,
        )

        # فقط data را از Response ساخته‌شده می‌گیریم
        response.data = standardized_response.data

        return response
