<?php

namespace App\Services;

use App\Models\Product;
use Illuminate\Support\Collection;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Http;
use Throwable;

// Thai <-> English display text for the bilingual pages. The AI service translates (Typhoon)
// and each result is kept in the cache. The saved product data is never changed.
// When a translation fails, the methods return null / skip the name, and the page keeps the original text.
class ThaiTranslator
{
    public function recommendation(Product $product): ?string
    {
        if (blank($product->recommendation)) {
            return null;
        }

        $key = 'typhoon-recommendation-th:'.hash('sha256', $product->recommendation);
        if ($text = Cache::get($key)) {
            return $text;
        }

        $text = $this->ask('translate-recommendation', ['text' => $product->recommendation])['text'] ?? null;
        if (filled($text)) {
            Cache::forever($key, $text);
        }

        return $text ?: null;
    }

    // Thai ingredient names and officer note
    public function details(Product $product): ?array
    {
        $names = collect($product->ingredient_results)->pluck('ingredient')->filter()->values()->all();
        $note = (string) $product->note;
        if ($names === [] && $note === '') {
            return null;
        }

        $key = 'typhoon-details-th:'.hash('sha256', json_encode([$names, $note]));
        if ($details = Cache::get($key)) {
            return $details;
        }

        $details = $this->ask('translate-product', ['ingredients' => $names, 'note' => $note]);
        if (empty($details['ingredients']) && empty($details['note'])) {
            return null;
        }
        if (! empty($details['ingredients']) && ($note === '' || ! empty($details['note']))) {
            Cache::forever($key, $details);
        }

        return $details;
    }

    // English names for products with a Thai name: [product_id => English]
    public function englishNames(Collection $products): array
    {
        $names = $products->pluck('product_name', 'product_id')->filter(fn ($name) => preg_match('/\p{Thai}/u', $name));
        $key = fn ($name) => 'typhoon-name-en:'.hash('sha256', $name);
        $english = $names->unique()->mapWithKeys(fn ($name) => [$name => Cache::get($key($name))])->filter();
        $missing = $names->unique()->reject(fn ($name) => $english->has($name))->values();

        if ($missing->isNotEmpty()) {
            foreach ($this->ask('translate-names', ['names' => $missing->all()])['names'] ?? [] as $name => $text) {
                Cache::forever($key($name), $text);
                $english[$name] = $text;
            }
        }

        return $names->map(fn ($name) => $english[$name] ?? null)->filter()->all();
    }

    private function ask(string $endpoint, array $data): ?array
    {
        try {
            return Http::timeout(100)->post(rtrim((string) config('ai.base_url'), '/').'/'.$endpoint, $data)->throw()->json();
        } catch (Throwable $exception) {
            report($exception);

            return null;
        }
    }
}
