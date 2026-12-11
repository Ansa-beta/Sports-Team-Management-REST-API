"""
URL configuration for Sports_Team_Management_API project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from sportsapp import views
from rest_framework_simplejwt.views import TokenObtainPairView,TokenRefreshView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/',views.SignUpView.as_view()),
    path('login/',TokenObtainPairView.as_view()),
    path('refresh/',TokenRefreshView.as_view()),
    path('team/',views.TeamListCreateView.as_view()),
    path('team/<int:pk>/',views.TeamRetrieveUpdateDeleteView.as_view()),
    path('team/<str:sport>/',views.TeamListCreateView.as_view()),
    path('team/<int:team_id>/members/',views.TeamMemberListCreateView.as_view()),
    path('team/<int:team_id>/join/',views.JoinTeamView.as_view()),
    path('team/<int:team_id>/members/<int:pk>/',views.TeamMemberRetriveUpdateDeleteView.as_view()),
    path('team/<int:team_id>/leave/',views.TeamLeavingView.as_view()),
    path('logout/',views.LogOutView.as_view())
]
