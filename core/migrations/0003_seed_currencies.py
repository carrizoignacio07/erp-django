from django.db import migrations


CURRENCIES = [
    ("ARS", "Argentine Peso", "$"),
    ("AUD", "Australian Dollar", "$"),
    ("BOB", "Bolivian Boliviano", "Bs."),
    ("BRL", "Brazilian Real", "R$"),
    ("CAD", "Canadian Dollar", "$"),
    ("CHF", "Swiss Franc", "CHF"),
    ("CLP", "Chilean Peso", "$"),
    ("CNY", "Chinese Yuan", "¥"),
    ("COP", "Colombian Peso", "$"),
    ("CRC", "Costa Rican Colón", "₡"),
    ("CZK", "Czech Koruna", "Kč"),
    ("DKK", "Danish Krone", "kr"),
    ("DOP", "Dominican Peso", "RD$"),
    ("EGP", "Egyptian Pound", "E£"),
    ("EUR", "Euro", "€"),
    ("GBP", "Pound Sterling", "£"),
    ("GTQ", "Guatemalan Quetzal", "Q"),
    ("HKD", "Hong Kong Dollar", "HK$"),
    ("HNL", "Honduran Lempira", "L"),
    ("IDR", "Indonesian Rupiah", "Rp"),
    ("ILS", "Israeli New Shekel", "₪"),
    ("INR", "Indian Rupee", "₹"),
    ("JPY", "Japanese Yen", "¥"),
    ("KRW", "South Korean Won", "₩"),
    ("MXN", "Mexican Peso", "$"),
    ("MYR", "Malaysian Ringgit", "RM"),
    ("NIO", "Nicaraguan Córdoba", "C$"),
    ("NOK", "Norwegian Krone", "kr"),
    ("NZD", "New Zealand Dollar", "$"),
    ("PAB", "Panamanian Balboa", "B/."),
    ("PEN", "Peruvian Sol", "S/"),
    ("PHP", "Philippine Peso", "₱"),
    ("PKR", "Pakistani Rupee", "₨"),
    ("PLN", "Polish Złoty", "zł"),
    ("PYG", "Paraguayan Guaraní", "₲"),
    ("SEK", "Swedish Krona", "kr"),
    ("SGD", "Singapore Dollar", "$"),
    ("THB", "Thai Baht", "฿"),
    ("TRY", "Turkish Lira", "₺"),
    ("TWD", "New Taiwan Dollar", "NT$"),
    ("UAH", "Ukrainian Hryvnia", "₴"),
    ("USD", "United States Dollar", "$"),
    ("UYU", "Uruguayan Peso", "$U"),
    ("VND", "Vietnamese Đồng", "₫"),
    ("ZAR", "South African Rand", "R"),
]


def seed_currencies(apps, schema_editor):
    Currency = apps.get_model("core", "Currency")
    for code, name, symbol in CURRENCIES:
        Currency.objects.get_or_create(
            code=code,
            defaults={"name": name, "symbol": symbol, "is_active": True},
        )


class Migration(migrations.Migration):
    dependencies = [("core", "0002_currency")]

    operations = [migrations.RunPython(seed_currencies, migrations.RunPython.noop)]
