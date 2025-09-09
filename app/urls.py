from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .forms import LoginForm, MyPasswordResetForm, MyPasswordChangeForm
from .views import ProfileView
from .views import CustomLogoutView
from django.contrib.auth.views import LogoutView
from .views import search_view

urlpatterns = [
    # 🔹 Static Pages
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),

    # 🔹 Products
    path("category/", views.category_list, name="category-list"),
    path("category/<slug:val>", views.CategoryView.as_view(), name="category"),
    path("product-detail/<int:pk>", views.ProductDetailView.as_view(), name="product-detail"),

    # 🔹 User Registration & Login
    path("registration/", views.CustomerRegistrationView.as_view(), name="customerregistration"),
    path("accounts/login/", auth_views.LoginView.as_view(
        template_name='app/login.html',
        authentication_form=LoginForm
    ), name="login"),

    # 🔹 Logout
    path("logout/", LogoutView.as_view(next_page='login'), name="logout"),

    # 🔹 Profile & Address Management
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("profile/edit/", views.edit_profile, name="edit-profile"),
    path("add-address/", views.add_address, name="add-address"),
    path("edit-address/<int:id>/", views.edit_address, name="edit-address"),

    # 🔹 Password Change
    path("passwordchange/", auth_views.PasswordChangeView.as_view(
        template_name='app/changepassword.html',
        form_class=MyPasswordChangeForm,
        success_url='/passwordchangedone/'
    ), name="passwordchange"),
    path("passwordchangedone/", auth_views.PasswordChangeDoneView.as_view(
        template_name='app/passwordchangedone.html'
    ), name="passwordchangedone"),

    # 🔹 Password Reset
   path("password-reset/", auth_views.PasswordResetView.as_view(
    template_name='app/reset_password_request.html',
    form_class=MyPasswordResetForm
), name="password_reset"),

path("password-reset/done/", auth_views.PasswordResetDoneView.as_view(
    template_name='app/reset_password_email_sent.html'
), name="password_reset_done"),

path("password-reset-confirm/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
    template_name='app/reset_password_confirm.html'
), name="password_reset_confirm"),

path("password-reset-complete/", auth_views.PasswordResetCompleteView.as_view(
    template_name='app/reset_password_complete.html'
), name="password_reset_complete"),

 path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add-to-cart'),
    path('cart/', views.show_cart, name='show_cart'),
path('cart/remove/<int:item_id>/', views.remove_cart_item, name='remove_cart_item'),
path('checkout/', views.checkout, name='checkout'),
path('increase-quantity/', views.increase_quantity, name='increase_quantity'),
path('decrease-quantity/', views.decrease_quantity, name='decrease_quantity'),
path('wishlist/', views.wishlist_view, name='wishlist'),
path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),


path('search/', search_view, name='search'),


]