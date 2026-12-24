{{-- Admin pages: same design as the /bi pages (public/css/bilingual.css), English only --}}
@php
    $menu = [
        '' => [['dashboard', 'grid', 'Dashboard']],
        'Database' => [['database-user', 'people', 'Users'], ['database-product', 'box', 'Products']],
        'Datasets' => [['dataset-halal', 'shield', 'Halal Ingredients'], ['dataset-ecode', 'tag', 'E-codes'], ['dataset-items', 'brief', 'Market Items'], ['dataset-reviews', 'star', 'Customer Reviews']],
    ];
@endphp
<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>@yield('title') - HalalInsight Admin</title>
        @include('bilingual.partials.fonts')
        <link rel="stylesheet" href="{{ asset('css/bilingual.css') }}?v={{ filemtime(public_path('css/bilingual.css')) }}">
    </head>

    <body>
        <aside class="sidebar">
            <div class="brand">
                <x-bi.logo />
                <div><b>HalalInsight</b><small>Administrator</small></div>
            </div>
            <nav class="menu">
                @foreach ($menu as $group => $pages)
                    @if ($group)
                        <h2>{{ $group }}</h2>
                    @endif
                    @foreach ($pages as [$page, $icon, $label])
                        <a href="{{ route("admin.$page") }}" class="{{ request()->routeIs("admin.$page*") ? 'active' : '' }}"><x-bi.icon :name="$icon" />{{ $label }}</a>
                    @endforeach
                @endforeach
            </nav>
            <div class="menu">
                <form method="POST" action="{{ route('logout') }}" onsubmit="this.classList.add('leaving')">
                    @csrf
                    <button type="submit" class="logout"><x-bi.icon name="out" />Logout</button>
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
                <div class="page-actions">@yield('action')</div>
            </header>
            @include('bilingual.partials.messages')
            @if (session('error'))
                <p class="alert" role="alert">{{ session('error') }}</p>
            @endif
            @yield('content')
        </main>

        <footer class="page-footer">&copy; 2026 HalalInsight. All rights reserved.</footer>
        @yield('script')
    </body>
</html>
