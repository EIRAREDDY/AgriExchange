from django.urls import path
from . import views

urlpatterns = [
    path('signup', views.signup, name='signup'),
    path('login', views.login, name='login'),
    path('me', views.get_profile, name='get_profile'),
    path('users/<str:user_id>', views.get_user_profile, name='get_user_profile'),
    path('resources', views.resources_view, name='resources'),  # GET & POST
    path('resources/my', views.my_resources, name='my_resources'),
    path('resources/<str:resource_id>', views.delete_resource, name='delete_resource'),  # DELETE
    path('transactions', views.transactions_view, name='transactions'),  # POST & GET
    path('transactions/my', views.my_transactions, name='my_transactions'),
    path('transactions/<str:tx_id>/agreement', views.get_agreement, name='get_agreement'),
    path('ratings', views.submit_rating, name='submit_rating'),
    path('match', views.match_resources, name='match_resources'),
    path('stats', views.get_stats, name='get_stats'),  # Added missing stats endpoint
]