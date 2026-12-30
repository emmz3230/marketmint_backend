from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import (
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserSerializer,
)

User = get_user_model()

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    Register a new user (defaults to customer)
    """
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        
        # Generate tokens for the new user immediately to allow instant usage
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "message": "User registered successfully",
            "user": UserSerializer(user).data,
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }, status=status.HTTP_201_CREATED)
        
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    Login endpoint which returns JWT access and refresh tokens
    """
    email = request.data.get('email')
    password = request.data.get('password')

    if not email or not password:
        return Response(
            {"error": "Please provide both email and password"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = authenticate(username=email, password=password)

    if user is None:
        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    refresh = RefreshToken.for_user(user)

    return Response({
        "message": "Login successful",
        "user": UserSerializer(user).data, 
        "access": str(refresh.access_token),
        "refresh": str(refresh)
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    """
    Get current logged-in user profile
    """
    serializer = UserSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_request(request):
    serializer = PasswordResetRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    email = serializer.validated_data['email'].lower()
    user = User.objects.filter(email__iexact=email, is_active=True).first()

    if user:
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        reset_url = f"{settings.PASSWORD_RESET_URL.rstrip('/')}/{uid}/{token}/"
        send_mail(
            subject='Reset your Marketmint password',
            message=(
                'Use the link below to reset your Marketmint password:\n\n'
                f'{reset_url}\n\n'
                'If you did not request a password reset, ignore this email.'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

    return Response(
        {'message': 'If an account exists for that email, reset instructions have been sent.'},
        status=status.HTTP_200_OK,
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_confirm(request):
    serializer = PasswordResetConfirmSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        uid = urlsafe_base64_decode(serializer.validated_data['uid']).decode()
        user = User.objects.get(pk=uid, is_active=True)
    except (UnicodeDecodeError, ValueError, TypeError, User.DoesNotExist):
        return Response(
            {'error': 'The password reset link is invalid or has expired.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not default_token_generator.check_token(
        user,
        serializer.validated_data['token'],
    ):
        return Response(
            {'error': 'The password reset link is invalid or has expired.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user.set_password(serializer.validated_data['password'])
    user.save(update_fields=['password'])
    return Response(
        {'message': 'Password reset successfully.'},
        status=status.HTTP_200_OK,
    )


from .permissions import IsAdminUser
from django.db.models import Sum, Count
from django.db import models

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_dashboard_stats(request):
    """
    Get aggregated statistics for the admin dashboard.
    """
    from vendors.models import Vendor
    from products.models import Product, Category
    from orders.models import Order, OrderItem
    
    total_vendors = Vendor.objects.filter(is_approved=True).count()
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    
    revenue_agg = Order.objects.filter(is_paid=True).aggregate(total=Sum('total_price'))
    total_revenue = revenue_agg['total'] or 0.00
    
    # Best selling vendors
    best_vendors = Vendor.objects.annotate(
        orders_count=Count('orders', filter=models.Q(orders__is_paid=True))
    ).order_by('-orders_count')[:5]
    top_vendors_data = [{"name": v.store_name, "value": v.orders_count} for v in best_vendors if v.orders_count > 0]
    
    # Best selling products
    best_products = Product.objects.annotate(
        units_sold=Sum('order_items__quantity', filter=models.Q(order_items__order__is_paid=True))
    ).order_by('-units_sold')[:5]
    top_products_data = [{"name": p.name[:25] + '...' if len(p.name) > 25 else p.name, "value": p.units_sold or 0} for p in best_products if p.units_sold and p.units_sold > 0]
    
    # Best selling categories
    best_categories = Category.objects.annotate(
        units_sold=Sum('products__order_items__quantity', filter=models.Q(products__order_items__order__is_paid=True))
    ).order_by('-units_sold')[:5]
    top_categories_data = [{"name": c.name, "value": c.units_sold or 0} for c in best_categories if c.units_sold and c.units_sold > 0]
    
    return Response({
        "metrics": {
            "total_vendors": total_vendors,
            "total_products": total_products,
            "total_orders": total_orders,
            "total_revenue": round(total_revenue, 2),
        },
        "charts": {
            "top_vendors": top_vendors_data,
            "top_products": top_products_data,
            "top_categories": top_categories_data
        }
    }, status=status.HTTP_200_OK)
