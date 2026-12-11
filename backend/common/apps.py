from django.contrib.admin.apps import AdminConfig


class DealMatchAdminConfig(AdminConfig):
    default_site = "common.admin_site.DealMatchAdminSite"
