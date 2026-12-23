{{-- TH | EN switch, shown at the top right of every bilingual page --}}
<style>
    .lang-switch {
        position: absolute;
        top: 14px;
        right: 18px;
        z-index: 1000;
        display: flex;
        border: 1px solid #16994a;
        border-radius: 20px;
        overflow: hidden;
        background: #fff;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
        font-family: Arial, sans-serif;
    }

    .lang-switch a {
        padding: 6px 14px;
        font-size: 14px;
        font-weight: bold;
        color: #16994a;
        text-decoration: none;
    }

    .lang-switch a.current {
        background: #16994a;
        color: #fff;
    }
</style>

<nav class="lang-switch" aria-label="{{ __('Language') }}">
    <a href="{{ route('bi.lang', 'th') }}" class="{{ app()->getLocale() === 'th' ? 'current' : '' }}" lang="th">ไทย</a>
    <a href="{{ route('bi.lang', 'en') }}" class="{{ app()->getLocale() === 'en' ? 'current' : '' }}" lang="en">EN</a>
</nav>
