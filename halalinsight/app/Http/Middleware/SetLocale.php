<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\App;
use Symfony\Component\HttpFoundation\Response;

// Bilingual prototype: uses the language the user picked with the TH | EN switch.
// Distributors (Thai) start in Thai, everyone else starts in English.
class SetLocale
{
    public const LANGUAGES = ['en', 'th'];

    public function handle(Request $request, Closure $next): Response
    {
        App::setLocale(self::pick($request));

        return $next($request);
    }

    public static function pick(Request $request): string
    {
        $locale = $request->session()->get('locale');

        if (in_array($locale, self::LANGUAGES, true)) {
            return $locale;
        }

        return $request->user()?->status === 'distributor' ? 'th' : 'en';
    }
}
