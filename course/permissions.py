from rest_framework.permissions import BasePermission


class IsModerator(BasePermission):
    """Пользователь входит в группу 'moderators'."""
    def has_permission(self, request, view):
        return request.user.groups.filter(name='moderators').exists()


class IsOwnerOrModerator(BasePermission):
    """
    Задание 2 и 3:
    - Модератор: GET, PUT, PATCH (без POST и DELETE) для любых объектов.
    - Владелец: полный доступ к своим объектам.
    """

    def has_permission(self, request, view):
        # POST (создание) — модераторам запрещено
        if request.method == 'POST':
            return not request.user.groups.filter(name='moderators').exists()
        return True

    def has_object_permission(self, request, view, obj):
        # Модератор: чтение + редактирование, но НЕ удаление
        if request.user.groups.filter(name='moderators').exists():
            if request.method == 'DELETE':
                return False
            return True

        # Обычный пользователь — только свой объект
        return obj.owner == request.user