<!DOCTYPE html>
<html lang="{{ app()->getLocale() }}">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>@yield('title') - HalalInsight</title>
        @include('bilingual.partials.fonts')
        <link rel="stylesheet" href="{{ asset('css/bilingual.css') }}?v={{ filemtime(public_path('css/bilingual.css')) }}">
    </head>

    <body class="auth">
        <aside class="auth-side">
            <div class="brand">
                <x-bi.logo />
                <div><b>HalalInsight</b><small>{{ __('Market Intelligence') }}</small></div>
            </div>
            <p class="big">{{ __('AI-Powered Halal Product Market Analysis') }}</p>
            <p class="lead">{{ __('Analyze halal compliance and marketability for Malaysian food markets using advance AI agents.') }}</p>
            <section>
                <h2>{{ __('OCR Technology') }}</h2>
                <p>{{ __('Extract ingredients from Thai product labels instantly') }}</p>
            </section>
            <section>
                <h2>{{ __('AI Agent System') }}</h2>
                <p>{{ __('Multi-agent analysis for halal compliance verification') }}</p>
            </section>
            <section>
                <h2>{{ __('Market Intelligence') }}</h2>
                <p>{{ __('Real-time Malaysian market analysis and recommendations') }}</p>
            </section>
        </aside>
        <main class="auth-main">
            @include('bilingual.partials.langSwitch')
            <div class="auth-box">
                <h1>@yield('title')</h1>
                <p class="muted">@yield('subtitle')</p>
                @yield('content')
            </div>
        </main>
        @yield('script')
    </body>
</html>
