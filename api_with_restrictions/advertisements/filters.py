import django_filters
from django_filters import rest_framework as filters, DateTimeFromToRangeFilter

from advertisements.models import AdvertisementStatusChoice, Advertisement, CustomUser



class AdvertisementFilter(filters.FilterSet):
    """Фильтры для объявлений по диапазону дат создания."""
    created_at = filters.DateTimeFromToRangeFilter(
        field_name='created_at',
        label='Диапазон дат создания (формат: ГГГГ-ММ-ДД)'
    )

    """Фильтры для объявлений по диапазону дат создания."""
    updated_at = filters.DateTimeFromToRangeFilter(
        field_name='updated_at',
        label='Диапазон дат обновления (формат: ГГГГ-ММ-ДД)'
    )

    """Другие фильтры"""
    status = filters.ChoiceFilter(choices=AdvertisementStatusChoice.choices)
    creator = filters.NumberFilter(field_name='creator_id')

    class Meta:
        model = Advertisement
        fields = ["creator", "title", "created_at"]

class UserFilter(filters.FilterSet):
    """Фильтры для пользователей."""
    status = django_filters.ChoiceFilter(
        choices = CustomUser.choices
    )