# راه‌اندازی روی هاست بدون VPS

اگر VPS نداری و فقط هاست داری، بهتر است ربات با **Webhook** اجرا شود؛ یعنی تلگرام هر پیام را به یک آدرس HTTPS روی هاستت می‌فرستد. این روش برای هاست‌های cPanel / DirectAdmin که قابلیت Python App دارند مناسب‌تر از اجرای دائمی `python bot.py` است.

## نیازمندی‌های هاست

- دامنه یا ساب‌دامنه با SSL فعال؛ مثل `https://bot.example.com`
- قابلیت اجرای Python App / Passenger / WSGI
- امکان تنظیم متغیر محیطی
- دسترسی Terminal یا امکان نصب پکیج‌های `requirements.txt`

## مراحل کلی در cPanel

1. وارد **Setup Python App** شو.
2. نسخه Python 3.11 یا بالاتر را انتخاب کن.
3. مسیر پروژه را روی همین پوشه تنظیم کن.
4. فایل اجرای WSGI را `passenger_wsgi.py` قرار بده.
5. متغیرهای محیطی را تنظیم کن:
   - `BOT_TOKEN`: توکن ربات از BotFather
   - `WEBHOOK_SECRET`: یک متن سخت و خصوصی؛ مثلا `my-secret-9281`
6. پکیج‌ها را نصب کن:

```bash
pip install -r requirements.txt
```

7. اپلیکیشن Python را Restart کن.
8. وبهوک تلگرام را ست کن. اگر دامنه تو `https://bot.example.com` و مقدار `WEBHOOK_SECRET` برابر `my-secret-9281` است، آدرس وبهوک می‌شود:

```text
https://bot.example.com/telegram/my-secret-9281
```

برای ثبت وبهوک، این آدرس را در مرورگر باز کن و مقادیر را جایگزین کن:

```text
https://api.telegram.org/bot<BOT_TOKEN>/setWebhook?url=https://bot.example.com/telegram/<WEBHOOK_SECRET>
```

## اگر هاست Python App ندارد

در این حالت ربات تلگرام روی آن هاست قابل اجرای درست نیست. دو راه داری:

1. یک هاست Python/Node بگیری که Webhook و WSGI/ASGI بدهد.
2. از سرویس‌های رایگان/ارزان مثل Render، Railway یا PythonAnywhere استفاده کنی.

## نکته

فایل `bot.py` هنوز برای اجرای لوکال یا VPS با polling قابل استفاده است، اما برای هاست معمولی باید از `app.py` و `passenger_wsgi.py` استفاده کنی.
