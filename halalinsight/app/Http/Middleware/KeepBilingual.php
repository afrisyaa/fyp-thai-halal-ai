<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\App;
use Symfony\Component\HttpFoundation\Response;

// Bilingual prototype: once the user has opened a /bi page, keep them on the /bi pages.
// Some links (logout, saving a profile, register) go through the original pages,
// which would drop the user back to the English-only version.
// Anyone who never opens /bi still gets the original pages.
class KeepBilingual
{
    // original pages that have a bilingual copy
    private const PAGES = [
        'login',
        'register',
        'distributor.dashboard',
        'distributor.upload-product',
        'distributor.analysis-history',
        'distributor.analysis-history.review',
        'distributor.profile',
        'staff.dashboard',
        'staff.verification-queue',
        'staff.verification-queue.review',
        'staff.reviewed-products',
        'staff.profile',
    ];

    public function handle(Request $request, Closure $next): Response
    {
        $session = $request->session();

        if ($request->routeIs('bi.*')) {
            $session->put('bilingual', true);
        }

        if (! $session->get('bilingual')) {
            return $next($request);
        }

        // forms still post to the original routes, so set the language for their error messages too
        App::setLocale(SetLocale::pick($request));

        // logout clears the session, so remember the choice before it runs
        if ($request->routeIs('logout')) {
            $locale = $session->get('locale');
            $next($request);
            $session->put('bilingual', true);
            if ($locale) {
                $session->put('locale', $locale);
            }

            return redirect()->route('bi.login');
        }

        if ($request->isMethod('GET') && $request->routeIs(...self::PAGES)) {
            $session->reflash(); // keep messages like "account created" for the next page

            return redirect()->route('bi.'.$request->route()->getName(), $request->route()->originalParameters());
        }

        return $next($request);
    }
}
