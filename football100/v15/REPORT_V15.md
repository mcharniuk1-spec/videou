# v15 — звіт (12.12.2026)

## 1. Результат

Усі 10 нових Shorts v15 опубліковані на каналі About Football. Статус: **Public**, без зауважень YouTube (Copyright і Community Guidelines — «—», тобто проблем не знайдено). До кожного відео завантажено англійські субтитри з нашого SRT. Заголовки й описи взято з `publish_metadata_v15.json`. Made for Kids: No.

| # | Відео | Тип | Посилання |
|---|---|---|---|
| 01 | 11 goals in one game. Antony set up the last one | квіз | https://youtube.com/shorts/ni9u8LGyfTQ |
| 02 | Kompany's Bayern: 40 home games unbeaten. Then Slavia scored 5 | квіз | https://youtube.com/shorts/3UfjtwWZPEU |
| 03 | Raphinha: 100 Barcelona goals. Guess how many came under Flick | квіз | https://youtube.com/shorts/OUwMYYfnttY |
| 04 | Haaland earned $85M in 2026. Guess which game he bought into | квіз | https://youtube.com/shorts/_ebFt0lytgU |
| 05 | Gyökeres handball at 96': guess how the panel voted | квіз | https://youtube.com/shorts/OoNnz2oOzSQ |
| 06 | Wirtz scored at Anfield. Porto still won in England for the 1st time | новина | https://youtube.com/shorts/7zTqfjOMAf8 |
| 07 | United are 19th. Lord Coe says the 100,000-seat stadium still happens | новина | https://youtube.com/shorts/q97sEWgtX5Q |
| 08 | Mbappé lost the Ballon d'Or by 28 points. Now: 'Kane deserved it' | новина | https://youtube.com/shorts/DChFlz6B9zo |
| 09 | Ronaldo's league will allow 16 foreign players. He'll be 43 by then | новина | https://youtube.com/shorts/h69ZjfQhoXU |
| 10 | Luis Enrique: 'one of our worst games.' PSG still scored at 88' | новина | https://youtube.com/shorts/Q3A9i5RJy4w |

Реєстр: `publish/published_v15.json`.

## 2. Що змінилося у стилі (порівняно з v13 quiz)

- Розмиття фону в текст (blur_type) — до 2 на відео, на ключових фразах.
- Удари слів (word_slam) і zoom_punch на акцентах; паузи перед відповіддю квізу.
- Переходи whip / iris / streak / card / dot_wipe / halftone зі звуком у такт; білих спалахів немає (рішення власника).
- Жоден кліп не повторюється в межах відео (перевірено за timeline.json).
- Голос Kokoro `bm_george` ×1.15, мікс −14.0 LUFS, −1.4…−1.5 dBTP; музика під голосом приглушена.

## 3. Перевірки

| Перевірка | Результат |
|---|---|
| Валідатор сюжетів (обкладинки ≥4 с, hero ≥2.5 с, kicker ≤3 слова, квіз-бити) | PASS для 10/10 після правок |
| Гучність | 10/10: −14.0 LUFS |
| Повтор кліпів | 0 перекриттів у 10/10 |
| SRT | 0 помилок; у Studio субтитри завантажились для 10/10 |
| Контактні аркуші (`qc_sheets/`) | переглянуто 10/10; виправлено зіткнення заголовка з hero (01), «мертві» темні плани (03, 04, 05, 09), повтор кліпу в фіналі |
| Факти | звірено з веб-джерелами; виправлено 02 (Bayern 16-ті, не 18-ті), 05, 06 (сейв Аліссона + добивання), 07, 08, 09 (сезон 2028-29) |
| YouTube checks | 10/10 без зауважень |

## 4. Відомі слабкі місця (GAP)

- Ніхто не прослухав відео вухом; мікс перевірено лише вимірюванням.
- Музика в паузах трохи тихіша за ціль у 06, 08, 10 (−9.8 / −10.3 / −11.2 dB проти −8 ±2.5).
- «Unplanned black» у 03, 04, 05 — це навмисні темні плашки, але виглядають порожньо.
- Багато замін кадрів (футажу на тему не вистачило); 04 містить промо з вшитими субтитрами; 10 частково використовує кадри фіналу 2025.
- Увесь футаж — сторонній, без ліцензії (в описах вказано, що це короткі уривки для новин/коментаря).
- Palmier: працював signed out — шаблони й Remix-галерея недоступні.

## 5. Неопубліковані відео (з `UNPUBLISHED_INVENTORY.md`, стан на 11.12)

- 165 основних неопублікованих фіналів; реальних кандидатів **116** (49 v10 + 67 v7), решта — перезбірки вже публічних сюжетів або пілоти.
- За актуальністю: 9 актуальних, 59 вічнозелених, 97 застарілих.
- Усі рендери v11, v12, v13 і тепер v15 опубліковані. v14 (`t14_01`, Arsenal 2-4 Madrid) — лише футаж, відео не зібрано.
- Рекомендація: вічнозелені v10 (54) можна викладати, бажано після перезбірки під стиль v15.

## 6. GitHub

Текстовий експорт v15 (сюжети, скрипти, специфікації, логи, SRT, реєстр) — у `mcharniuk1-spec/videou`, папка `football100/v15/`. Медіа й музика не завантажувались, лише назви й посилання.
