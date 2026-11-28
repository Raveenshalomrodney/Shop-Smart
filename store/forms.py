from django import forms

from . import payment

PAYMENT_CHOICES = [
    ("COD", "💵 Cash on Delivery"),
    ("UPI", "📱 UPI"),
    ("CARD", "💳 Credit / Debit Card"),
    ("NET", "🏦 Net Banking"),
]

BANKS = [
    ("", "Select your bank"),
    ("SBI", "State Bank of India"),
    ("HDFC", "HDFC Bank"),
    ("ICICI", "ICICI Bank"),
    ("AXIS", "Axis Bank"),
    ("PNB", "Punjab National Bank"),
]


class CheckoutForm(forms.Form):
    # delivery details
    full_name = forms.CharField(max_length=100, label="Full name")
    phone = forms.CharField(max_length=10, label="Mobile number",
                            widget=forms.TextInput(attrs={"placeholder": "10-digit mobile number"}))
    address = forms.CharField(label="Address",
                              widget=forms.Textarea(attrs={"rows": 2, "placeholder": "House no, street, area"}))
    city = forms.CharField(max_length=60, label="City")
    pincode = forms.CharField(max_length=6, label="PIN code",
                              widget=forms.TextInput(attrs={"placeholder": "6-digit PIN code"}))

    # payment
    payment_method = forms.ChoiceField(choices=PAYMENT_CHOICES, initial="COD", widget=forms.RadioSelect)
    upi_id = forms.CharField(required=False, label="UPI ID",
                             widget=forms.TextInput(attrs={"placeholder": "name@upi", "autocomplete": "off"}))
    card_number = forms.CharField(required=False, label="Card number",
                                  widget=forms.TextInput(attrs={"placeholder": "4111 1111 1111 1111",
                                                                "maxlength": "23", "autocomplete": "off"}))
    card_name = forms.CharField(required=False, label="Name on card",
                                widget=forms.TextInput(attrs={"autocomplete": "off"}))
    card_expiry = forms.CharField(required=False, label="Expiry (MM/YY)",
                                  widget=forms.TextInput(attrs={"placeholder": "MM/YY", "maxlength": "5",
                                                                "autocomplete": "off"}))
    card_cvv = forms.CharField(required=False, label="CVV",
                               widget=forms.PasswordInput(attrs={"placeholder": "123", "maxlength": "4",
                                                                 "autocomplete": "off"}))
    bank = forms.ChoiceField(required=False, choices=BANKS, label="Choose your bank")

    def clean_phone(self):
        value = self.cleaned_data["phone"].strip()
        if not payment.valid_phone(value):
            raise forms.ValidationError("Enter a valid 10-digit mobile number.")
        return value

    def clean_pincode(self):
        value = self.cleaned_data["pincode"].strip()
        if not payment.valid_pincode(value):
            raise forms.ValidationError("Enter a valid 6-digit PIN code.")
        return value

    def clean(self):
        cleaned = super().clean()
        method = cleaned.get("payment_method")

        if method == "UPI":
            if not payment.valid_upi(cleaned.get("upi_id")):
                self.add_error("upi_id", "Enter a valid UPI ID, for example name@upi")

        elif method == "CARD":
            number = payment.clean_card_number(cleaned.get("card_number"))
            if payment.valid_card_number(number):
                cleaned["card_number"] = number
            else:
                self.add_error("card_number", "Enter a valid card number. Demo card: 4111 1111 1111 1111")
            if not (cleaned.get("card_name") or "").strip():
                self.add_error("card_name", "Enter the name on the card.")
            if not payment.valid_expiry(cleaned.get("card_expiry")):
                self.add_error("card_expiry", "Enter a valid future expiry date as MM/YY.")
            if not payment.valid_cvv(cleaned.get("card_cvv")):
                self.add_error("card_cvv", "Enter the 3 or 4 digit CVV.")

        elif method == "NET":
            if not cleaned.get("bank"):
                self.add_error("bank", "Please choose your bank.")

        return cleaned
