# -*- coding: utf-8 -*-
"""
Uy_xayvonlari - Telegram bot (aiogram 3)
Foydalanuvchilarga uy hayvonlari haqida ma'lumot va maslahat beruvchi bot.
"""

import asyncio
import logging
import os
from dataclasses import dataclass, field
from typing import List

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)
from dotenv import load_dotenv

# .env fayldan sozlamalarni o'qish
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Aloqa uchun telefon raqam (foydalanuvchi bergan)
PHONE_NUMBER = "+998 91 771 72 86"
PHONE_TEL = "tel:+998917717286"

# Loglarni sozlash (xatolarni ko'rish uchun)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = Router()


# =========================
# MA'LUMOTLAR TUZILMASI
# =========================

@dataclass
class Animal:
    key: str
    name: str
    emoji: str
    image: str
    about: str
    food: str
    habitat: str
    care: str
    hygiene: str
    health: str
    diseases: str
    items: str
    tips: List[str] = field(default_factory=list)
    # Moslik mezonlari (AI tavsiya uchun)
    space: str = "kichik"  # kichik / o'rta / katta
    time_need: str = "o'rta"  # kam / o'rta / ko'p
    budget: str = "o'rta"  # kam / o'rta / ko'p
    difficulty: str = "o'rta"  # oson / o'rta / qiyin
    good_for_beginner: bool = True
    indoor_ok: bool = True
    outdoor_ok: bool = False


ANIMALS: List[Animal] = [
    Animal(
        key="cat",
        name="Mushuk",
        emoji="🐱",
        image="https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=800",
        about="Mushuklar mustaqil, toza va mehribon uy hayvonlaridir. Ular uy sharoitiga yaxshi moslashadi va ko'pchilik oilalar uchun qulay tanlov hisoblanadi.",
        food="Asosiy ratsion sifatida sifatli tayyor mushuk ovqati (quruq yoki ho'l) tavsiya etiladi. Toza suv doim bo'lishi kerak. Inson ovqati, ayniqsa shokolad, piyoz va suyakli taomlar berilmasin.",
        habitat="Uy ichida yashashi qulay. Unga tinch dam olish joyi, qum idishi va tirnoq charxlash uchun joy kerak. Deraza va balkonlar xavfsiz bo'lishi muhim.",
        care="Kuniga kamida 1-2 marta ovqatlantiring, suvini yangilang, qum idishini tozalang. Mushuk bilan o'ynash va e'tibor berish uning ruhiy holati uchun foydali.",
        hygiene="Qum idishini har kuni tozalang. Mo'ynasini haftada bir necha marta tarang. Kerak bo'lganda maxsus mushuk shampuni bilan yuving.",
        health="Yillik veterinariya ko'rigi va emlashlar muhim. Parazitlarga qarshi vositalar veterinarning tavsiyasiga ko'ra qo'llaniladi.",
        diseases="Ko'p uchraydigan muammolar: parazitlar, tish muammolari, buyrak yoki ovqat hazm qilish buzilishlari. Belgilar sezilsa, uy sharoitida davolamasdan veterinarga murojaat qiling.",
        items="Qum idishi va qum, oziq-ovqat idishlari, suv idishi, tirnoq charxlagich, tashish qutisi, o'yinchoqlar, taroq.",
        tips=[
            "Qum idishi tinch va qulay joyda bo'lsin.",
            "Mushukni birdaniga yangi ovqatga o'tkazmang.",
            "Tirnoq charxlagich qo'yish mebelni asraydi.",
            "O'yin va e'tibor mushukning stressini kamaytiradi.",
        ],
        space="kichik",
        time_need="o'rta",
        budget="o'rta",
        difficulty="oson",
        good_for_beginner=True,
        indoor_ok=True,
        outdoor_ok=False,
    ),
    Animal(
        key="dog",
        name="It",
        emoji="🐶",
        image="https://images.unsplash.com/photo-1543466835-00a7907e9de1?w=800",
        about="Itlar sodiq, faol va odamga yaqin hayvonlardir. Ular ko'proq e'tibor, tarbiya va kundalik mashg'ulot talab qiladi.",
        food="Yoshiga, kattaligiga va faoliyatiga mos sifatli it ovqati bering. Toza suv doim yetarli bo'lsin. Shirinlik, suyak va inson ovqatini nazoratsiz bermang.",
        habitat="Uyda yoki hovlida boqish mumkin, lekin xavfsiz va toza joy bo'lishi kerak. Itga dam olish joyi, soyali va yomg'irdan himoyalangan makon zarur.",
        care="Kuniga muntazam ovqatlantiring, sayr qildiring va o'yin uchun vaqt ajrating. Itlar tarbiya va e'tiborni juda yaxshi ko'radi.",
        hygiene="Mo'ynasini tarash, tirnoqlarini kuzatish, quloq va tish tozaligiga e'tibor berish kerak. Cho'miltirishni haddan oshirmang, kerakligiga qarab qiling.",
        health="Emlash, parazitlarga qarshi himoya va yillik veterinariya ko'rigi muhim. Belgilangan emlash jadvalini veterinardan aniqlang.",
        diseases="Ko'p uchraydigan muammolar: parazitlar, teri muammolari, quloq yallig'lanishi, ovqat hazm buzilishi. G'alati holatlarda veterinarga murojaat qiling.",
        items="Tasma, bo'yinbog' yoki jabduq, idishlar, yem, o'yinchoqlar, yotadigan joy, gigiyena vositalari.",
        tips=[
            "Itni kuniga kamida bir necha marta sayr qildiring.",
            "Tarbiya erta yoshdan boshlansa yaxshi bo'ladi.",
            "Faol itlarga ko'proq harakat va o'yin kerak.",
            "Itni uzoq vaqt yolg'iz qoldirmaslikka harakat qiling.",
        ],
        space="katta",
        time_need="ko'p",
        budget="o'rta",
        difficulty="o'rta",
        good_for_beginner=False,
        indoor_ok=True,
        outdoor_ok=True,
    ),
    Animal(
        key="rabbit",
        name="Quyon",
        emoji="🐰",
        image="https://images.unsplash.com/photo-1585110396000-c9ffd4e4b308?w=800",
        about="Quyonlar sokin, sezgir va ehtiyotkor hayvonlardir. Ular tinch muhitda yaxshi yashaydi va to'g'ri parvarish talab qiladi.",
        food="Asosiy ovqat - pichan. Bundan tashqari maxsus quyon yemi va toza sabzavotlar oz miqdorda beriladi. Toza suv doim bo'lishi kerak.",
        habitat="Keng va xavfsiz qafas yoki panjara bilan ajratilgan joy kerak. Pol silliq va quruq bo'lsin. To'g'ridan-to'g'ri quyosh va shamoldan himoya qiling.",
        care="Har kuni ovqat, suv va tozaligini tekshiring. Quyonni qo'rqitmaslik va sekin ushlash muhim. Yurish uchun xavfsiz joy ajratish foydali.",
        hygiene="Qafasni muntazam tozalang, nam joy qoldirmang. Yungini holatiga qarab tarang. Cho'miltirish odatda tavsiya etilmaydi.",
        health="Veterinariya ko'rigi, ayniqsa ishtaha yoki harakat o'zgarsa, muhim. Tishlari va hazm tizimi holatini kuzatib boring.",
        diseases="Ko'p uchraydigan muammolar: hazm buzilishi, tish o'sish muammolari, parazitlar. Ishtaha yo'qolsa yoki quyon sustlashsa, veterinarga murojaat qiling.",
        items="Keng qafas, pichan idishi, suv idishi, pichan, maxsus yem, yashirinadigan joycha.",
        tips=[
            "Pichan quyon ratsionining asosi bo'lishi kerak.",
            "Quyonni balanddan tushirib yubormang.",
            "Simlar va xavfli buyumlarni yashiring.",
            "Tinch muhit quyon uchun juda muhim.",
        ],
        space="o'rta",
        time_need="o'rta",
        budget="o'rta",
        difficulty="o'rta",
        good_for_beginner=True,
        indoor_ok=True,
        outdoor_ok=False,
    ),
    Animal(
        key="parrot",
        name="To'tiqush",
        emoji="🦜",
        image="https://images.unsplash.com/photo-1552728089-57bdde30beb3?w=800",
        about="To'tiqushlar faol, ovozli va qiziquvchan qushlardir. Ular diqqat va kundalik parvarish talab qiladi.",
        food="Maxsus to'tiqush don aralashmasi, oz miqdorda meva va sabzavotlar beriladi. Toza suv har kuni almashtirilishi kerak. Avokado va shokolad kabi zararli mahsulotlar berilmasin.",
        habitat="Keng qafas, o'tirish uchun tayoqchalar va xavfsiz joy kerak. Qafas toza havo bor, lekin skvoznyak bo'lmagan joyda tursin.",
        care="Kuniga ovqat va suvini yangilang, qafasini tozalang. To'tiqush bilan gaplashish va o'yinchoqlar berish uning faolligi uchun foydali.",
        hygiene="Qafas tagligini tez-tez tozalang, idishlarni yuvib turing. Qushni majburan cho'miltirmang, o'zi xohlasa suvda tozalanadi.",
        health="Rangi, ishtahasi va faolligi o'zgarsa, bu signal bo'lishi mumkin. Qush veterinari bilan ko'rik foydali.",
        diseases="Ko'p uchraydigan muammolar: pat muammolari, hazm buzilishi, nafas olish muammolari. Alomat bo'lsa veterinarga murojaat qiling.",
        items="Keng qafas, yem, suv idishi, o'tirish tayoqchalari, o'yinchoqlar, mineral tosh.",
        tips=[
            "Qafas deraza oldidagi skvoznyakda turmasin.",
            "To'tiqushga kundalik e'tibor bering.",
            "Zararli o'simlik va tutunni uzoq tuting.",
            "Qafas yetarlicha keng bo'lishi muhim.",
        ],
        space="kichik",
        time_need="o'rta",
        budget="kam",
        difficulty="oson",
        good_for_beginner=True,
        indoor_ok=True,
        outdoor_ok=False,
    ),
    Animal(
        key="fish",
        name="Baliq",
        emoji="🐠",
        image="https://images.unsplash.com/photo-1520301255226-bf5f144451c1?w=800",
        about="Akvarium baliqlari tinch va chiroyli uy hayvonlaridir. Ular ko'p joy egallamaydi, lekin suv sifati va to'g'ri parvarish juda muhim.",
        food="Baliq turiga mos maxsus yem bering. Ortiqcha ovqat bermang, chunki suv ifloslanadi. Odatda kuniga 1-2 marta oz miqdorda yetarli.",
        habitat="Toza akvarium, filtr, mos harorat va yorug'lik kerak. Akvariumni bevosita quyosh nuri tushadigan joyga qo'ymang.",
        care="Suv sifatini kuzating, filtrni tekshiring, oziq qoldiqlarini olib tashlang. Suvni almashtirish tartibini saqlang.",
        hygiene="Akvarium va jihozlarni muntazam tozalang, lekin barcha foydali muhitni birdaniga buzib yubormang. Toza suv ishlating.",
        health="Baliqning harakati, rangi va ishtahasi sog'liq haqida signal beradi. Yangi baliq qo'shishda ehtiyot bo'ling.",
        diseases="Ko'p uchraydigan muammolar: suv sifati yomonlashuvi, zamburug'li kasalliklar, parazitlar. Muammo bo'lsa akvarium mutaxassisi yoki veterinarga murojaat qiling.",
        items="Akvarium, filtr, suv isitgich (kerak bo'lsa), yem, toza suv uchun vositalar, dekorlar.",
        tips=[
            "Baliqqa ortiqcha ovqat bermang.",
            "Suvni birdaniga to'liq almashtirmang.",
            "Yangi baliqni ehtiyotkorlik bilan qo'shing.",
            "Akvarium hajmi baliq turiga mos bo'lsin.",
        ],
        space="kichik",
        time_need="kam",
        budget="o'rta",
        difficulty="o'rta",
        good_for_beginner=True,
        indoor_ok=True,
        outdoor_ok=False,
    ),
    Animal(
        key="hamster",
        name="Hamster",
        emoji="🐹",
        image="https://images.unsplash.com/photo-1425082661705-1834bfd09dca?w=800",
        about="Hamsterlar kichik, faol va qiziqarli hayvonlardir. Ular asosan kechqurun va tunda faol bo'ladi.",
        food="Maxsus hamster yemi, oz miqdorda sabzavot va meva beriladi. Toza suv doim bo'lishi kerak. Shirin va yog'li ovqatlardan saqlaning.",
        habitat="Xavfsiz qafas, panjara tagligi, yashirinadigan uycha va yugurish g'ildiragi kerak. Qafasni quyosh va shamoldan himoyalang.",
        care="Kuniga ovqat va suvini tekshiring, qafasni qisman tozalab turing. Hamsterni qo'lga o'rgatishda sabrli bo'ling.",
        hygiene="Qafasni muntazam tozalang, hojat joyini tez-tez almashtiring. Suv idishini yuvib turing.",
        health="Faolligi, yung holati va ishtahasi muhim belgilar. Og'irlik yo'qotish yoki yaralar bo'lsa veterinarga murojaat qiling.",
        diseases="Ko'p uchraydigan muammolar: hazm buzilishi, tumovlar, tish muammolari. Hamster juda kichik, shuning uchun muammo sezilsa tez veterinarga murojaat qiling.",
        items="Qafas, yem, suv idishi, g'ildirak, uycha, quruq taglik, o'yinchoqlar.",
        tips=[
            "Hamster ko'p turlari yolg'iz yashashni yaxshi ko'radi.",
            "G'ildirak xavfsiz va mos o'lchamda bo'lsin.",
            "Kunduzi dam olayotganda bezovta qilmang.",
            "Qafas panjaralari mayda bo'lishi kerak.",
        ],
        space="kichik",
        time_need="kam",
        budget="kam",
        difficulty="oson",
        good_for_beginner=True,
        indoor_ok=True,
        outdoor_ok=False,
    ),
    Animal(
        key="turtle",
        name="Toshbaqa",
        emoji="🐢",
        image="https://images.unsplash.com/photo-1437622368342-7a3d73a34c8f?w=800",
        about="Toshbaqalar sekin harakatlanuvchi, uzoq umr ko'radigan hayvonlardir. Ular tinch, lekin to'g'ri muhit va harorat talab qiladi.",
        food="Turi bo'yicha ratsion farq qiladi: ba'zi turlari ko'proq o'simlik, ba'zilari aralash oziq iste'mol qiladi. Aniq turini bilib, shunga mos ovqat bering.",
        habitat="Turiga qarab terrarium yoki akvaterrarium kerak. Harorat, yorug'lik va UVB yoritish muhim bo'lishi mumkin.",
        care="Oziqlanish, harorat va tozalikka muntazam e'tibor bering. Toshbaqani qo'lda ko'p ushlash stress berishi mumkin.",
        hygiene="Yashash joyini toza tuting, suvini (agar suvli tur bo'lsa) sifatli saqlang. Ovqat qoldiqlarini olib tashlang.",
        health="Faollik pasayishi, ishtaha yo'qolishi yoki qobiqdagi o'zgarishlar signal bo'lishi mumkin. Mutaxassis veterinardan maslahat oling.",
        diseases="Ko'p uchraydigan muammolar: vitamin yetishmovchiligi, qobiq muammolari, hazm buzilishi. Belgilar bo'lsa veterinarga murojaat qiling.",
        items="Terrarium/akvaterrarium, yoritish, harorat nazorati, mos yem, suv idishi yoki suv muhiti.",
        tips=[
            "Toshbaqa turini aniqlab, shunga mos sharoit qiling.",
            "Harorat va yoritishni nazorat qiling.",
            "Kichik bolalar bilan ehtiyotkor bo'ling.",
            "Uzoq umr ko'rishini hisobga olib qaror qiling.",
        ],
        space="o'rta",
        time_need="kam",
        budget="o'rta",
        difficulty="o'rta",
        good_for_beginner=False,
        indoor_ok=True,
        outdoor_ok=False,
    ),
    Animal(
        key="guinea_pig",
        name="Dengiz cho'chqasi",
        emoji="🐹",
        image="https://images.unsplash.com/photo-1548767797-d8c844163c4c?w=800",
        about="Dengiz cho'chqalari mehribon, ijtimoiy va ovozli mayda hayvonlardir. Ular e'tibor va toza yashash joyini yaxshi ko'radi.",
        food="Pichan asosiy oziq. Maxsus granul yem va vitamin C manbalari (masalan, mos sabzavotlar) muhim. Toza suv doim bo'lsin.",
        habitat="Keng qafas, quruq taglik, yashirinadigan uycha va tinch joy kerak. Pol tekis va oyoqqa qulay bo'lishi muhim.",
        care="Kuniga ovqat, suv va tozaligini tekshiring. Ular ijtimoiy hayvon, shuning uchun e'tibor va xavfsiz muloqot kerak.",
        hygiene="Qafasni muntazam tozalang, nam taglikni almashtiring. Yungini turiga qarab tarash kerak bo'lishi mumkin.",
        health="Ishtaha, faollik va vazn o'zgarishini kuzating. Vitamin C yetishmovchiligi muammoga olib kelishi mumkin.",
        diseases="Ko'p uchraydigan muammolar: vitamin C yetishmovchiligi, teri parazitlari, nafas yo'llari muammolari. Alomat bo'lsa veterinarga murojaat qiling.",
        items="Keng qafas, pichan, suv idishi, yem idishi, uycha, taglik, taroq.",
        tips=[
            "Pichan doim yetarli bo'lsin.",
            "Qafasni keng va quruq tuting.",
            "Sokin ushlab, qo'rqitmaslikka harakat qiling.",
            "Vitamin C manbalarini ratsionda unutmang.",
        ],
        space="o'rta",
        time_need="o'rta",
        budget="o'rta",
        difficulty="o'rta",
        good_for_beginner=True,
        indoor_ok=True,
        outdoor_ok=False,
    ),
    Animal(
        key="other",
        name="Boshqa uy hayvonlari",
        emoji="🐾",
        image="https://images.unsplash.com/photo-1450778869180-41d0601e046e?w=800",
        about="Uy hayvonlari faqat mushuk yoki it bilan cheklanmaydi. Har bir hayvonning o'ziga xos ehtiyoji, xarakteri va parvarish qoidalari bor.",
        food="Har bir tur uchun alohida ratsion kerak. Internetdagi tasodifiy maslahatlarga tayanmasdan, hayvon turiga mos ishonchli manba yoki mutaxassis tavsiyasiga amal qiling.",
        habitat="Hayvonning tabiiy ehtiyojiga mos xavfsiz muhit yarating. Joy hajmi, harorat, yorug'lik va xavfsizlikni oldindan rejalashtiring.",
        care="Yangi hayvon olishdan oldin uning parvarishi, oziqlanishi va mumkin bo'lgan xarajatlarini o'rganing. Mas'uliyat bilan qaror qiling.",
        hygiene="Tozalik har bir hayvon uchun muhim. Yashash joyini muntazam tozalang va gigiyena vositalarini alohida tuting.",
        health="Hayvon turiga qarab veterinariya ko'rigi va emlashlar farq qiladi. Mutaxassis veterinardan oldindan maslahat olish tavsiya etiladi.",
        diseases="Kasallik belgilari turlicha bo'lishi mumkin: ishtaha yo'qolishi, sustlik, xatti-harakat o'zgarishi. Shubha bo'lsa veterinarga murojaat qiling.",
        items="Turiga qarab yashash joyi, oziq-ovqat, suv idishi, tozalash vositalari va xavfsizlik jihozlari kerak bo'ladi.",
        tips=[
            "Hayvon olishdan oldin uning ehtiyojlarini o'rganing.",
            "Uy sharoitingiz hayvon uchun mosligini tekshiring.",
            "Favqulodda holat uchun veterinariya kontaktini saqlang.",
            "Hayvonni impuls bilan emas, mas'uliyat bilan oling.",
        ],
        space="o'rta",
        time_need="o'rta",
        budget="o'rta",
        difficulty="o'rta",
        good_for_beginner=False,
        indoor_ok=True,
        outdoor_ok=False,
    ),
]

ANIMALS_BY_KEY = {a.key: a for a in ANIMALS}

# =========================
# KLAVIATURALAR
# =========================

def main_menu() -> ReplyKeyboardMarkup:
    """Asosiy menyu tugmalari."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🐾 Hayvonlar turlari"), KeyboardButton(text="🤖 AI maslahatchi")],
            [KeyboardButton(text="❤️ Menga mos hayvonni top"), KeyboardButton(text="📚 Parvarish bo'yicha tavsiyalar")],
            [KeyboardButton(text="📞 Biz bilan bog'lanish"), KeyboardButton(text="ℹ️ Bot haqida")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Bo'limni tanlang...",
    )


def animals_menu() -> ReplyKeyboardMarkup:
    """Hayvonlar ro'yxati menyusi."""
    rows = []
    temp = []
    for animal in ANIMALS:
        temp.append(KeyboardButton(text=f"{animal.emoji} {animal.name}"))
        if len(temp) == 2:
            rows.append(temp)
            temp = []
    if temp:
        rows.append(temp)
    rows.append([KeyboardButton(text="⬅️ Asosiy menyu")])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def animal_detail_menu() -> ReplyKeyboardMarkup:
    """Tanlangan hayvon uchun amallar menyusi."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Parvarish tavsiyasi"), KeyboardButton(text="🛒 Kerakli buyumlar")],
            [KeyboardButton(text="❤️ Mosligini tekshirish"), KeyboardButton(text="🐾 Hayvonlar turlari")],
            [KeyboardButton(text="⬅️ Asosiy menyu")],
        ],
        resize_keyboard=True,
    )


def contact_keyboard() -> InlineKeyboardMarkup:
    """Telefon raqamini bosiladigan qilish uchun inline tugma."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"📞 Qo'ng'iroq qilish: {PHONE_NUMBER}", url=PHONE_TEL)]
        ]
    )


def skip_menu() -> ReplyKeyboardMarkup:
    """AI savollarida o'tkazib yuborish tugmasi."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="⏭ O'tkazib yuborish")], [KeyboardButton(text="⬅️ Bekor qilish")]],
        resize_keyboard=True,
    )


def yes_no_menu() -> ReplyKeyboardMarkup:
    """Ha/Yo'q menyusi."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Ha, bor"), KeyboardButton(text="Yo'q, yangisini olmoqchiman")],
            [KeyboardButton(text="Hali aniq emas")],
            [KeyboardButton(text="⬅️ Bekor qilish")],
        ],
        resize_keyboard=True,
    )


def place_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Uy ichida"), KeyboardButton(text="Hovlida")],
            [KeyboardButton(text="Ikkalasi ham mumkin")],
            [KeyboardButton(text="⬅️ Bekor qilish")],
        ],
        resize_keyboard=True,
    )


def time_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Kam (30 daqiqagacha)"), KeyboardButton(text="O'rtacha (1-2 soat)")],
            [KeyboardButton(text="Ko'p (2 soatdan ortiq)")],
            [KeyboardButton(text="⬅️ Bekor qilish")],
        ],
        resize_keyboard=True,
    )


def size_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Kichik"), KeyboardButton(text="O'rta")],
            [KeyboardButton(text="Katta"), KeyboardButton(text="Farqi yo'q")],
            [KeyboardButton(text="⬅️ Bekor qilish")],
        ],
        resize_keyboard=True,
    )


def budget_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Kam"), KeyboardButton(text="O'rtacha")],
            [KeyboardButton(text="Ko'p"), KeyboardButton(text="Aniq aytmayman")],
            [KeyboardButton(text="⬅️ Bekor qilish")],
        ],
        resize_keyboard=True,
    )


# =========================
# YORDAMCHI FUNKSIYALAR
# =========================

def format_phone_text() -> str:
    """Aloqa matni."""
    return (
        "📞 <b>Biz bilan bog'lanish</b>\n\n"
        "Savol yoki maslahat uchun quyidagi raqamga murojaat qilishingiz mumkin:\n"
        f"<b>{PHONE_NUMBER}</b>\n\n"
        "Telefon raqamiga bosib qo'ng'iroq qilishingiz mumkin."
    )


def find_animal_by_text(text: str) -> Animal | None:
    """Tugma matnidan hayvonni topish."""
    for animal in ANIMALS:
        if text == f"{animal.emoji} {animal.name}" or text.lower() == animal.name.lower():
            return animal
    return None


def animal_card(animal: Animal) -> str:
    """Hayvon haqida umumiy ma'lumot kartasi."""
    return (
        f"{animal.emoji} <b>{animal.name}</b>\n\n"
        f"<b>Umumiy ma'lumot:</b>\n{animal.about}\n\n"
        f"<b>🍽 Ovqatlanishi:</b>\n{animal.food}\n\n"
        f"<b>🏠 Yashash sharoiti:</b>\n{animal.habitat}\n\n"
        f"<b>🤲 Parvarish:</b>\n{animal.care}\n\n"
        f"<b>🧼 Tozalik va gigiyena:</b>\n{animal.hygiene}\n\n"
        f"<b>💉 Sog'liq va veterinariya:</b>\n{animal.health}\n\n"
        f"<b>⚠️ Ko'p uchraydigan muammolar:</b>\n{animal.diseases}\n\n"
        f"<b>🛒 Kerakli buyumlar:</b>\n{animal.items}\n\n"
        f"<i>Sog'liq bilan bog'liq muammolarda o'zingiz davolamasdan, veterinarga murojaat qiling.</i>"
    )


def animal_tips_text(animal: Animal) -> str:
    """Hayvon bo'yicha tavsiyalar matni."""
    tips_lines = "\n".join([f"• {t}" for t in animal.tips])
    return (
        f"📚 <b>{animal.emoji} {animal.name} uchun parvarish tavsiyalari</b>\n\n"
        f"{tips_lines}\n\n"
        f"<b>Kerakli buyumlar:</b>\n{animal.items}\n\n"
        f"<i>Eslatma: hayvon sog'lig'ida xavotirli belgilar bo'lsa, veterinarga murojaat qiling.</i>"
    )


def normalize_choice(text: str) -> str:
    return text.strip().lower()


def score_animal(animal: Animal, answers: dict) -> tuple[int, List[str]]:
    """Foydalanuvchi javoblariga ko'ra hayvonni baholash."""
    score = 0
    reasons: List[str] = []

    place = answers.get("place", "")
    time_av = answers.get("time", "")
    size = answers.get("size", "")
    budget = answers.get("budget", "")
    status = answers.get("status", "")
    preferred = answers.get("preferred", "")

    # Joy
    if "uy" in place and animal.indoor_ok:
        score += 2
        reasons.append("uy sharoitiga mos")
    if "hovli" in place and animal.outdoor_ok:
        score += 2
        reasons.append("hovli sharoitida boqish mumkin")
    if "ikkalasi" in place:
        score += 1

    # Vaqt
    if "kam" in time_av:
        if animal.time_need == "kam":
            score += 3
            reasons.append("kam vaqt talab qiladi")
        elif animal.time_need == "o'rta":
            score += 1
        else:
            score -= 2
    elif "o'rtacha" in time_av:
        if animal.time_need in ("kam", "o'rta"):
            score += 2
            reasons.append("kundalik parvarishi sizning vaqtingizga mos")
        else:
            score -= 1
    elif "ko'p" in time_av:
        score += 2
        if animal.time_need == "ko'p":
            reasons.append("ko'p e'tibor va faollikni yaxshi ko'radi")

    # O'lcham
    if "kichik" in size:
        if animal.space == "kichik":
            score += 2
            reasons.append("kichik hajmli")
        elif animal.space == "o'rta":
            score += 1
    elif "o'rta" in size:
        if animal.space in ("kichik", "o'rta"):
            score += 2
        else:
            score -= 1
    elif "katta" in size:
        if animal.space in ("o'rta", "katta"):
            score += 2
            reasons.append("katta hayvon uchun sharoitingiz mos kelishi mumkin")
    else:
        score += 1

    # Byudjet
    if "kam" in budget:
        if animal.budget == "kam":
            score += 2
            reasons.append("parvarish xarajati nisbatan kam")
        elif animal.budget == "o'rta":
            score += 1
        else:
            score -= 2
    elif "o'rtacha" in budget:
        if animal.budget in ("kam", "o'rta"):
            score += 2
        else:
            score -= 1
    elif "ko'p" in budget:
        score += 2

    # Tajriba/holat
    if "yangisini" in status or "hali" in status:
        if animal.good_for_beginner:
            score += 2
            reasons.append("yangi boshlovchilar uchun qulayroq")
        else:
            score -= 1

    # Foydalanuvchi aytgan hayvon turi
    if preferred and preferred not in ("o'tkazib yuborish", "otkazib yuborish", "⏭ o'tkazib yuborish"):
        if animal.name.lower() in preferred or animal.key in preferred:
            score += 4
            reasons.append("siz qiziqayotgan hayvon turi")

    return score, reasons


def recommend_animals(answers: dict, top_n: int = 3) -> List[tuple[Animal, int, List[str]]]:
    """Eng mos hayvonlarni tanlash."""
    scored: List[tuple[Animal, int, List[str]]] = []
    for animal in ANIMALS:
        if animal.key == "other":
            continue
        s, reasons = score_animal(animal, answers)
        # Sabablar takrorlanmasin
        uniq_reasons = []
        for r in reasons:
            if r not in uniq_reasons:
                uniq_reasons.append(r)
        scored.append((animal, s, uniq_reasons))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_n]


def format_recommendations(answers: dict) -> str:
    """Tavsiyalarni chiroyli matn qilish."""
    recs = recommend_animals(answers, top_n=3)
    if not recs:
        return "Hozircha mos tavsiya topilmadi. Iltimos, qayta urinib ko'ring."

    lines = ["❤️ <b>Sizga mos hayvonlar tavsiyasi</b>\n"]
    lines.append("Quyidagi tavsiyalar siz bergan javoblarga asoslandi. Yakuniy qarorni sharoitingiz va mas'uliyatingizni hisobga olib qabul qiling.\n")

    medals = ["1️⃣", "2️⃣", "3️⃣"]
    for i, (animal, _score, reasons) in enumerate(recs):
        reason_text = ", ".join(reasons[:3]) if reasons else "umumiy parvarish sharoiti sizga mos kelishi mumkin"
        lines.append(
            f"{medals[i]} {animal.emoji} <b>{animal.name}</b>\n"
            f"- Nega mos: {reason_text}.\n"
            f"- Parvarish murakkabligi: <b>{animal.difficulty}</b>.\n"
            f"- Kuniga ajratiladigan vaqt: <b>{animal.time_need}</b>.\n"
            f"- Taxminiy xarajat darajasi: <b>{animal.budget}</b>.\n"
            f"- Kerakli buyumlar: {animal.items}\n"
        )

    best = recs[0][0]
    lines.append(
        "<b>Hayvon olishdan oldin eslang:</b>\n"
        "• Hayvon o'yinchoq emas, u doimiy g'amxo'rlik talab qiladi.\n"
        "• Allergiya, vaqt va byudjet masalasini oldindan o'ylang.\n"
        "• Sog'liq muammolarida veterinarga murojaat qiling.\n\n"
        f"Masalan, <b>{best.name}</b> sizga mos variant bo'lishi mumkin, lekin uni olishdan oldin yashash sharoiti va parvarishga tayyorligingizni yana bir bor tekshiring."
    )
    return "\n".join(lines)


# =========================
# FSM HOLATLARI (AI MASLAHATCHI)
# =========================

class AdvisorStates(StatesGroup):
    preferred_animal = State()
    status = State()
    place = State()
    time = State()
    size = State()
    budget = State()


# =========================
# HANDLERLAR
# =========================

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    """ /start buyrug'i."""
    await state.clear()
    text = (
        "Assalomu alaykum! 👋\n\n"
        "Men <b>Uy hayvonlari bo'yicha AI maslahatchi</b> botman.\n\n"
        "Bu yerda siz:\n"
        "• uy hayvonlari haqida ma'lumot olasiz\n"
        "• parvarish bo'yicha tavsiyalar ko'rasiz\n"
        "• o'zingizga mos hayvonni tanlashda yordam olasiz\n\n"
        "Quyidagi menyudan bo'lim tanlang."
    )
    await message.answer(text, reply_markup=main_menu())


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    """Yordam."""
    await message.answer(
        "Yordam:\n"
        "• /start - botni qayta boshlash\n"
        "• /help - yordam\n\n"
        "Menyudan kerakli bo'limni tanlang.",
        reply_markup=main_menu(),
    )


@router.message(F.text == "⬅️ Asosiy menyu")
async def back_to_main(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Asosiy menyu:", reply_markup=main_menu())


@router.message(F.text == "⬅️ Bekor qilish")
async def cancel_flow(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Jarayon bekor qilindi. Asosiy menyudan davom etishingiz mumkin.", reply_markup=main_menu())


@router.message(F.text == "ℹ️ Bot haqida")
async def about_bot(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "ℹ️ <b>Bot haqida</b>\n\n"
        "Bu bot uy hayvonlari haqida foydali ma'lumot berish, parvarish bo'yicha tavsiya qilish va sizga mos hayvonni tanlashda yordam berish uchun yaratilgan.\n\n"
        "Bot tavsiyalari umumiy ma'lumot sifatida beriladi. Hayvon sog'lig'i bo'yicha jiddiy savollarda veterinarga murojaat qilish tavsiya etiladi.",
        reply_markup=main_menu(),
    )


@router.message(F.text == "📞 Biz bilan bog'lanish")
async def contact(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(format_phone_text(), reply_markup=contact_keyboard())
    await message.answer("Asosiy menyu:", reply_markup=main_menu())


@router.message(F.text == "🐾 Hayvonlar turlari")
async def show_animals(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "🐾 <b>Hayvonlar turlari</b>\n\nQaysi hayvon haqida ma'lumot olmoqchisiz? Tanlang:",
        reply_markup=animals_menu(),
    )

@router.message(F.text == "📚 Parvarish bo'yicha tavsiyalar")
async def care_tips_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    # Qaysi hayvon tanlanganini bilmaymiz, shuning uchun ro'yxat ko'rsatamiz
    await message.answer(
        "📚 <b>Parvarish bo'yicha tavsiyalar</b>\n\nQaysi hayvon uchun tavsiya kerak? Tanlang:",
        reply_markup=animals_menu(),
    )
    await state.update_data(mode="tips")


@router.message(F.text == "🛒 Kerakli buyumlar")
async def needed_items(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    animal_key = data.get("selected_animal")
    if not animal_key or animal_key not in ANIMALS_BY_KEY:
        await message.answer("Avval hayvon turini tanlang.", reply_markup=animals_menu())
        return
    animal = ANIMALS_BY_KEY[animal_key]
    await message.answer(
        f"🛒 <b>{animal.emoji} {animal.name} uchun kerakli buyumlar</b>\n\n{animal.items}",
        reply_markup=animal_detail_menu(),
    )


@router.message(F.text == "📚 Parvarish tavsiyasi")
async def selected_animal_tips(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    animal_key = data.get("selected_animal")
    if not animal_key or animal_key not in ANIMALS_BY_KEY:
        await message.answer("Avval hayvon turini tanlang.", reply_markup=animals_menu())
        return
    animal = ANIMALS_BY_KEY[animal_key]
    await message.answer(animal_tips_text(animal), reply_markup=animal_detail_menu())


@router.message(F.text == "❤️ Mosligini tekshirish")
async def suitability_from_animal(message: Message, state: FSMContext) -> None:
    """Tanlangan hayvon bo'yicha moslik savolini boshlash."""
    data = await state.get_data()
    animal_key = data.get("selected_animal")
    await state.clear()
    if animal_key:
        await state.update_data(preferred=ANIMALS_BY_KEY[animal_key].name.lower())
    await message.answer(
        "❤️ <b>Menga mos hayvonni top</b>\n\nKeling, bir nechta savolga javob bering.\n\n1/5. Sizda hozir uy hayvoni bormi yoki yangisini olmoqchimisiz?",
        reply_markup=yes_no_menu(),
    )
    await state.set_state(AdvisorStates.status)


# =========================
# AI MASLAHATCHI OQIMI
# =========================

@router.message(F.text.in_({"🤖 AI maslahatchi", "❤️ Menga mos hayvonni top"}))
async def start_advisor(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "🤖 <b>AI maslahatchi</b>\n\n"
        "Sizga mos hayvonni tavsiya qilishim uchun bir nechta savol beraman.\n\n"
        "1/6. Qaysi hayvon sizni qiziqtiryapti? (masalan: mushuk, it, quyon)\n"
        "Agar aniq bilmasangiz, 'O'tkazib yuborish' tugmasini bosing.",
        reply_markup=skip_menu(),
    )
    await state.set_state(AdvisorStates.preferred_animal)


@router.message(AdvisorStates.preferred_animal)
async def advisor_preferred(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if text == "⏭ O'tkazib yuborish":
        await state.update_data(preferred="")
    else:
        await state.update_data(preferred=text.lower())
    await message.answer(
        "2/6. Sizda hozir uy hayvoni bormi yoki yangisini olmoqchimisiz?",
        reply_markup=yes_no_menu(),
    )
    await state.set_state(AdvisorStates.status)


@router.message(AdvisorStates.status)
async def advisor_status(message: Message, state: FSMContext) -> None:
    await state.update_data(status=normalize_choice(message.text or ""))
    await message.answer(
        "3/6. Uyda yoki hovlida boqmoqchimisiz?",
        reply_markup=place_menu(),
    )
    await state.set_state(AdvisorStates.place)


@router.message(AdvisorStates.place)
async def advisor_place(message: Message, state: FSMContext) -> None:
    await state.update_data(place=normalize_choice(message.text or ""))
    await message.answer(
        "4/6. Hayvonga kuniga qancha vaqt ajrata olasiz?",
        reply_markup=time_menu(),
    )
    await state.set_state(AdvisorStates.time)


@router.message(AdvisorStates.time)
async def advisor_time(message: Message, state: FSMContext) -> None:
    await state.update_data(time=normalize_choice(message.text or ""))
    await message.answer(
        "5/6. Sizga kichik, o'rta yoki katta hayvon yoqadimi?",
        reply_markup=size_menu(),
    )
    await state.set_state(AdvisorStates.size)


@router.message(AdvisorStates.size)
async def advisor_size(message: Message, state: FSMContext) -> None:
    await state.update_data(size=normalize_choice(message.text or ""))
    await message.answer(
        "6/6. Hayvon uchun qancha mablag' ajratishingiz mumkin?",
        reply_markup=budget_menu(),
    )
    await state.set_state(AdvisorStates.budget)


@router.message(AdvisorStates.budget)
async def advisor_budget(message: Message, state: FSMContext) -> None:
    await state.update_data(budget=normalize_choice(message.text or ""))
    answers = await state.get_data()
    await state.clear()

    result_text = format_recommendations(answers)
    await message.answer(result_text, reply_markup=main_menu())
    await message.answer(
        "Batafsil ma'lumot olish uchun '🐾 Hayvonlar turlari' bo'limidan hayvonni tanlashingiz mumkin.",
        reply_markup=main_menu(),
    )

# =========================
# HAYVON TANLASH VA MA'LUMOT KO'RSATISH
# =========================

@router.message(F.text.func(lambda t: t is not None and find_animal_by_text(t) is not None))
async def animal_selected(message: Message, state: FSMContext) -> None:
    """Hayvon tanlanganda ma'lumot berish."""
    animal = find_animal_by_text(message.text)
    if not animal:
        return

    data = await state.get_data()
    mode = data.get("mode")

    # Agar tavsiyalar rejimi bo'lsa, tavsiya ko'rsatamiz
    if mode == "tips":
        await state.update_data(selected_animal=animal.key, mode="tips")
        await message.answer_photo(
            photo=animal.image,
            caption=animal_tips_text(animal),
            reply_markup=animal_detail_menu(),
        )
        return

    # Oddiy rejim: hayvon kartasi
    await state.update_data(selected_animal=animal.key, mode="info")
    await message.answer_photo(
        photo=animal.image,
        caption=animal_card(animal),
        reply_markup=animal_detail_menu(),
    )


# =========================
# NOMALUM XABARLAR
# =========================

@router.message()
async def fallback(message: Message, state: FSMContext) -> None:
    """Noma'lum xabarlar uchun javob."""
    # Agar foydalanuvchi matn yozgan bo'lsa va u hayvon nomiga o'xshasa, kichik yordam beramiz
    text = (message.text or "").lower().strip()
    # Oddiy kalit so'zlar bo'yicha tekshirish
    for animal in ANIMALS:
        if animal.name.lower() in text or animal.key in text:
            await state.update_data(selected_animal=animal.key, mode="info")
            await message.answer_photo(
                photo=animal.image,
                caption=animal_card(animal),
                reply_markup=animal_detail_menu(),
            )
            return

    await message.answer(
        "Kechirasiz, bu buyruqni tushunmadim. Iltimos, quyidagi menyudan foydalaning.",
        reply_markup=main_menu(),
    )


# =========================
# BOTNI ISHGA TUSHIRISH
# =========================

async def main() -> None:
    """Botni ishga tushirish."""
    if not BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN topilmadi. .env faylga BOT_TOKEN=... deb yozing."
        )

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    # Bot ishga tushganda eski webhooklarni tozalash
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
