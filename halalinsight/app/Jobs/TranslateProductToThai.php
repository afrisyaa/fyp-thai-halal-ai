<?php

namespace App\Jobs;

use App\Models\Product;
use App\Services\ThaiTranslator;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;

// Translates in the background after an analysis or a review, so the bilingual pages open without waiting.
class TranslateProductToThai implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable;

    public int $tries = 1;

    public function __construct(public int $productId)
    {
    }

    public function handle(ThaiTranslator $translator): void
    {
        $product = Product::find($this->productId);
        if (! $product) {
            return;
        }

        $translator->englishNames(collect([$product]));
        $translator->details($product);
        $translator->recommendation($product);
    }
}
