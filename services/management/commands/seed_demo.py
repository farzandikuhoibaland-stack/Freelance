from datetime import timedelta

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from orders.models import Order
from services.models import Category, Favorite, Review, Service

DEMO = settings.BASE_DIR / 'demo'
PASSWORD = 'demo-pass-2026'

USERS = [
    ('dilnoza_design', 'Dilnoza', 'Rahimova', '+998901112233', 'tashkent',
     'Graphic designer. I make logos, menus and packages for small businesses.'),
    ('jasur_dev', 'Jasur', 'Toshmatov', '+998902223344', 'samarkand',
     'Python and Django developer. I build websites and Telegram bots.'),
    ('malika_lingua', 'Malika', 'Yusupova', '+998903334455', 'bukhara',
     'Translator: Uzbek, Russian, English. I also record voice-overs.'),
    ('timur_video', 'Timur', 'Saidov', '+998904445566', 'fergana',
     'I edit videos and photos. Weddings, Reels, products.'),
    ('sardor_ads', 'Sardor', 'Qodirov', '+998905556677', 'andijan',
     'Marketing for Telegram, Instagram and Google.'),
    ('aziza', 'Aziza', 'Nazarova', '+998906667788', 'tashkent', 'I have a small flower shop.'),
    ('bekzod', 'Bekzod', 'Umarov', '', 'namangan', 'I am opening a cafe.'),
    ('kamola', 'Kamola', 'Ergasheva', '+998908889900', 'tashkent', ''),
    ('otabek', 'Otabek', 'Mirzayev', '', 'other', 'I sell handmade shoes online.'),
]

SERVICES = [
    ('I will design a modern logo', 'Design', 'dilnoza_design', 450000, 4, True,
     'You get 3 different ideas, then I finish the one you like. Files: SVG, PNG and PDF. Two rounds of changes are included.'),
    ('I will design business cards', 'Design', 'dilnoza_design', 120000, 2, True,
     'A two-sided business card, ready for print. Send me your logo and contacts, I will do the rest.'),
    ('I will make 9 Instagram post templates', 'Design', 'dilnoza_design', 280000, 3, True,
     'Nine templates in your colors. You can change the text and photos yourself in Canva or Figma.'),
    ('I will design a label for your product', 'Design', 'dilnoza_design', 600000, 7, True,
     'A label for a jar, bottle or box. I check the size with your printing house before we finish.'),
    ('I will design a menu for your restaurant', 'Design', 'dilnoza_design', 350000, 5, True,
     'Up to 8 pages with dishes and prices. You get a file for print and a light one for a QR code.'),
    ('I will make a landing page for your business', 'Websites', 'jasur_dev', 1500000, 7, True,
     'One long page: what you sell, prices, reviews and a contact form. It works well on phones and opens fast.'),
    ('I will build an online shop with Django', 'Websites', 'jasur_dev', 6500000, 30, True,
     'Catalog, cart, orders and an admin panel where you add products yourself. One month of support is included.'),
    ('I will create a portfolio website', 'Websites', 'jasur_dev', 900000, 5, True,
     'A simple site for a photographer, designer or artist. Your works, a page about you and your contacts.'),
    ('I will fix bugs in your Django project', 'Websites', 'jasur_dev', 200000, 1, True,
     'Send me the error and the code. I will find the problem, fix it and explain what was wrong.'),
    ('I will make your website work on phones', 'Websites', 'jasur_dev', 400000, 3, False,
     'I change the styles of your site, so that it is easy to read and use on any phone screen.'),
    ('I will translate from Uzbek to English', 'Translation', 'malika_lingua', 80000, 1, True,
     'The price is for one page (1800 characters). Articles, letters, websites. A natural text, not a machine translation.'),
    ('I will translate documents from Russian to Uzbek', 'Translation', 'malika_lingua', 100000, 2, True,
     'Contracts, certificates and instructions. The price is for one page. I keep the same format as in your document.'),
    ('I will make English subtitles for your video', 'Translation', 'malika_lingua', 250000, 3, True,
     'Up to 20 minutes of video in Uzbek or Russian. You get an SRT file that is ready for YouTube.'),
    ('I will write your CV in English', 'Translation', 'malika_lingua', 150000, 2, True,
     'Send me your experience in any language. I will write a clear one-page CV in English and a short cover letter.'),
    ('I will edit your wedding video', 'Video', 'timur_video', 2200000, 14, True,
     'A full film of up to 60 minutes and a short 3-minute version for friends. Color, music and titles are included.'),
    ('I will edit 5 Reels for your page', 'Video', 'timur_video', 500000, 4, True,
     'You send the videos, I cut them, add subtitles and music. Five Reels of up to 40 seconds each.'),
    ('I will make an animated intro for your channel', 'Video', 'timur_video', 300000, 3, True,
     'A 5-second intro with your logo and sound. Good for YouTube and Telegram channels.'),
    ('I will make a video about your product', 'Video', 'timur_video', 850000, 6, False,
     'A 30-second video that shows your product from all sides. You send the product to my studio in Fergana.'),
    ('I will set up ads for your Telegram channel', 'Marketing', 'sardor_ads', 700000, 5, True,
     'I find channels with your audience, write 3 ad texts and send you a report with the results.'),
    ('I will set up Google Ads for your shop', 'Marketing', 'sardor_ads', 950000, 4, True,
     'Key words, ad texts and settings. The money for the ads themselves is paid separately to Google.'),
    ('I will write a content plan for one month', 'Marketing', 'sardor_ads', 320000, 3, True,
     'Thirty ideas for posts with short texts for Instagram or Telegram. I study your business before I start.'),
    ('I will build a Telegram bot for your shop', 'Bots', 'jasur_dev', 1800000, 10, True,
     'Clients see the catalog, add products to the cart and send an order. You get every order in your Telegram.'),
    ('I will build a delivery bot with a map', 'Bots', 'jasur_dev', 3200000, 21, True,
     'The client sends a location, the courier sees the way, and you see the status of all orders.'),
    ('I will automate your Excel reports', 'Bots', 'sardor_ads', 260000, 2, True,
     'Send me your tables. I will make a file that counts everything itself and draws the charts.'),
    ('I will record a voice-over in Uzbek', 'Audio', 'malika_lingua', 180000, 1, True,
     'A clear female voice for ads, lessons and videos. Up to 3 minutes. You get WAV and MP3 files.'),
    ('I will clean the sound of your podcast', 'Audio', 'timur_video', 220000, 2, True,
     'I remove noise, long pauses and make the voices equally loud. Up to 60 minutes of recording.'),
    ('I will write a short jingle for your ad', 'Audio', 'timur_video', 750000, 6, False,
     'Original music of 10 to 20 seconds. You can use it in your ads without any extra payment.'),
    ('I will edit and retouch 20 photos', 'Photo', 'timur_video', 240000, 2, True,
     'Color, light and natural skin. I keep people looking like themselves. You get JPG files in full size.'),
    ('I will remove the background from 50 photos', 'Photo', 'dilnoza_design', 160000, 1, True,
     'Clean product photos on a white or transparent background, ready for Uzum, OLX or your own shop.'),
]

ORDERS = [
    (1, 'aziza', 'done', 52), (1, 'bekzod', 'done', 47), (1, 'kamola', 'done', 33),
    (1, 'otabek', 'pending', 1), (5, 'bekzod', 'done', 40), (2, 'aziza', 'done', 38),
    (4, 'kamola', 'in_progress', 4), (29, 'otabek', 'done', 21), (3, 'aziza', 'pending', 0),
    (6, 'aziza', 'done', 45), (6, 'bekzod', 'done', 30), (7, 'otabek', 'in_progress', 12),
    (9, 'sardor_ads', 'done', 18), (22, 'aziza', 'pending', 2), (22, 'otabek', 'done', 28),
    (11, 'jasur_dev', 'done', 25), (14, 'kamola', 'done', 16), (13, 'timur_video', 'in_progress', 2),
    (12, 'bekzod', 'cancelled', 20), (25, 'sardor_ads', 'done', 11), (15, 'kamola', 'done', 36),
    (16, 'aziza', 'in_progress', 3), (28, 'otabek', 'done', 14), (17, 'jasur_dev', 'cancelled', 9),
    (19, 'bekzod', 'done', 23), (21, 'aziza', 'done', 15), (24, 'dilnoza_design', 'done', 8),
    (20, 'otabek', 'pending', 1), (23, 'bekzod', 'cancelled', 6), (16, 'kamola', 'done', 13),
]

REQUIREMENTS = [
    'I need it for my small business. Please use calm colors and keep it simple. I can send examples today.',
    'We open in two weeks, so the time is important. I will send all the texts and photos after you accept.',
    'I tried to do it myself, but the result was not good. Please look at my page first and tell me your ideas.',
    'It is for young people from 18 to 25. It must look modern and work well on a phone.',
]

REVIEWS = [
    (1, 'aziza', 5, 'The logo is exactly what my flower shop needed. Three ideas, and all of them were good.'),
    (1, 'bekzod', 5, 'Fast and friendly. She changed the color two times and never complained.'),
    (1, 'kamola', 4, 'A nice logo. It took one day more than planned, but the result is great.'),
    (5, 'bekzod', 5, 'Guests in my cafe say that the menu looks expensive. Thank you!'),
    (29, 'otabek', 4, 'All 50 photos were ready in the evening of the same day.'),
    (6, 'aziza', 5, 'My first website! Clients now find the prices themselves and call me less.'),
    (6, 'bekzod', 4, 'Good work. I wanted a little more animation, but the page opens very fast.'),
    (9, 'sardor_ads', 5, 'He found the bug in 20 minutes and explained it in simple words.'),
    (22, 'otabek', 3, 'The bot works, but we needed a few extra days to fix the cart.'),
    (11, 'jasur_dev', 5, 'Very natural English. My foreign client had no questions.'),
    (14, 'kamola', 5, 'I sent this CV to three companies and two of them called me back.'),
    (25, 'sardor_ads', 4, 'A pleasant voice and clean sound. One word had to be recorded again.'),
    (15, 'kamola', 5, 'My mother cried when she watched the film. The best memory of our day.'),
    (28, 'otabek', 4, 'The shoes look real and the colors are correct. I will order again.'),
    (19, 'bekzod', 3, 'We got new people in the channel, but fewer than I hoped for.'),
    (21, 'aziza', 4, 'Thirty useful ideas. I have already used half of them.'),
]

FAVORITES = [
    (1, 'aziza'), (7, 'aziza'), (22, 'aziza'), (16, 'aziza'), (5, 'bekzod'), (23, 'bekzod'),
    (15, 'kamola'), (14, 'kamola'), (1, 'kamola'), (7, 'otabek'), (29, 'otabek'),
    (11, 'jasur_dev'), (24, 'dilnoza_design'), (9, 'sardor_ads'),
]


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **options):
        if User.objects.filter(username='dilnoza_design').exists():
            print('Demo data is already here.')
            return

        now = timezone.now()
        users = {}
        services = {}

        for username, first_name, last_name, phone, city, bio in USERS:
            user = User(
                username=username, email=f'{username}@example.com',
                first_name=first_name, last_name=last_name, phone=phone, city=city, bio=bio,
            )
            user.set_password(PASSWORD)
            with open(DEMO / 'avatars' / f'{username}.jpg', 'rb') as photo:
                user.avatar.save(f'{username}.jpg', File(photo))
            users[username] = user

        for number, row in enumerate(SERVICES, start=1):
            title, category, freelancer, price, days, is_active, description = row
            category = Category.objects.get_or_create(name=category)[0]
            service = Service(
                title=title, description=description, category=category,
                freelancer=users[freelancer], price=price, delivery_days=days,
                is_active=is_active, views=number * 7,
            )
            with open(DEMO / 'covers' / f'{number:02d}.jpg', 'rb') as photo:
                service.photo.save(f'{number:02d}.jpg', File(photo))
            services[number] = service

        for index, (number, client, status, days) in enumerate(ORDERS):
            order = Order.objects.create(
                service=services[number], client=users[client], status=status,
                price=services[number].price,
                requirements=REQUIREMENTS[index % len(REQUIREMENTS)],
            )
            date = now - timedelta(days=days)
            Order.objects.filter(pk=order.pk).update(created_at=date)

        for number, author, rating, text in REVIEWS:
            Review.objects.create(
                service=services[number], author=users[author], rating=rating, text=text
            )

        for number, username in FAVORITES:
            Favorite.objects.create(service=services[number], user=users[username])

        print('Demo data is ready. Password for all demo users:', PASSWORD)
