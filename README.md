# Uzbek Translit

Oʻzbekcha matnni kirill va lotin yozuvlari orasida oʻgiradigan Python dasturi. Matn terminaldan yoki UTF-8 fayldan olinadi va kompyuterda qayta ishlanadi. Python 3.10 yoki yangiroq versiyasi yetarli.

Kirilldan lotinga oʻgirishda standart natija 2026-yilgi tahrirda chiqadi. Lotindan kirillga oʻgirishda ikkala tahrirdagi harflar taniladi.

| Kirill | 2026-yilgi tahrir | 1995-yilgi tahrir |
| --- | --- | --- |
| Ў ў | Ö ö | Oʻ oʻ |
| Ғ ғ | Ğ ğ | Gʻ gʻ |
| Ш ш | Ş ş | Sh sh |
| Ч ч | Ç ç | Ch ch |

Yangilangan alifbo OʻRQ–1184-sonli qonun bilan qabul qilingan va 2027-yil 22-apreldan kuchga kiradi. [Qonun matni](https://www.lex.uz/uz/docs/8548754)

## Ishlatish

```sh
python3 uzbek_translit.py to-latin --text "Ўзбекистон, ғоя, шаҳар ва чой."
# Özbekiston, ğoya, şahar va çoy.

python3 uzbek_translit.py to-latin --alphabet 1995 --text "Ўзбекистон, ғоя, шаҳар ва чой."
# Oʻzbekiston, gʻoya, shahar va choy.

python3 uzbek_translit.py to-cyrillic --text "Özbekiston, ğoya, şahar va çoy."
# Ўзбекистон, ғоя, шаҳар ва чой.

python3 uzbek_translit.py to-latin --input matn.txt --output yangi-lotin.txt
```

`--text` yoki `--input` berilmasa, dastur standart kirish oqimidan oʻqiydi. `--output` berilmasa, natija terminalga chiqariladi. Natijani faylga saqlashda yangi fayl nomini bering.

Python kodidan `from uzbek_translit import to_latin, to_cyrillic` orqali foydalanish mumkin.

## Imlo va aralash matn

Dastur harflar va ularning joylashuviga qarab ishlaydi. Oʻzlashma soʻzlarda, ism-familiyalarda va ayrim apostrofli soʻzlarda natijani tekshiring. Masalan, `ц` lotinda `s` yoki `ts` koʻrinishida chiqishi mumkin, shuning uchun ikki marta oʻgirish doim boshlangʻich matnni qaytarmaydi. Lotindan kirillga oʻgirishda chet tilidagi lotincha soʻzlar ham oʻgiriladi.

## Testlar

```sh
python3 -m unittest -v
```

Litsenziya [MIT](LICENSE).
