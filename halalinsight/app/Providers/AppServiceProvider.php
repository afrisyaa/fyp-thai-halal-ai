<?php

namespace App\Providers;

use App\Jobs\TranslateProductToThai;
use App\Models\Product;
use Illuminate\Support\ServiceProvider;

class AppServiceProvider extends ServiceProvider
{
    /**
     * Register any application services.
     */
    public function register(): void
    {
        //
    }

    /**
     * Bootstrap any application services.
     */
    public function boot(): void
    {
        // Prepare the Thai text as soon as a result or an officer note is saved.
        // The short delay lets a market analysis that was queued at the same time run first.
        Product::updated(function (Product $product): void {
            if ($product->wasChanged(['ingredient_results', 'recommendation', 'note']) && ! app()->runningUnitTests()) {
                TranslateProductToThai::dispatch($product->getKey())->delay(3)->afterCommit();
            }
        });
    }
}
