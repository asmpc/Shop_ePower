from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext

from shop_epower.finance.models import (
    CustomerAccount,
    CustomerAccountStatus,
    CustomerAccountStatusHistory,
    CustomerAccountType,
)


def create_personal_customer_account(
    *,
    user,
):
    if user.pk is None:
        raise ValidationError(gettext("User must be saved before creating a customer account."))

    account, _ = CustomerAccount.objects.get_or_create(
        user=user,
        account_type=CustomerAccountType.PERSONAL,
    )

    return account


def create_legal_customer_account(
    *,
    legal_profile,
):
    if legal_profile.pk is None:
        raise ValidationError(
            gettext("Legal profile must be saved before creating a legal customer account.")
        )

    if not legal_profile.is_legal_entity:
        raise ValidationError(gettext("Legal profile must be enabled for legal purchasing."))

    if not legal_profile.company_name.strip():
        raise ValidationError(
            gettext("Company name is required to create a legal customer account.")
        )

    if not legal_profile.tax_id.strip():
        raise ValidationError(gettext("Tax ID is required to create a legal customer account."))

    if not legal_profile.legal_address.strip():
        raise ValidationError(
            gettext("Legal address is required to create a legal customer account.")
        )

    if not legal_profile.bank_name.strip():
        raise ValidationError(
            gettext("Bank name is required to create a legal customer account.")
        )

    if not legal_profile.bank_account.strip():
        raise ValidationError(
            gettext("Bank account is required to create a legal customer account.")
        )

    account, _ = CustomerAccount.objects.get_or_create(
        user=legal_profile.user,
        account_type=CustomerAccountType.LEGAL,
        defaults={
            "legal_profile": legal_profile,
            "legal_tax_id_snapshot": legal_profile.tax_id,
        },
    )

    return account


@transaction.atomic
def change_customer_account_status(
    *,
    account,
    new_status,
    reason,
    changed_by=None,
):
    if account.pk is None:
        raise ValidationError(
            gettext("Customer account must be saved before changing its status.")
        )

    if new_status not in CustomerAccountStatus.values:
        raise ValidationError(gettext("Unsupported customer account status."))

    if not reason or not reason.strip():
        raise ValidationError(gettext("Status change reason is required."))

    locked_account = CustomerAccount.objects.select_for_update().get(pk=account.pk)

    if locked_account.status == new_status:
        raise ValidationError(gettext("Customer account already has the requested status."))

    old_status = locked_account.status

    locked_account.status = new_status
    locked_account.save(
        update_fields=[
            "status",
            "updated_at",
        ]
    )

    CustomerAccountStatusHistory.objects.create(
        account=locked_account,
        old_status=old_status,
        new_status=new_status,
        reason=reason,
        changed_by=changed_by,
    )

    return locked_account


@transaction.atomic
def correct_legal_account_tax_id(*, legal_profile):
    if not legal_profile.tax_id or not legal_profile.tax_id.strip():
        raise ValidationError(
            gettext("Tax ID is required to correct a legal customer account.")
        )

    account = (
        CustomerAccount.objects.select_for_update()
        .get(
            legal_profile=legal_profile,
            account_type=CustomerAccountType.LEGAL,
        )
    )

    if account.legal_tax_id_snapshot == legal_profile.tax_id:
        return account

    if account.transactions.exists():
        raise ValidationError(
            gettext("Legal tax ID cannot be changed after financial activity.")
        )

    account.legal_tax_id_snapshot = legal_profile.tax_id
    account.save(update_fields=["legal_tax_id_snapshot"])
    return account
