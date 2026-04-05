from django.contrib import admin
from django.contrib.auth.models import User, Group

admin.site.site_header = 'Video Automation'
admin.site.site_title = 'Video Automation'
admin.site.index_title = 'Panel de Administración'

admin.site.unregister(Group)
