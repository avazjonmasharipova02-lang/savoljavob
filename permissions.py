from rest_framework.permissions import SAFE_METHODS, BasePermission


def is_moderator(user):
    return bool(user and user.is_authenticated and (user.is_staff or user.role == "moderator"))


class IsModerator(BasePermission):
    message = "Bu amal faqat moderator uchun."

    def has_permission(self, request, view):
        return is_moderator(request.user)


class IsModeratorOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or is_moderator(request.user)


class IsAuthorOrModerator(BasePermission):
    """O'qish hammaga, yozish kirganlarga, o'zgartirish muallif yoki moderatorga."""

    message = "Faqat muallif yoki moderator o'zgartira oladi."

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return is_moderator(request.user) or obj.author_id == request.user.id
