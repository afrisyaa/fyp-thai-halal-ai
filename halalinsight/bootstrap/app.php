<?php

use Illuminate\Foundation\Application;
use Illuminate\Foundation\Configuration\Exceptions;
use Illuminate\Foundation\Configuration\Middleware;

return Application::configure(basePath: dirname(__DIR__))
    ->withRouting(
        web: __DIR__.'/../routes/web.php',
        commands: __DIR__.'/../routes/console.php',
        health: '/up',
    )
    ->withMiddleware(function (Middleware $middleware): void {
        // the tunnel (cloudflared) runs on this computer and forwards https visitors to us
        $middleware->trustProxies(at: '127.0.0.1');

        // once a user opens a /bi page, keep them on the bilingual pages
        $middleware->web(append: [\App\Http\Middleware\KeepBilingual::class]);
    })
    ->withExceptions(function (Exceptions $exceptions): void {
        //
    })->create();
