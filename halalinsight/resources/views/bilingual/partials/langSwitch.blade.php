{{-- TH | EN switch, shown on every bilingual page --}}
<nav class="lang-switch" aria-label="{{ __('Language') }}">
    <a href="{{ route('bi.lang', 'th') }}" class="{{ app()->getLocale() === 'th' ? 'current' : '' }}" lang="th">ไทย</a>
    <a href="{{ route('bi.lang', 'en') }}" class="{{ app()->getLocale() === 'en' ? 'current' : '' }}" lang="en">EN</a>
</nav>
<script>
    // the browser's Back button can show an old copy in the other language, so load the page again
    window.addEventListener('pageshow', (event) => { if (event.persisted) location.reload(); });
</script>
