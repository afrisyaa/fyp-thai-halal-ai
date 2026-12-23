# Bilingual (Thai / English) prototype

Mdm asked for a Thai–English dictionary so the Thai distributor and the
English-speaking halal officer can each use the system in their own language.
This is a prototype built in **new files only**, so the original pages are untouched.

## How to try it

Run the system as usual (3 terminals), then open:

- http://127.0.0.1:8000/bi/login — login page with the **ไทย | EN** switch (top right)

After login you go to the bilingual pages for your role:

| Role | Page |
|---|---|
| Distributor | `/bi/distributor/dashboard`, upload, analysis history, result pages, profile |
| Halal officer (staff) | `/bi/staff/dashboard`, verification queue, verify page, reviewed products, profile |
| Admin | goes to the normal admin dashboard (not translated yet) |

Distributors start in Thai and everyone else starts in English. The switch
remembers the choice for the session.

## What is new

| File | What it does |
|---|---|
| `lang/th.json` | The dictionary: English text → Thai (about 180 entries) |
| `lang/th/validation.php` | Thai form error messages |
| `ai-service/workflow/recommendation_th.py` | Translates a finished AI recommendation to Thai (Typhoon) |
| `app/Http/Middleware/SetLocale.php` | Picks the language for each page |
| `app/Http/Middleware/KeepBilingual.php` | Keeps the user on the /bi pages after logout, register etc. |
| `routes/bilingual.php` | All `/bi/...` pages |
| `resources/views/bilingual/` | Copies of the pages, with text wrapped in `__('...')` |
| `resources/views/bilingual/partials/langSwitch.blade.php` | The ไทย / EN button |
| `resources/views/bilingual/partials/ingredients.blade.php` | Ingredient table + original Thai label text + English translation |

Only two existing files changed: one line at the bottom of `routes/web.php` that loads
`routes/bilingual.php`, and one line in `bootstrap/app.php` that turns on `KeepBilingual`.

Saving still uses the original controllers (login, upload, get verified,
approve/reject). The `/bi` routes only send the user back to the `/bi` page afterwards.

## AI recommendation in Thai

The recommendation is still written and saved in English. When the page is in Thai, it asks the AI service
(`/translate-recommendation`) for a Thai version and keeps it in the Laravel cache, so each one is translated once.
The headings, suitability and halal disclaimer use fixed Thai text. If any number changes, the translation is
rejected and the page keeps the English text. The English original can be opened under the Thai text.

## Ingredient names and officer notes in Thai

These are saved in English, because the halal check runs on the English names. On the Thai result page the AI service
(`/translate-product`, code in `ai-service/workflow/product_th.py`) gives a Thai version that is shown above the English.
Common names come from our own dictionary, `ai-service/reference/ingredient_th.csv`; the AI only translates names
that are not in it. INS codes stay as they are. Nothing in the saved result changes, and a line that fails the checks stays in English.

## Thai product names on the officer pages

A product name is saved exactly as the distributor typed it. When it has Thai letters, the officer pages show an English
name above it (`/translate-names`). The Thai name stays, because it is the name printed on the label.

The category model works in English, so the AI service also uses the English name for the category and recommendation.

## Which model translates

Typhoon, because it is a Thai model. Groq is only used to write the English recommendation. Typhoon can take 10-25 seconds, so
`app/Jobs/TranslateProductToThai.php` translates in the queue right after an analysis or a review, and the pages read the
result from the cache (`app/Services/ThaiTranslator.php`).

## Not translated yet

- Admin pages.

## Moving it into the real pages later

1. In each original view, wrap the text: `Upload Product` → `{{ __('Upload Product') }}`.
2. Add `@include('bilingual.partials.langSwitch')` to the layouts.
3. Register `SetLocale` for all web routes in `bootstrap/app.php`.
4. Delete `routes/bilingual.php` and `resources/views/bilingual/` page copies.

To add a new sentence, add it to `lang/th.json` as `"English text": "Thai text"`.
