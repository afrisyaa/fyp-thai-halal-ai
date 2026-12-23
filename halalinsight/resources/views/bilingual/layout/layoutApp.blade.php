@php
    // one layout for both roles, only the menu is different
    $role = auth()->user()->status === 'staff' ? 'staff' : 'distributor';
    $menu = $role === 'staff'
        ? [['dashboard', 'grid', 'Dashboard'], ['verification-queue', 'list', 'Verification Queue'], ['reviewed-products', 'docs', 'Reviewed Products']]
        : [['dashboard', 'grid', 'Dashboard'], ['upload-product', 'up', 'Upload Product'], ['analysis-history', 'hist', 'Analysis History']];
@endphp
<!DOCTYPE html>
<html lang="{{ app()->getLocale() }}">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>@yield('title') - HalalInsight</title>
        @include('bilingual.partials.fonts')
        <link rel="stylesheet" href="{{ asset('css/bilingual.css') }}?v={{ filemtime(public_path('css/bilingual.css')) }}">
        <script>
            // Ask for a translation. 202 = still working on it, so ask again every 2 seconds for up to a minute.
            async function fetchTranslation(url) {
                for (let i = 0; ; i++) {
                    const response = await fetch(url, { headers: { Accept: 'application/json' } });
                    if (!response.ok) throw new Error(response.status);
                    if (response.status !== 202 || i === 30) return response.json();
                    await new Promise((done) => setTimeout(done, 2000));
                }
            }
        </script>
    </head>

    <body>
        <aside class="sidebar">
            <div class="brand">
                <x-bi.logo />
                <div><b>HalalInsight</b><small>{{ __(ucfirst($role)) }}</small></div>
            </div>
            <nav class="menu">
                @foreach ($menu as [$page, $icon, $label])
                    <a href="{{ route("bi.$role.$page") }}" class="{{ request()->routeIs("bi.$role.$page*") ? 'active' : '' }}"><x-bi.icon :name="$icon" />{{ __($label) }}</a>
                @endforeach
            </nav>
            <div class="menu">
                <a href="{{ route("bi.$role.profile") }}" class="me {{ request()->routeIs("bi.$role.profile") ? 'active' : '' }}">
                    <x-bi.icon name="user" />
                    <span><b>{{ auth()->user()->first_name }} {{ auth()->user()->last_name }}</b><small>{{ __('View Profile') }}</small></span>
                </a>
                <form method="POST" action="{{ route('logout') }}" onsubmit="this.classList.add('leaving')">
                    @csrf
                    <button type="submit" class="logout"><x-bi.icon name="out" />{{ __('Logout') }}</button>
                </form>
            </div>
        </aside>

        <main>
            <header class="page-top">
                <div>
                    @yield('back')
                    <h1>@yield('title')</h1>
                    <p class="muted">@yield('subtitle')</p>
                </div>
                <div class="page-actions">
                    @include('bilingual.partials.langSwitch')
                    @yield('action')
                </div>
            </header>
            @yield('content')
        </main>

        <footer class="page-footer">&copy; 2026 HalalInsight. {{ __('All rights reserved.') }}</footer>

        @if ($role === 'staff')
            @include('bilingual.partials.productNames')
        @endif
        @yield('script')
    </body>
</html>
